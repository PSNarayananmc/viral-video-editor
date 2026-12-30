"""Render pipeline: template renderer -> ASS file + RGBA frame stream -> FFmpeg -> MP4."""
from __future__ import annotations

import math
import os
import resource
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from PIL import Image, ImageDraw

from . import asswriter as A, env, templates
from .easing import ease, progress, mix
from .renderers.base import Ctx, Renderer
from . import graphics as G, textlayout as T
from .env import parse_hex


class RenderError(RuntimeError):
    pass


def probe(path: str) -> dict:
    r = subprocess.run([env.ffprobe(), "-v", "error", "-show_entries",
                        "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
                        "-of", "json", path], capture_output=True, text=True)
    if r.returncode != 0:
        raise RenderError(f"ffprobe failed for {path}: {r.stderr.strip()[:300]}")
    j = __import__("json").loads(r.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    if not v:
        raise RenderError(f"no video stream in {path}")
    v["fps"] = eval(v["r_frame_rate"], {"__builtins__": {}}) if "/" in v["r_frame_rate"] else float(v["r_frame_rate"])
    v["duration"] = float(j["format"]["duration"])
    v["has_audio"] = any(s["codec_type"] == "audio" for s in j["streams"])
    return v


def _ass_path_arg(p: str) -> str:
    return p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace("[", "\\[").replace("]", "\\]")


def build_graph(renderer: Renderer, W: int, H: int, fps: float, ass_file: str | None,
                extra_vf: list[str] | None = None) -> tuple[str, list[str], str]:
    parts = [f"[0:v]fps={fps:g},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[base0]"]
    cur = "base0"
    vf = list(extra_vf or []) + renderer.video_filters()
    if vf:
        parts.append(f"[{cur}]" + ",".join(vf) + "[basev]")
        cur = "basev"
    inputs = []
    if renderer.has_graphics:
        inputs = ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", f"{fps:g}", "-i", "pipe:0"]
        parts.append(f"[{cur}][1:v]overlay=0:0:format=auto[og]")
        cur = "og"
    if ass_file:
        parts.append(f"[{cur}]ass=filename='{_ass_path_arg(ass_file)}'[outv]")
        cur = "outv"
    return ";".join(parts), inputs, cur


def stream(renderer: Renderer, ctx: Ctx, cmd: list[str], nframes: int, fps: float, log) -> dict:
    """Run FFmpeg while writing one RGBA frame per tick. Returns performance stats."""
    t_start = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, env=env.subprocess_env())
    gen_time = [0.0]
    exc: list[BaseException] = []

    def writer():
        try:
            for i in range(nframes):
                t0 = time.time()
                img = renderer.graphics(i / fps, i)
                if img is not None:
                    if img.size != (ctx.w, ctx.h):
                        img = img.resize((ctx.w, ctx.h))
                    proc.stdin.write(img.convert("RGBA").tobytes())
                else:
                    proc.stdin.write(bytes(ctx.w * ctx.h * 4))
                gen_time[0] += time.time() - t0
        except BrokenPipeError:
            pass
        except BaseException as e:  # noqa: BLE001  (re-raised below; never fail silently)
            exc.append(e)
        finally:
            done.set()

    done = threading.Event()
    th = threading.Thread(target=writer, daemon=True)
    th.start()
    done.wait()                     # all frames written (or FFmpeg stopped reading)
    _, err = proc.communicate()     # flushes + closes stdin, then collects stderr and the exit status
    if exc:
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass
        raise RenderError(f"graphics layer failed: {exc[0]!r}") from exc[0]
    wall = time.time() - t_start
    if proc.returncode != 0:
        raise RenderError(f"ffmpeg failed (exit {proc.returncode}): {err.strip()[-600:]}")
    return {"wall_s": round(wall, 2), "frames": nframes, "fps": round(nframes / wall, 1),
            "graphics_ms_per_frame": round(1000 * gen_time[0] / max(1, nframes), 1),
            "peak_child_rss_mb": round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024, 1),
            "peak_self_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}


def render(args) -> dict:
    design = templates.load_design(args.template)
    content = templates.load_content(args.content, design)
    st = env.settings()
    aspect = args.aspect or design["aspects"][0]
    if aspect not in design["aspects"]:
        raise templates.TemplateError(f"template {design['id']} does not support aspect {aspect}")
    a = st["aspects"][aspect]
    scale = st["defaults"]["preview"]["scale"] if args.preview else 1.0
    W, H = int(a["width"] * scale) // 2 * 2, int(a["height"] * scale) // 2 * 2
    fps = args.fps or design["timing"]["fps"]
    info = probe(args.input)
    start = args.start if args.start is not None else 0.0
    end = args.end if args.end is not None else min(info["duration"], start + design["timing"]["default_duration"])
    if end <= start:
        raise RenderError(f"clip range is empty (start={start}, end={end}, source={info['duration']:.2f}s)")
    ctx = Ctx(W, H, fps, start, end, design, content, st)
    renderer = templates.get_renderer(design)(ctx)
    # Creator Edit Kit scene treatment: LUT grade + zoom punch (video filters) and a white
    # overlay transition across the cut at the scene's start (graphics layer on top of the template).
    grade = getattr(args, "grade", None)
    zoom_cue = getattr(args, "zoom", None)
    transition = getattr(args, "transition", None)
    extra_vf: list[str] = []
    if zoom_cue:
        from . import zoom as zoom_mod
        extra_vf += zoom_mod.filters(zoom_cue, W, H, fps)
    if transition:
        renderer = _KitTransition(ctx, renderer, transition)
    with tempfile.TemporaryDirectory(prefix="vve-") as td:
        if grade:
            from . import kit as kit_mod
            src = Path(grade)
            if not src.is_file():
                src = kit_mod.lut(str(grade))
            lut = Path(td) / "grade.cube"
            shutil.copyfile(src, lut)
            extra_vf.append(f"lut3d=file='{_ass_path_arg(str(lut))}'")
        ass_file = None
        if renderer.has_ass:
            doc = A.AssDoc(W, H)
            renderer.ass(doc)
            ass_file = os.path.join(td, "captions.ass")
            Path(ass_file).write_text(doc.render(), encoding="utf-8")
        graph, extra_inputs, final_label = build_graph(renderer, W, H, fps, ass_file, extra_vf)
        enc = st["defaults"]["preview"] if args.preview else st["defaults"]["encode"]
        cmd = [env.ffmpeg(), "-hide_banner", "-loglevel", "error", "-y",
               "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", args.input, *extra_inputs,
               "-filter_complex", graph, "-map", f"[{final_label}]"]
        if info["has_audio"]:
            cmd += ["-map", "0:a:0", "-c:a", "aac", "-b:a", f"{st['defaults']['audio']['bitrate_kbps']}k", "-ac", "2"]
        cmd += ["-c:v", "libx264", "-preset", enc["preset"], "-crf", str(enc["crf"]), "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", "-r", f"{fps:g}", args.output]
        nframes = int(math.ceil((end - start) * fps))
        print(f"[render] {design['id']} {design['name']} | {W}x{H} @ {fps:g}fps | {nframes} frames | {end - start:.2f}s")
        stats = stream(renderer, ctx, cmd, nframes, fps, print)
    stats.update({"output": args.output, "width": W, "height": H, "fps": fps, "frames": nframes,
                  "template": design["id"], "preview": bool(args.preview)})
    if not args.preview and not getattr(args, "skip_audio", False) and st["defaults"]["audio"].get("normalize", True):
        from . import audio
        stats["audio"] = audio.normalize(args.output, log=print)
    print(f"[render] done in {stats['wall_s']}s ({stats['fps']} fps end-to-end, graphics {stats['graphics_ms_per_frame']} ms/frame, "
          f"peak RSS ffmpeg {stats['peak_child_rss_mb']} MB / python {stats['peak_self_rss_mb']} MB)")
    return stats


# ---------------------------------------------------------------------------------------------
# Creator Edit Kit transition wrapper: the kit's white overlay video screen-blended on top of a
# scene's own graphics for the first moments of the scene (the cut sits at the scene boundary).
# ---------------------------------------------------------------------------------------------
class _KitTransition(Renderer):
    has_graphics = True

    def __init__(self, ctx: Ctx, inner: Renderer, overlay_name: str):
        from . import kit as kit_mod
        self.inner = inner
        self.frames = kit_mod.decode_overlay(str(overlay_name), ctx.w, ctx.h)
        super().__init__(ctx)

    @property
    def has_ass(self):
        return self.inner.has_ass

    def prepare(self):
        pass  # frames decoded in __init__; the inner renderer is already prepared

    def graphics(self, t: float, frame: int):
        img = self.inner.graphics(t, frame) or G.canvas(self.ctx.w, self.ctx.h)
        i = int(round(t * 30))
        if i < len(self.frames):
            white = self.frames[i]
            G.over(img, Image.merge("RGBA", (white, white, white, white)))
        return img

    def ass(self, doc):
        self.inner.ass(doc)

    def video_filters(self):
        return self.inner.video_filters()


# ---------------------------------------------------------------------------------------------
# Five-second renderer proof: animated typography + moving graphics + a band-wipe transition +
# transparency over real (synthetic) footage, rendered through the same pipeline.
# ---------------------------------------------------------------------------------------------
class ProofRenderer(Renderer):
    has_graphics = True
    has_ass = True

    def __init__(self, ctx: Ctx, inner: Renderer):
        self.inner = inner
        super().__init__(ctx)

    def prepare(self):
        self.accent = parse_hex("#F2D64B")
        self.head_f = T.font("Anton", "regular", int(self.ctx.w * 0.17))
        self.cut = 2.5

    def graphics(self, t: float, frame: int):
        c = self.ctx
        img = G.canvas(c.w, c.h)
        # moving circle along an eased path (0.6 s -> 4.6 s)
        p = ease("in_out_cubic", progress(t, 0.6, 4.6))
        x, y = mix(0.2, 0.8, p) * c.w, (0.22 + 0.06 * math.sin(t * 2.2)) * c.h
        r = c.w * 0.045
        layer, d = G.shapes(c.w, c.h, 2)
        d.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], fill=self.accent + (235,))
        G.over(img, G.flatten(layer, 2))
        # thin bar growing under the headline
        q = ease("out_cubic", progress(t, 0.4, 1.2))
        if q > 0:
            G.over(img, G.rounded_box([c.w * 0.08, c.h * 0.34, c.w * (0.08 + 0.5 * q), c.h * 0.34 + 6 * (c.w / 1080)], 3, fill=(255, 255, 255, 220), ss=2))
        # kinetic headline punches in and leaves before the transition
        if 0.3 <= t < 2.1:
            s = ease("out_expo", progress(t, 0.3, 0.75))
            a = 1 - progress(t, 1.7, 2.1)
            sc = mix(1.6, 1.0, s)
            f = T.font("Anton", "regular", int(c.w * 0.17 * sc))
            im, adv, base = G.text_image("RENDERER PROOF", f, (255, 255, 255, int(255 * a)))
            G.over(img, im, (int(c.w / 2 - adv / 2), int(c.h * 0.2 - base)))
        # band-wipe transition centred on the cut
        bp = progress(t, self.cut - 0.22, self.cut + 0.22)
        if 0 < bp < 1:
            e = ease("in_out_cubic", bp)
            bw = c.w * 0.55
            bx = mix(-bw, c.w, e)
            G.over(img, G.rounded_box([bx, 0, bx + bw, c.h], 0, fill=self.accent + (255,), ss=1))
        return img

    def ass(self, doc):
        self.inner.ass(doc)

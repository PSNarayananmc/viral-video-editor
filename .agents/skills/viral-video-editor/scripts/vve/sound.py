"""Kit sound — SFX and music beds from the Creator Edit Kit, mixed into a rendered edit.

The edit plan may carry an `audio` section:

    "audio": {
      "music": {"track": "late-night-build", "gain": 0.6, "duck_to": 0.18, "fade_in": 0.8, "fade_out": 1.2},
      "sfx": [{"at": 3.2, "name": "whoosh fast", "gain": 0.9},
              {"at": 8.0, "name": "white flash hit", "gain": 1.0}]
    }

`music.track` and `sfx[].name` resolve inside the vendored kit (vve/kit.py); `sfx[].at` is a time
in the OUTPUT video (seconds from its start). The original audio stays; the music bed ducks under
it (sidechain), SFX ring in at their cue times, and the mix is re-normalised to the skill's
loudness target afterwards (plan.render_plan already runs audio.normalize).
"""
from __future__ import annotations

import math
import os
import subprocess
import tempfile
from pathlib import Path

from . import env, kit

# Edit Kit sound doctrine: each SFX peaks at −17 dBFS under the voice (docs/EDIT_KIT.md).
SFX_PEAK_DBFS = -17.0
# generic cue name -> kit SFX (so a cue sheet can say "pop"/"hit" like the Edit Kit does)
CUE_MAP = {
    "pop": "pop soft", "click": "key tick 1", "tick": "key tick 2", "counter": "counter ticks",
    "whoosh": "whoosh fast", "swipe": "whoosh medium", "wipe": "whoosh medium",
    "hit": "white flash hit", "impact": "cinematic impact", "rise": "riser 2s", "riser": "riser 2s",
    "shimmer": "air swell airy high", "swell": "air swell medium", "bell": "notification bell",
    "thump": "sub thump", "clap": "clap", "kick": "kick", "drop": "drop hit",
}


def _run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True, env=env.subprocess_env())
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {r.stderr.strip()[-400:]}")


def mix(output: str, audio: dict, log=print) -> str:
    """Mix the kit music bed and SFX cues into `output` (in place, via a temp file). Returns the path."""
    music = audio.get("music") or {}
    sfx = list(audio.get("sfx") or [])
    if not music and not sfx:
        return output
    dur = max(_duration(output), 0.05)
    inputs: list[str] = []
    graph: list[str] = []
    parts: list[str] = []
    if _has_audio(output):
        voice = "[0:a]"
    else:  # silent source: make a silent voice track so the graph is uniform
        inputs += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        voice = "[1:a]"
    graph.append(voice + "aformat=sample_rates=48000:channel_layouts=stereo[voice0]")
    parts.append("[voice0]")  # replaced by [voice] below when the sidechain splits it
    ai = 1 + (0 if voice == "[0:a]" else 1)
    if music:
        track = str(music.get("track", "late-night-build"))
        mgain = float(music.get("gain", 0.6))
        fade_in, fade_out = float(music.get("fade_in", 0.8)), float(music.get("fade_out", 1.2))
        ratio = max(1.0, float(music.get("gain", 0.6)) / max(0.01, float(music.get("duck_to", 0.18))))
        mpath = str(kit.music(track))
        inputs += ["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", mpath]
        graph.append(f"[{ai}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={mgain:.2f}[mg]")
        graph.append("[voice0]asplit=2[voice][sc]")
        graph.append(f"[mg][sc]sidechaincompress=threshold=0.05:ratio={min(20.0, 2 * ratio):.1f}:"
                     f"attack=25:release=420:makeup=1[mduck]")
        graph.append(f"[mduck]afade=t=in:st=0:d={fade_in:.2f},"
                     f"afade=t=out:st={max(0.0, dur - fade_out):.3f}:d={fade_out:.2f}[music]")
        parts[0] = "[voice]"  # the split re-labels the voice track
        parts.append("[music]")
        ai += 1
    for cue in sfx:
        try:
            spath = _sfx_path(cue)
        except FileNotFoundError as e:
            log(f"[sound] skip: {e}")
            continue
        at, gain = max(0.0, float(cue.get("at", 0.0))), float(cue.get("gain", 1.0))
        peak = _peak_db(spath)
        trim_db = 20 * math.log10(gain) if gain > 0 else -120.0
        vdb = SFX_PEAK_DBFS - peak + trim_db  # each cue peaks at −17 dBFS, scaled by its trim
        inputs += ["-i", spath]
        graph.append(f"[{ai}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                     f"volume={vdb:+.2f}dB,adelay={int(at * 1000)}:all=1[sfx{ai}]")
        parts.append(f"[sfx{ai}]")
        ai += 1
    if len(parts) < 2:
        log("[sound] nothing to mix (no usable cues)")
        return output
    graph.append("".join(parts) + f"amix=inputs={len(parts)}:duration=first:dropout_transition=0:normalize=0,"
                 f"alimiter=limit=0.841:attack=5:release=60:level=0[aout]")  # -1.5 dBTP ceiling: the mix sums streams
    with tempfile.TemporaryDirectory(prefix="vve-sfx-") as td:
        out = os.path.join(td, "mixed.mp4")
        cmd = [env.ffmpeg(), "-v", "error", "-y", "-i", output, *inputs,
               "-filter_complex", ";".join(graph), "-map", "0:v", "-map", "[aout]",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out]
        _run(cmd)
        os.replace(out, output)
    log(f"[sound] kit audio mixed into {os.path.basename(output)} (music={bool(music)}, sfx={len(sfx)})")
    return output


def _sfx_path(cue: dict) -> str:
    """Resolve a cue to a kit SFX file: explicit `file`, a UI sound `ui`+`name`, a generic
    cue name (pop/click/whoosh/swipe/hit/shimmer/… via CUE_MAP), or a synth SFX name."""
    if cue.get("file"):
        p = Path(cue["file"])
        if not p.is_file():
            raise FileNotFoundError(f"sfx file missing: {p}")
        return str(p)
    if cue.get("ui"):
        return str(kit.ui_sfx(str(cue["ui"]), str(cue.get("name", "tap"))))
    name = str(cue.get("name", "whoosh bright"))
    return str(kit.sfx(CUE_MAP.get(name.lower(), name)))


def _peak_db(path: str) -> float:
    """Sample peak of an audio file in dBFS (astats), 0.0 when it can't be measured."""
    r = subprocess.run([env.ffmpeg(), "-v", "info", "-i", path, "-af", "astats=metadata=0", "-f", "null", "-"],
                       capture_output=True, text=True, env=env.subprocess_env())
    import re
    m = re.findall(r"Peak level dB:\s+(-?[\d.]+)", r.stderr)
    return float(m[-1]) if m else 0.0


def _duration(path: str) -> float:
    r = subprocess.run([env.ffprobe(), "-v", "error", "-show_entries", "format=duration", "-of",
                        "csv=p=0", path], capture_output=True, text=True, env=env.subprocess_env())
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def _has_audio(path: str) -> bool:
    r = subprocess.run([env.ffprobe(), "-v", "error", "-select_streams", "a", "-show_entries",
                        "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True,
                       env=env.subprocess_env())
    return bool(r.stdout.strip())

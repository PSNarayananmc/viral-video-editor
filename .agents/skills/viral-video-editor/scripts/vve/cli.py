"""Command-line interface: doctor | render | proof | validate | transcribe | analyze | faces | plan | verify | refresh-templates"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile

from . import __version__, env, render as R, templates


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="vve", description="viral-video-editor local rendering engine")
    p.add_argument("--version", action="version", version=f"viral-video-editor {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor", help="check the environment")
    r = sub.add_parser("render", help="render a template (or an approved edit plan) over a video")
    r.add_argument("--template", help="template design JSON")
    r.add_argument("--content", help="dynamic content JSON for the template")
    r.add_argument("--input", help="source video (never modified)")
    r.add_argument("--output", required=True, help="output MP4")
    r.add_argument("--plan", help="edit-plan JSON: renders every scene; final renders require approval (exit 4)")
    r.add_argument("--preview", action="store_true", help="low-resolution fast preview")
    r.add_argument("--aspect", choices=["9:16", "16:9", "1:1"], help="override the template's default aspect")
    r.add_argument("--fps", type=float, help="override frame rate")
    r.add_argument("--start", type=float, help="clip start in source seconds (default 0)")
    r.add_argument("--end", type=float, help="clip end in source seconds (default: template duration)")
    r.add_argument("--stats", help="write performance stats JSON here")
    pr = sub.add_parser("proof", help="render the five-second renderer proof on synthetic footage")
    pr.add_argument("--output", required=True)
    pr.add_argument("--template", help="caption template design JSON (default dc-01)")
    pr.add_argument("--content", help="caption content JSON with timed words")
    pr.add_argument("--stats", help="write performance stats JSON here")
    v = sub.add_parser("validate", help="validate template design and optional content files")
    v.add_argument("--template", required=True)
    v.add_argument("--content")
    t = sub.add_parser("transcribe", help="word-timed transcript (English, Hindi, Hinglish)")
    t.add_argument("--input", required=True)
    t.add_argument("--out", required=True, help="directory for transcript.json / .txt / uncertain-words.md")
    t.add_argument("--model", help="faster-whisper model (default: settings or 'small')")
    t.add_argument("--language", help="force a language code (en, hi, …); default auto-detect")
    a = sub.add_parser("analyze", help="pace, pauses, sentences, hook candidates, keywords")
    a.add_argument("--transcript", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--duration", type=float, help="source duration in seconds (optional)")
    f = sub.add_parser("faces", help="detect faces over time (experimental) for caption placement")
    f.add_argument("--input", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--start", type=float, default=0.0)
    f.add_argument("--end", type=float)
    f.add_argument("--step", type=float, default=0.5)
    from .plan import styles as _plan_styles  # noqa: E402  (ids listed for --style/--theme help)
    plan_styles = _plan_styles()
    pl = sub.add_parser("plan", help="storyboard: recommend, build, approve, render, deliver")
    pl.add_argument("--action", choices=["recommend", "build", "approve", "render", "deliver"], required=True)
    pl.add_argument("--niche", help="recommend: niche keywords (e.g. gaming, fitness, education)")
    pl.add_argument("--input", help="build: source video")
    pl.add_argument("--transcript", help="build: transcript.json")
    pl.add_argument("--selections", help="build: JSON list of {template, start, end, content?, reason?}")
    pl.add_argument("--faces", help="build: faces.json from the faces command")
    pl.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    pl.add_argument("--platform", default="all", choices=["all", "instagram", "tiktok", "shorts"], help="build: keep captions inside this platform's safe zone")
    pl.add_argument("--no-kit", action="store_true", help="build: skip the Creator Edit Kit treatment (grade, zoom punch, white-flash cuts, kit music)")
    pl.add_argument("--style", help="build: an Edit Kit style id from config/styles.json (gadzhi, bold-impact, vox, real-estate, …) — palette, grade, zoom and cut policy")
    pl.add_argument("--brand", help="build: a client brand kit name (brands/<name>/brand.json in VVE_HOME) or a path to brand.json — overrides the style colours")
    pl.add_argument("--theme", help="build: theme.json from `scripts/theme` (colours designed from the footage); overrides the style palette, brand still wins")
    pl.add_argument("--plan", help="approve/render/deliver: edit-plan JSON")
    pl.add_argument("--out", help="build: edit-plan path · render/deliver: output MP4 (deliver: output directory)")
    pl.add_argument("--final", help="deliver: final MP4 to package")
    pl.add_argument("--preview", action="store_true", help="render: preview (allowed without approval)")
    pl.add_argument("--stats", help="render: stats JSON")
    ve = sub.add_parser("verify", help="verify an output video")
    ve.add_argument("--input", required=True)
    ve.add_argument("--out", help="report JSON")
    th = sub.add_parser("theme", help="design colours/fonts from the footage for an Edit Kit style")
    th.add_argument("--input", required=True)
    th.add_argument("--style", default="talking-head", help=f"style id: {', '.join(plan_styles)}")
    th.add_argument("--accent", help="force this accent colour instead of measuring one")
    th.add_argument("--out", default="theme.json")
    sub.add_parser("refresh-templates", help="compare the public MotionVid catalogue with the stored research copy (report only)")
    return p


def _proof(args) -> int:
    design = templates.load_design(args.template or env.skill_dir() / "templates/dynamic-captions/01-highlight-captions.json")
    content = templates.load_content(args.content, design)
    with tempfile.TemporaryDirectory(prefix="vve-proof-") as td:
        src = os.path.join(td, "synthetic.mp4")
        lav = "gradients=s=1080x1920:r=30:d=2.5:c0=0x1F3A5F:c1=0x0B1020:x0=100:y0=100:x1=900:y1=1700:speed=0.02"
        lav2 = "gradients=s=1080x1920:r=30:d=2.5:c0=0x6B2D2D:c1=0x2A0F0F:x0=800:y0=200:x1=200:y1=1600:speed=0.02"
        subprocess.run([env.ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", lav, "-f", "lavfi", "-i", lav2,
                        "-f", "lavfi", "-i", "sine=frequency=330:duration=5", "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]volume=0.08[a]",
                        "-map", "[v]", "-map", "[a]", "-t", "5", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", src],
                       check=True, capture_output=True, env=env.subprocess_env())
        inner = templates.get_renderer(design)
        tpl_path = args.template or str(env.skill_dir() / "templates/dynamic-captions/01-highlight-captions.json")
        ns = argparse.Namespace(template=tpl_path, content=args.content, start=0.0, end=5.0, fps=30, input=src, output=args.output,
                                aspect=design["aspects"][0], preview=False, skip_audio=True)
        orig = templates.get_renderer
        templates.get_renderer = lambda d: (lambda ctx: R.ProofRenderer(ctx, inner(ctx)))
        try:
            stats = R.render(ns)
        finally:
            templates.get_renderer = orig
    if args.stats:
        json.dump(stats, open(args.stats, "w"), indent=1)
    return env.EXIT_OK


def main(argv=None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.cmd == "doctor":
            from . import doctor
            return doctor.doctor(args)
        if args.cmd == "validate":
            d = templates.load_design(args.template)
            templates.get_renderer(d)
            if args.content:
                templates.load_content(args.content, d)
            print(f"valid: {d['id']} {d['name']}" + (" + content" if args.content else ""))
            return env.EXIT_OK
        if args.cmd == "render":
            if args.plan:
                from . import plan
                res = plan.render_plan(args.plan, args.output, preview=args.preview, stats_path=args.stats)
                print(f"[render] plan done: {res['output']} ({res['scenes']} scenes) verify={'ok' if res['verify']['ok'] else 'FAILED'}")
                return env.EXIT_OK
            if not (args.template and args.content and args.input):
                print("error: render needs --template, --content and --input (or --plan)", file=sys.stderr)
                return env.EXIT_ARGS
            stats = R.render(args)
            if args.stats:
                json.dump(stats, open(args.stats, "w"), indent=1)
            return env.EXIT_OK
        if args.cmd == "proof":
            return _proof(args)
        if args.cmd == "transcribe":
            from . import transcribe
            if not os.path.isfile(args.input):
                raise FileNotFoundError(args.input)
            transcribe.transcribe(args.input, args.out, args.model, args.language)
            return env.EXIT_OK
        if args.cmd == "analyze":
            from . import analyze
            tr = json.load(open(args.transcript, encoding="utf-8"))
            analyze.analyze(tr, args.duration, args.out)
            print(f"[analyze] written to {args.out}")
            return env.EXIT_OK
        if args.cmd == "faces":
            from . import faces
            r = faces.detect(args.input, args.start, args.end, args.step)
            faces.save(r, args.out)
            print(f"[faces] {len(r['boxes'])} face sample(s) with {r['detector']} → {args.out} (experimental)")
            return env.EXIT_OK
        if args.cmd == "plan":
            from . import plan
            if args.action == "recommend":
                plan.recommend(args.niche or "")
                return env.EXIT_OK
            if args.action == "build":
                sels = json.load(open(args.selections, encoding="utf-8"))
                plan.build(args.input, args.transcript, sels, args.out or "edit-plan.json", args.aspect, 30, args.faces, args.platform,
                           kit=not args.no_kit, style=args.style, brand=args.brand, theme_path=args.theme)
                return env.EXIT_OK
            if args.action == "approve":
                plan.approve(args.plan)
                return env.EXIT_OK
            if args.action == "render":
                res = plan.render_plan(args.plan, args.out, preview=args.preview, stats_path=args.stats)
                print(f"[plan] done: {res['output']} ({res['scenes']} scenes) verify={'ok' if res['verify']['ok'] else 'FAILED'}")
                return env.EXIT_OK
            if args.action == "deliver":
                plan.deliver(args.plan, args.final, args.out or "output")
                return env.EXIT_OK
        if args.cmd == "verify":
            from . import verify
            rep = verify.verify(args.input)
            if args.out:
                verify.save(rep, args.out)
            return env.EXIT_OK if rep["ok"] else env.EXIT_FAIL
        if args.cmd == "theme":
            from . import theme
            t = theme.analyze(args.input, args.style, args.accent)
            theme.save(t, args.out)
            print(f"[theme] {t['theme']['serif']} + {t['theme']['sans']} · accent {t['theme']['accent']} "
                  f"({t['footage']['light']}/{t['footage']['temperature']} footage) -> {args.out}")
            print("[theme] " + "\n[theme] ".join(t["notes"]))
            return env.EXIT_OK
        if args.cmd == "refresh-templates":
            from . import refresh
            refresh.refresh()
            return env.EXIT_OK
    except env.NotApproved as e:
        print(f"not approved: {e}. Show the storyboard to the user and run `plan --action approve` only after explicit approval.", file=sys.stderr)
        return env.EXIT_NOT_APPROVED
    except templates.TemplateError as e:
        print(f"error (invalid template/content): {e}", file=sys.stderr)
        return env.EXIT_ARGS
    except env.EnvError as e:
        print(f"error (environment): {e}", file=sys.stderr)
        return env.EXIT_ENV
    except FileNotFoundError as e:
        print(f"error: file not found: {e.filename}", file=sys.stderr)
        return env.EXIT_ARGS
    except (R.RenderError, ValueError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return env.EXIT_FAIL
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130
    return env.EXIT_ARGS

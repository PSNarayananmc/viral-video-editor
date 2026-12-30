"""doctor — read-only environment check."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys

from . import env, templates

REQUIRED_FILTERS = ["ass", "subtitles", "overlay", "scale", "crop", "gblur", "eq", "fps", "drawtext", "xfade"]
REQUIRED_FLAGS = ["--enable-libass", "--enable-libfreetype", "--enable-libharfbuzz", "--enable-libx264"]


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, env=env.subprocess_env())


def doctor(args) -> int:
    fails = warns = 0

    def ok(msg):
        print(f"  PASS  {msg}")

    def fail(msg):
        nonlocal fails
        fails += 1
        print(f"  FAIL  {msg}")

    def warn(msg):
        nonlocal warns
        warns += 1
        print(f"  WARN  {msg}")

    print("viral-video-editor doctor")
    print(f"  VVE_HOME: {env.home()}")
    print(f"  skill:    {env.skill_dir()}")
    print("\nPython")
    ok(f"Python {sys.version.split()[0]} at {sys.executable}")
    if sys.version_info[:2] != (3, 11):
        warn("Python is not 3.11 (the supported version); packages may differ")
    for mod in ("PIL", "numpy", "jsonschema"):
        try:
            __import__(mod)
            ok(f"module {mod}")
        except Exception as e:  # noqa: BLE001
            fail(f"module {mod}: {e}")
    print("\nFFmpeg")
    try:
        ff, fp = env.ffmpeg(), env.ffprobe()
        ver = _run([ff, "-version"]).stdout.splitlines()[0]
        ok(ver[:90])
        ok(f"ffprobe: {_run([fp, '-version']).stdout.splitlines()[0][:60]}")
        conf = _run([ff, "-hide_banner", "-buildconf"]).stdout
        for flag in REQUIRED_FLAGS:
            (ok if flag in conf else fail)(f"build {flag}")
        filters = {ln.split()[1] for ln in _run([ff, "-hide_banner", "-filters"]).stdout.splitlines() if len(ln.split()) > 2}
        for f in REQUIRED_FILTERS:
            if f in filters:
                ok(f"filter {f}")
            elif f == "xfade":
                warn("filter xfade missing (older FFmpeg): transitions use overlay-based implementation")
            else:
                fail(f"filter {f} missing")
        enc = _run([ff, "-hide_banner", "-encoders"]).stdout
        (ok if "libx264" in enc else fail)("encoder libx264")
    except env.EnvError as e:
        fail(str(e))
    print("\nFonts (SIL OFL, per-user)")
    for fam, weights in env.FONT_FILES.items():
        for wt in weights:
            try:
                p = env.font_path(fam, wt)
                from PIL import ImageFont
                ImageFont.truetype(str(p), 20)
                ok(f"{fam} ({wt})")
            except Exception as e:  # noqa: BLE001
                fail(f"{fam} ({wt}): {e}")
    if (env.home() / "fonts.conf").is_file():
        ok("fontconfig include file for bundled fonts")
    else:
        fail("fonts.conf missing — run install.sh")
    print("\nTemplates")
    try:
        for d in templates.list_templates():
            try:
                templates.get_renderer(d)
                ok(f"{d['id']:6s} {d['name']}")
            except templates.TemplateError as e:
                fail(str(e))
    except templates.TemplateError as e:
        fail(str(e))
    print("\nResources")
    try:
        from . import kit
        inv = kit.available()
        if inv.get("installed"):
            ok(f"Creator Edit Kit (kit/): {len(inv['sfx'])} SFX groups, {len(inv['ui_sfx_styles'])} UI-SFX styles, "
               f"{len(inv['music'])} music tracks, {len(inv['luts'])} LUTs, {len(inv['overlays'])} white overlays")
        else:
            fail("Creator Edit Kit missing (kit/) — dc-12/tr-09…tr-11, kit sound and grades need it")
    except Exception as e:  # noqa: BLE001
        warn(f"kit check skipped: {e}")
    free = shutil.disk_usage(env.home()).free / 2**30
    (ok if free > 2 else fail)(f"free disk {free:.1f} GB")
    try:
        mem = {}
        for ln in open("/proc/meminfo"):
            k, v = ln.split(":")
            mem[k] = int(v.split()[0]) // 1024
        ok(f"RAM {mem['MemTotal']} MB, available {mem['MemAvailable']} MB")
    except Exception:  # noqa: BLE001
        warn("could not read /proc/meminfo")
    print(f"\nResult: {'OK' if not fails else 'PROBLEMS'}  ({fails} failed, {warns} warnings)")
    return env.EXIT_OK if not fails else env.EXIT_ENV

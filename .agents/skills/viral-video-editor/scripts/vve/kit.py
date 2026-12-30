"""The Creator Edit Kit — the skill's primary resource ("use this first").

The kit is vendored inside the skill at `kit/` (owner-provided; see kit/README.md). This module
resolves its assets at render time: SFX, music, LUTs, white-overlay transitions and the fonts.
Everything is a plain file path; nothing is executed.
"""
from __future__ import annotations

from pathlib import Path

from . import env


def kit_dir() -> Path:
    return env.skill_dir() / "kit"


def decode_overlay(name: str, w: int, h: int) -> list:
    """The kit's white overlay MP4 decoded to grayscale frames at (w, h) — pure white on black,
    so a Screen blend is compositing white with each frame's luminance as alpha."""
    import subprocess

    from PIL import Image

    path = overlay(name)
    cmd = [env.ffmpeg(), "-v", "error", "-i", str(path),
           "-vf", f"fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=gray",
           "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, capture_output=True, env=env.subprocess_env())
    if r.returncode != 0 or len(r.stdout) < w * h:
        raise RuntimeError(f"could not decode kit overlay {path}: {r.stderr.decode(errors='replace')[-200:]}")
    return [Image.frombytes("L", (w, h), r.stdout[i:i + w * h]) for i in range(0, len(r.stdout), w * h)]


def sfx(name: str) -> Path:
    """An original synth SFX by (partial) file name, e.g. sfx('whoosh bright') -> .../Whoosh Bright L-R.wav."""
    name = name.strip().lower().replace(" ", "-")
    base = kit_dir() / "01 SFX" / "Original Synth SFX"
    for p in base.rglob("*.wav"):
        stem = p.stem.lower().replace(" ", "-")
        if name in stem:
            return p
    raise FileNotFoundError(f"no kit SFX matches '{name}' (under {base})")


def ui_sfx(style: str, name: str) -> Path:
    """A CC0 UI sound: ui_sfx('glass', 'tap') (12 styles: arcade, cinematic, dreamy, glass, ...)."""
    base = kit_dir() / "01 SFX" / "UI SFX (CC0)" / style
    hits = sorted(p for p in base.glob("*.wav") if name.lower().replace(" ", "-") in p.stem.lower().replace(" ", "-"))
    if not hits:
        raise FileNotFoundError(f"no UI SFX '{name}' in style '{style}'")
    return hits[0]


MUSIC = {"late-night-build": "Late Night Build (90 BPM, loop).mp3", "launch-day": "Launch Day (120 BPM, drop at 0-16).mp3"}


def music(track: str) -> Path:
    return kit_dir() / "02 Music (original, royalty-free)" / MUSIC[track]


LUTS = {"clean-natural": "Clean Natural - Rec709 input.cube",
        "film-500t": "Film 500T - Apple Log input.cube",
        "apple-log-rec709": "Apple Log to Rec709 (convert).cube"}


def lut(name: str) -> Path:
    return kit_dir() / "04 LUTs" / LUTS[name]


OVERLAYS = {"flash-quick": "White Flash - Quick (0.5s).mp4", "flash-soft": "White Flash - Soft (1s).mp4",
            "dip-hold": "White Dip - Hold (1.5s).mp4",
            "sheet-up": "White Sheet Pass - Up.mp4", "sheet-down": "White Sheet Pass - Down.mp4",
            "sheet-left": "White Sheet Pass - Left.mp4", "sheet-right": "White Sheet Pass - Right.mp4",
            "sheet-rise-hold": "White Sheet Rise + Hold (for full-screen graphics).mp4"}


def overlay(name: str) -> Path:
    return kit_dir() / "05 Transitions (white overlays)" / OVERLAYS[name]


def fonts_dir() -> Path:
    return kit_dir() / "03 Fonts & Captions" / "Fonts"


def available() -> dict:
    """Inventory for the agent: what the kit offers (paths not needed at run time)."""
    base = kit_dir()
    if not base.is_dir():
        return {"installed": False}
    return {"installed": True,
            "sfx": sorted({p.parent.name for p in (base / "01 SFX" / "Original Synth SFX").rglob("*.wav")}),
            "ui_sfx_styles": sorted(p.name for p in (base / "01 SFX" / "UI SFX (CC0)").iterdir() if p.is_dir()),
            "music": sorted(MUSIC), "luts": sorted(LUTS), "overlays": sorted(OVERLAYS)}

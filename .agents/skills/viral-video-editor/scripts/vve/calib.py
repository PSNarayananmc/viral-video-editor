"""One-time calibration between Pillow text metrics and libass rendering.

libass sizes fonts from its own metrics, which do not match Pillow's em size exactly
(measured ~1.2x for Poppins SemiBold; different again for the Noto Devanagari variable font).
`calibration()` renders a probe word through FFmpeg/libass once per face, compares the ink
size with Pillow's prediction and caches the scale factor in $VVE_HOME/cache/ass_calibration.json.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

from . import env, textlayout as T

PROBE = {"latin": "Hamburgefonstiv", "dev": "कश्यपरथमवय"}
FACES = {"Poppins SemiBold": ("Poppins", "semibold", "latin"), "Noto Sans Devanagari": ("Noto Sans Devanagari", "semibold", "dev")}


def _cache_path() -> Path:
    return env.home() / "cache" / "ass_calibration.json"


def _ink(img: Image.Image) -> tuple[int, int, int, int]:
    g = img.convert("L")
    px = g.load()
    xs, ys = [], []
    for y in range(g.height):
        for x in range(g.width):
            if px[x, y] > 100:
                xs.append(x)
                ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)


def _measure(ass_name: str, probe: str, size: int = 100) -> tuple[int, int, int, int]:
    W, H = 2600, 600
    ass = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: P,{ass_name},1,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
           f"Dialogue: 0,0:00:00.00,0:00:05.00,P,,0,0,0,,{{\\an7\\pos(40,40)\\fs{size}}}{probe}\n")
    with tempfile.TemporaryDirectory(prefix="vve-cal-") as td:
        ap, png = os.path.join(td, "c.ass"), os.path.join(td, "c.png")
        Path(ap).write_text(ass, encoding="utf-8")
        subprocess.run([env.ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r=30:d=1",
                        "-vf", f"ass=filename={ap}", "-frames:v", "1", "-fps_mode", "passthrough", png],
                       check=True, capture_output=True, env=env.subprocess_env())
        x0, y0, x1, y1 = _ink(Image.open(png))
        return x1 - x0 + 1, y1 - y0 + 1, x0 - 40, y0 - 40   # ink size + ink offset from the \\pos(40,40) anchor


def calibration(force: bool = False) -> dict[str, dict]:
    """Per ASS face: 'scale' (libass \\fs = Pillow size * scale) and 'dx'/'dy' (ink offset from the
    top-left anchor at Pillow size 100, to be scaled by size/100)."""
    p = _cache_path()
    if p.is_file() and not force:
        try:
            return json.load(open(p))
        except Exception:  # noqa: BLE001
            pass
    out = {}
    for ass_name, (fam, weight, kind) in FACES.items():
        fnt = T.font(fam, weight, 100)
        bb = fnt.getbbox(PROBE[kind])
        pw, ph = bb[2] - bb[0], bb[3] - bb[1]
        lw, lh, dx, dy = _measure(ass_name, PROBE[kind])
        out[ass_name] = {"scale": round(((pw / lw) + (ph / lh)) / 2, 4) if lw and lh else 1.0, "dx": dx, "dy": dy}
    p.parent.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(p, "w"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(calibration(force=True), indent=1))

"""Theme from footage — colours and fonts designed from the video itself.

Adapted from the Edit Kit's MIT-licensed `theme/scripts/analyze.py` (vendored at
`third-party/edit-kit` — its copyright notice and MIT licence text are in that folder; see
docs/EDIT_KIT.md) for this skill's engine: samples frames with
FFmpeg, measures light / colour temperature / busyness / dominant colours / the emptiest
3×3 regions, then picks text colour, an accent that contrasts the frame (hue distance plus a
≥ 3:1 contrast check), a lifted caption colour (≥ 4.5:1 on the dark scrim) and a serif + bold
sans pair for the style's mood, mapped onto this skill's OFL fonts.

    theme.analyze("clip.mp4", style="gadzhi") -> dict   (see docs/EDIT_KIT.md for the schema)
    scripts/theme --input clip.mp4 --style gadzhi --out theme.json
"""
from __future__ import annotations

import colorsys
import json
import os
import subprocess
import tempfile

from . import env

# style -> (mood, serif family, sans family, accent family, mono family)
# (families are this skill's OFL fonts standing in for the Edit Kit's type pairs)
MOODS = {
    "creator-explainer": ("clean", "Instrument Serif", "Inter", "cool", None),
    "saas": ("tech", "Instrument Serif", "Inter", "cool", "JetBrains Mono"),
    "motion-explainer": ("tech", "Instrument Serif", "Inter", "cool", "JetBrains Mono"),
    "vox": ("editorial", "Source Serif 4", "Inter", "warm", None),
    "ali-abdaal": ("clean", "Instrument Serif", "Poppins", "cool", None),
    "real-estate": ("luxury", "Source Serif 4 Italic", "Inter", "warm", None),
    "construction": ("industrial", "Source Serif 4 Italic", "Anton", "warm", "JetBrains Mono"),
    "gadzhi": ("luxury", "Source Serif 4 Italic", "Inter", "warm", None),
    "bold-impact": ("bold", "Instrument Serif", "Anton", "warm", None),
    "podcast": ("bold", "Instrument Serif", "Inter", "cool", None),
    "finance": ("tech", "Instrument Serif", "Inter", "cool", "JetBrains Mono"),
    "talking-head": ("clean", "Instrument Serif", "Inter", "warm", None),
}
ACCENTS = {"warm": ["#ffc24b", "#e8b04a", "#ff7a3d", "#ffd400"],
           "cool": ["#2b4bff", "#1ec8ff", "#6f86ff", "#3ef0b0"]}
NEGATIVE = "#ff4a5a"


def _hex_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(rgb):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b) -> float:
    la, lb = sorted([_lum(a), _lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _hue_dist(a, b):
    d = abs(a - b) % 1.0
    return min(d, 1 - d)


def _frames(video: str, n: int = 10) -> tuple[list, float]:
    from PIL import Image
    tmp = tempfile.mkdtemp(prefix="vve-theme-")
    dur = 0.0
    r = subprocess.run([env.ffprobe(), "-hide_banner", "-i", video], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env.subprocess_env()).stderr
    for tok in r.split("Duration: ")[1:2]:
        h, m, s = tok.split(",")[0].split(":")
        dur = int(h) * 3600 + int(m) * 60 + float(s)
    fps = n / max(dur, 1.0)
    subprocess.run([env.ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", video, "-vf",
                    f"fps={fps},scale=192:-2", os.path.join(tmp, "f%02d.png")], check=True,
                   env=env.subprocess_env())
    return [Image.open(os.path.join(tmp, f)) for f in sorted(os.listdir(tmp))], dur


def cap_color(h: str) -> str:
    """Lift the accent until it reads at ≥ 4.5:1 on near-black (captions sit on the scrim)."""
    r, g, b = _hex_rgb(h)
    k = 0.0
    while contrast((int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k)), (20, 20, 20)) < 4.5 and k < 0.9:
        k += 0.05
    return "#%02x%02x%02x" % (int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k))


def analyze(video: str, style: str = "talking-head", accent: str | None = None,
            fonts: tuple[str, str] | None = None) -> dict:
    """Measure the footage and design the theme for one Edit Kit style id."""
    from PIL import ImageStat
    fs, dur = _frames(video)
    lumas, temps, hues, busy = [], [], [], []
    cells = [[0.0] * 3 for _ in range(3)]
    pal: dict = {}
    for f in fs:
        im = f.convert("RGB")
        r, g, b = ImageStat.Stat(im).mean
        lumas.append(0.299 * r + 0.587 * g + 0.114 * b)
        temps.append(r - b)
        q = im.quantize(6).convert("RGB")
        for cnt, col in q.getcolors(64):
            pal[col] = pal.get(col, 0) + cnt
        busy.append(sum(ImageStat.Stat(im.convert("L")).stddev))
        W, H = im.size
        for i in range(3):
            for j in range(3):
                cell = im.convert("L").crop((j * W // 3, i * H // 3, (j + 1) * W // 3, (i + 1) * H // 3))
                cells[i][j] += ImageStat.Stat(cell).stddev[0] / len(fs)
    L, T, B = sum(lumas) / len(lumas), sum(temps) / len(temps), sum(busy) / len(busy)
    dom = sorted(pal.items(), key=lambda kv: -kv[1])[:5]
    for col, _ in dom:
        hh, _, ss = colorsys.rgb_to_hls(*[c / 255 for c in col])
        if ss > 0.12:
            hues.append(hh)
    light = "bright" if L > 150 else "dark" if L < 85 else "mid"
    temp = "warm" if T > 12 else "cool" if T < -8 else "neutral"
    mood, serif, sans, fam, mono = MOODS.get(style, MOODS["talking-head"])
    cands = ACCENTS[fam] + ACCENTS["cool" if fam == "warm" else "warm"][:1]
    avg = tuple(int(sum(c[i] * n for c, n in dom) / sum(n for _, n in dom)) for i in range(3))

    def score(h):
        hh = colorsys.rgb_to_hls(*[c / 255 for c in _hex_rgb(h)])[0]
        return min([_hue_dist(hh, x) for x in hues] or [0.5])

    readable = [c for c in cands + ["#2b4bff", "#c2410c", "#7b3ff2", "#0f9d58"]
                if contrast(_hex_rgb(c), avg) >= 3.0]
    accent = accent or max(readable or cands, key=score)
    text = "#f5f2ea" if light != "bright" else "#ffffff"
    if fonts:
        serif, sans = fonts
    empty = sorted(((cells[i][j], ["top", "middle", "bottom"][i] + "-" + ["left", "center", "right"][j])
                    for i in range(3) for j in range(3)))[:3]
    return {
        "style": style, "mood": mood, "duration": round(dur, 2),
        "footage": {"light": light, "temperature": temp, "busy": round(B, 1),
                    "dominant": ["#%02x%02x%02x" % c for c, _ in dom],
                    "emptiest_regions": [e[1] for e in empty]},
        "theme": {"text": text, "accent": accent, "cap_color": cap_color(accent), "negative": NEGATIVE,
                  "serif": serif, "sans": sans, **({"mono": mono} if mono else {})},
        "notes": [
            "Bright footage: keep the caption scrim and use pills / dark-glass cards; dark or mid footage: bare text with a glow reads well.",
            f"Put headlines in: {', '.join(e[1] for e in empty)} (least detail). Never over the face.",
            "Busy background: give text a pill or card." if B > 150 else "Clean background: bare text is fine.",
            f"Accent {accent} contrasts the frame's dominant colours ({contrast(_hex_rgb(accent), avg):.1f}:1, need ≥ 3); negatives (waiting, wrong, loss) in {NEGATIVE}.",
        ],
    }


def save(theme: dict, path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    json.dump(theme, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return path


def load(path: str) -> dict:
    return json.load(open(path, encoding="utf-8"))

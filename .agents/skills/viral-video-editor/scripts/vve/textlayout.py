"""Text measurement, wrapping and fitting with Pillow/FreeType."""
from __future__ import annotations

from functools import lru_cache

from PIL import ImageFont

from . import env

_cache: dict = {}


def font(family: str, weight: str, size: int) -> ImageFont.FreeTypeFont:
    size = max(4, int(round(size)))
    key = (family, weight, size)
    f = _cache.get(key)
    if f is None:
        path = env.font_path(family, weight)
        f = ImageFont.truetype(str(path), size)
        inst = env.VF_INSTANCES.get(path.name, {}).get(weight)
        if inst:
            try:
                f.set_variation_by_name(inst)
            except Exception:  # FreeType without variation support: default instance
                pass
        _cache[key] = f
    return f


def width(fnt, text: str, tracking: float = 0.0) -> float:
    """Advance width in px. tracking is extra spacing in em."""
    if not text:
        return 0.0
    w = fnt.getlength(text)
    if tracking:
        w += tracking * fnt.size * max(0, len(text) - 1)
    return w


def line_height(fnt) -> float:
    a, d = fnt.getmetrics()
    return (a + d) * 1.0


def wrap(text: str, fnt, max_width: float, tracking: float = 0.0) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for w in words[1:]:
        trial = cur + " " + w
        if width(fnt, trial, tracking) <= max_width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def fit_size(text: str, family: str, weight: str, max_width: float, max_lines: int,
             start: float, minimum: float, tracking: float = 0.0, step: float = 0.02) -> tuple[int, list[str]]:
    """Largest font size (>= minimum) for which `text` wraps into <= max_lines of <= max_width."""
    size = start
    while size >= minimum:
        fnt = font(family, weight, int(round(size)))
        lines = wrap(text, fnt, max_width, tracking)
        if len(lines) <= max_lines and all(width(fnt, ln, tracking) <= max_width for ln in lines):
            return int(round(size)), lines
        size -= step * start
    fnt = font(family, weight, int(round(minimum)))
    return int(round(minimum)), wrap(text, fnt, max_width, tracking)


def draw_tracked(draw, xy, text: str, fnt, fill, anchor_first: str = "ls", tracking: float = 0.0):
    """Draw text with letter tracking (em). xy is the start of the first glyph's baseline/left."""
    x, y = xy
    if not tracking:
        draw.text((x, y), text, font=fnt, fill=fill, anchor=anchor_first)
        return
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill, anchor=anchor_first)
        x += fnt.getlength(ch) + tracking * fnt.size


def has_devanagari(text: str) -> bool:
    return any("\u0900" <= ch <= "\u097F" for ch in text)

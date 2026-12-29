"""Shape library (RGBA layers to composite with graphics.over). All coordinates in pixels."""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from . import graphics as G


def layer(w: int, h: int, ss: int = 1) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    if ss <= 1:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _finish(im: Image.Image, ss: int) -> Image.Image:
    return im.resize((im.width // ss, im.height // ss), Image.LANCZOS) if ss > 1 else im


def gradient(w: int, h: int, top, bottom, horizontal: bool = False) -> Image.Image:
    """Linear gradient background (RGB tuples)."""
    small = Image.new("RGB", (2, 256) if not horizontal else (256, 2))
    px = small.load()
    for i in range(256):
        c = tuple(int(top[k] + (bottom[k] - top[k]) * i / 255) for k in range(3))
        if horizontal:
            px[i, 0] = c; px[i, 1] = c
        else:
            px[0, i] = c; px[1, i] = c
    im = small.resize((w, h), Image.BILINEAR).convert("RGBA")
    return im


def radial_glow(w: int, h: int, centre, radius: float, color, alpha: float = 0.6) -> Image.Image:
    ss = 4
    im = Image.new("RGBA", (w // ss, h // ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    steps = 14
    for i in range(steps, 0, -1):
        r = radius / ss * i / steps
        a = int(alpha * 255 * (1 - i / steps) ** 1.6)
        cx, cy = centre[0] / ss, centre[1] / ss
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(color) + (a,))
    return im.resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(radius / 40))


def rect(box, fill, radius: int = 0, outline=None, width: int = 2, ss: int = 1) -> Image.Image:
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    im, d = layer(max(1, x1 - x0), max(1, y1 - y0), ss)
    b = [0, 0, im.width - 1, im.height - 1]
    if radius > 0:
        d.rounded_rectangle(b, radius=radius * ss, fill=fill, outline=outline, width=width * ss if outline else 0)
    else:
        d.rectangle(b, fill=fill, outline=outline, width=width * ss if outline else 0)
    return _finish(im, ss)


def pill(w: int, h: int, fill, outline=None, width: int = 2) -> Image.Image:
    return rect([0, 0, w, h], fill, h // 2, outline, width)


def line(points, color, width: int = 3, ss: int = 1) -> Image.Image:
    """Polyline in an image sized to its bounding box; returns (img, offset). Use line_at()."""
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    pad = width + 2
    x0, y0 = min(xs) - pad, min(ys) - pad
    im, d = layer(int(max(xs) - x0 + pad), int(max(ys) - y0 + pad), ss)
    d.line([((x - x0) * ss, (y - y0) * ss) for x, y in points], fill=color, width=width * ss, joint="curve")
    return _finish(im, ss), (int(x0), int(y0))


def line_at(frame, points, color, width: int = 3, progress: float = 1.0) -> None:
    """Draw a polyline directly on frame, optionally only the first `progress` of its length."""
    if progress <= 0:
        return
    pts = list(points)
    if progress < 1:
        segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        total = sum(segs) * progress
        out = [pts[0]]
        for i, s in enumerate(segs):
            if total <= 0:
                break
            f = min(1.0, total / s) if s else 1.0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
            total -= s
        pts = out
    d = ImageDraw.Draw(frame)
    d.line(pts, fill=color, width=width, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - width / 2, p[1] - width / 2, p[0] + width / 2, p[1] + width / 2], fill=color)


def arrow(frame, p0, p1, color, width: int = 4, head: int = 18, progress: float = 1.0, curve: float = 0.3) -> None:
    """Hand-drawn style arrow from p0 to p1 bending upward by `curve` of the distance."""
    if progress <= 0:
        return
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - math.dist(p0, p1) * curve
    pts = []
    for i in range(41):
        u = i / 40 * progress
        x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * mx + u * u * p1[0]
        y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * my + u * u * p1[1]
        pts.append((x, y))
    line_at(frame, pts, color, width, 1.0)
    if progress > 0.95:
        ang = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
        for s in (-1, 1):
            a = ang + math.pi + s * 0.5
            line_at(frame, [pts[-1], (pts[-1][0] + math.cos(a) * head, pts[-1][1] + math.sin(a) * head)], color, width)


def circle(w: int, color, outline=None, width: int = 3, ss: int = 2) -> Image.Image:
    return rect([0, 0, w, w], color, w // 2, outline, width, ss)


def ring(w: int, color, width: int, progress: float = 1.0, start_deg: float = -90, ss: int = 2) -> Image.Image:
    im, d = layer(w, w, ss)
    if progress > 0:
        d.arc([width * ss // 2, width * ss // 2, w * ss - width * ss // 2 - 1, w * ss - width * ss // 2 - 1],
              start=start_deg, end=start_deg + 359.9 * min(1.0, progress), fill=color, width=width * ss)
    return _finish(im, ss)


def arc_gauge(w: int, h: int, color, width: int, progress: float, bg=None, ss: int = 2) -> Image.Image:
    """Half-ring speedometer (180° arc)."""
    im, d = layer(w, h, ss)
    box = [width * ss, 0, w * ss - width * ss, h * ss * 2 - width * ss]
    if bg:
        d.arc(box, 180, 360, fill=bg, width=width * ss)
    if progress > 0:
        d.arc(box, 180, 180 + 180 * min(1.0, progress), fill=color, width=width * ss)
    return _finish(im, ss)


def dashed_line(frame, p0, p1, color, width: int = 3, dash: int = 10, gap: int = 8) -> None:
    d = ImageDraw.Draw(frame)
    L = math.dist(p0, p1)
    n = int(L // (dash + gap)) + 1
    for i in range(n):
        a = i * (dash + gap) / L; b = min(1.0, (i * (dash + gap) + dash) / L)
        d.line([(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a), (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b)], fill=color, width=width)


def chevron(w: int, h: int, color, notch: float = 0.3) -> Image.Image:
    ss = 2
    im, d = layer(w, h, ss)
    n = h * notch
    pts = [(0, 0), (w - n, 0), (w, h / 2), (w - n, h), (0, h), (n, h / 2)]
    d.polygon([(x * ss, y * ss) for x, y in pts], fill=color)
    return _finish(im, ss)


def star(w: int, color, points: int = 5) -> Image.Image:
    ss = 2
    im, d = layer(w, w, ss)
    pts = []
    for i in range(points * 2):
        r = w / 2 if i % 2 == 0 else w / 2 * 0.45
        a = -math.pi / 2 + i * math.pi / points
        pts.append(((w / 2 + r * math.cos(a)) * ss, (w / 2 + r * math.sin(a)) * ss))
    d.polygon(pts, fill=color)
    return _finish(im, ss)


def blob(w: int, h: int, color, alpha: float = 1.0, seed: int = 0, wobble: float = 0.25) -> Image.Image:
    """Soft organic blob."""
    rnd = random.Random(seed)
    ss = 2
    im, d = layer(w, h, ss)
    pts = []
    phases = [rnd.uniform(0, 6.28) for _ in range(3)]
    for i in range(72):
        a = i / 72 * 6.283
        r = 1 + wobble * (0.5 * math.sin(3 * a + phases[0]) + 0.3 * math.sin(5 * a + phases[1]) + 0.2 * math.sin(2 * a + phases[2]))
        pts.append(((w / 2 + w / 2 * r * math.cos(a)) * ss, (h / 2 + h / 2 * r * math.sin(a)) * ss))
    d.polygon(pts, fill=tuple(color) + (int(255 * alpha),))
    return _finish(im, ss).filter(ImageFilter.GaussianBlur(w / 18))


def shadowed_box(box, fill, radius: int, shadow=(0, 0, 0, 110), offset=(0, 8), outline=None, width: int = 2, ss: int = 2) -> Image.Image:
    x0, y0, x1, y1 = box
    pad = 30
    im = Image.new("RGBA", (int(x1 - x0 + pad * 2), int(y1 - y0 + pad * 2)), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + offset[1], im.width - pad, im.height - pad + offset[1]], radius=radius, fill=shadow)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    card = rect([pad, pad, im.width - pad, im.height - pad], fill, radius, outline, width, ss)
    im.alpha_composite(card)
    return im


def wavy_underline(frame, x0: float, x1: float, y: float, color, amp: float = 4, period: float = 14, width: int = 4, progress: float = 1.0) -> None:
    if x1 <= x0 or progress <= 0:
        return
    pts = [(x, y + math.sin((x - x0) / period * 6.283) * amp) for x in range(int(x0), int(x0 + (x1 - x0) * progress) + 1, 3)]
    if len(pts) > 1:
        ImageDraw.Draw(frame).line(pts, fill=color, width=width, joint="curve")


def hand_ellipse(frame, cx: float, cy: float, rx: float, ry: float, color, width: int = 4, progress: float = 1.0, seed: int = 1) -> None:
    """Hand-drawn ellipse (slightly irregular, open at the end) around a word."""
    if progress <= 0:
        return
    rnd = random.Random(seed)
    j = [rnd.uniform(-1, 1) for _ in range(6)]
    pts = []
    n = int(60 * min(1.0, progress))
    for i in range(n + 1):
        a = -0.4 + i / 60 * 6.6
        r = 1 + 0.05 * math.sin(3 * a + j[0]) + 0.04 * j[1] * math.sin(a) + (0.04 if i > 50 else 0)
        pts.append((cx + rx * r * math.cos(a) + j[2] * 4, cy + ry * r * math.sin(a) + j[3] * 3))
    if len(pts) > 1:
        ImageDraw.Draw(frame).line(pts, fill=color, width=width, joint="curve")


def strikethrough(frame, x0: float, x1: float, y: float, color, width: int = 5, progress: float = 1.0) -> None:
    if progress <= 0:
        return
    pts = [(x, y + math.sin((x - x0) / 9) * 2.5) for x in range(int(x0), int(x0 + (x1 - x0) * progress) + 1, 3)]
    if len(pts) > 1:
        ImageDraw.Draw(frame).line(pts, fill=color, width=width, joint="curve")


def check(frame, x: float, y: float, s: float, color, width: int = 4, progress: float = 1.0) -> None:
    if progress <= 0:
        return
    p1 = (x - s * 0.45, y); p2 = (x - s * 0.1, y + s * 0.35); p3 = (x + s * 0.5, y - s * 0.4)
    if progress < 0.4:
        f = progress / 0.4
        line_at(frame, [p1, (p1[0] + (p2[0] - p1[0]) * f, p1[1] + (p2[1] - p1[1]) * f)], color, width)
    else:
        line_at(frame, [p1, p2], color, width)
        f = (progress - 0.4) / 0.6
        line_at(frame, [p2, (p2[0] + (p3[0] - p2[0]) * f, p2[1] + (p3[1] - p2[1]) * f)], color, width)


def noise(w: int, h: int, amount: int = 10, seed: int = 0) -> Image.Image:
    """Film-grain overlay."""
    import numpy as np
    rng = np.random.default_rng(seed)
    a = rng.integers(0, amount, size=(h // 2, w // 2), dtype=np.uint8)
    im = Image.fromarray(a, "L").resize((w, h), Image.NEAREST)
    rgba = Image.new("RGBA", (w, h))
    rgba.putalpha(im)
    return rgba


def fit_line(text: str, family: str, weight: str, size: float, max_width: float, minimum: float) -> tuple:
    from . import textlayout as T
    size = float(size)
    while size > minimum and T.width(T.font(family, weight, size), text) > max_width:
        size *= 0.96
    return T.font(family, weight, max(minimum, size)), max(minimum, size)

"""Graphics primitives: transparent RGBA canvases, anti-aliased shapes, textures."""
from __future__ import annotations

import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))


def rgba(color, alpha: float = 1.0) -> tuple[int, int, int, int]:
    return (color[0], color[1], color[2], int(round(max(0.0, min(1.0, alpha)) * 255)))


def shapes(w: int, h: int, ss: int = 2) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Supersampled transparent layer for crisp vector shapes; call `flatten` when done."""
    img = Image.new("RGBA", (int(w) * ss, int(h) * ss), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def flatten(layer: Image.Image, ss: int) -> Image.Image:
    w, h = layer.width // ss, layer.height // ss
    return layer.resize((w, h), Image.LANCZOS)


def over(base: Image.Image, layer: Image.Image, dest=(0, 0)) -> Image.Image:
    """Alpha-composite layer onto base at dest (in place) and return base. Clips to the canvas."""
    x, y = int(dest[0]), int(dest[1])
    if x < 0 or y < 0 or x + layer.width > base.width or y + layer.height > base.height:
        cx0, cy0 = max(0, -x), max(0, -y)
        cx1 = min(layer.width, base.width - x)
        cy1 = min(layer.height, base.height - y)
        if cx1 <= cx0 or cy1 <= cy0:
            return base
        layer = layer.crop((cx0, cy0, cx1, cy1))
        x, y = x + cx0, y + cy0
    base.alpha_composite(layer, (x, y))
    return base


def rounded_box(box, radius: float, fill=None, outline=None, width: int = 1, ss: int = 2) -> Image.Image:
    x0, y0, x1, y1 = [float(v) * ss for v in box]
    layer, d = shapes(int(max(x1, x0 + 1) // ss) + 1, int(max(y1, y0 + 1) // ss) + 1, ss)
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius * ss, fill=fill, outline=outline, width=max(1, int(width * ss)))
    return flatten(layer, ss)


def paper_texture(w: int, h: int, seed: int = 7, base=(6, 6, 6), line=(34, 34, 34), n: int = 900) -> Image.Image:
    """Crumpled-paper look: dark ground with faint short creases (as in the Kinetic Quote reference)."""
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), base)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        pts = [(x, y)]
        for _k in range(rng.randint(2, 6)):
            x += rng.uniform(-40, 40)
            y += rng.uniform(-14, 14)
            pts.append((x, y))
        d.line(pts, fill=line, width=1)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    # vignette
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    v = np.clip(1.08 - 0.22 * r, 0.75, 1.0)[..., None]
    arr = (np.asarray(img).astype(np.float32) * v).clip(0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def grid(w: int, h: int, step: int, color, alpha: float) -> Image.Image:
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    c = rgba(color, alpha)
    for x in range(0, w, step):
        d.line([(x, 0), (x, h)], fill=c, width=1)
    for y in range(0, h, step):
        d.line([(0, y), (w, y)], fill=c, width=1)
    return img


def soft_icon(w: int, h: int, angle_deg: float, size: float, color, alpha: float, ss: int = 2) -> Image.Image:
    """Rounded square with concentric circles, rotated; used as the soft backdrop shape in ci-02."""
    cx, cy = w / 2, h / 2
    s = size * ss
    layer = Image.new("RGBA", (int(s * 1.8), int(s * 1.8)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = int(s * 0.9)
    o = (layer.width - c) / 2
    d.rounded_rectangle([o, o, o + c, o + c], radius=c * 0.27, fill=rgba(color, alpha))
    d.ellipse([o + c * 0.17, o + c * 0.17, o + c * 0.83, o + c * 0.83], fill=rgba((255, 255, 255), alpha * 0.9))
    d.ellipse([o + c * 0.30, o + c * 0.30, o + c * 0.70, o + c * 0.70], fill=rgba(color, alpha * 0.75))
    d.ellipse([o + c * 0.41, o + c * 0.41, o + c * 0.59, o + c * 0.59], fill=rgba((255, 255, 255), alpha * 0.85))
    layer = layer.rotate(angle_deg, resample=Image.BICUBIC, expand=True).resize(
        (layer.width // ss, layer.height // ss), Image.LANCZOS)
    out = canvas(w, h)
    out.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))
    return out


def sweep_band(w: int, h: int, y: float, thickness: float, color, angle_deg: float, blur: float, x_shift: float) -> Image.Image:
    """A black bar (optionally thick, tilted, blurred and offset) used for the band sweep-in."""
    layer, d = shapes(w, h, 1)
    d.rectangle([-w, y - thickness / 2, 2 * w, y + thickness / 2], fill=color)
    if angle_deg:
        layer = layer.rotate(angle_deg, resample=Image.BICUBIC, center=(w / 2 + x_shift, y))
    if blur > 0:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    out = canvas(w, h)
    out.alpha_composite(layer, (int(x_shift), 0))
    return out


def text_image(text: str, fnt, color, tracking: float = 0.0, pad: int = 6) -> tuple[Image.Image, float, float]:
    """Render one line of text tightly; returns (RGBA image, advance width, baseline offset from top)."""
    adv = fnt.getlength(text) + tracking * fnt.size * max(0, len(text) - 1)
    asc, desc = fnt.getmetrics()
    w = int(adv) + 2 * pad
    h = asc + desc + 2 * pad
    img = Image.new("RGBA", (max(1, w), max(1, h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = pad
    for ch in text:
        d.text((x, pad + asc), ch, font=fnt, fill=color, anchor="ls")
        x += fnt.getlength(ch) + tracking * fnt.size
    return img, adv, pad + asc

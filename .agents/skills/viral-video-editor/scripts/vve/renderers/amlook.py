"""The Alight Motion look language, in Pillow (shared by li-01…li-06 and dc-11).

Rebuilt from the owner's AM preset pack (`third-party/alight-motion-pack`, measurements in
`docs/research/amxml_measurements.json`): gradient-filled type, one or two long shadows at AM's
angles (0° = up, clockwise), and a deep glow underneath. AM shadow `size` values are fractions of
the 1920 px scene width, so `length_px = size * frame width`.
"""
from __future__ import annotations

import math

from PIL import Image, ImageFilter

from .. import graphics as G, sprites as S, textlayout as T


def am_rgb(v):
    if isinstance(v, str):
        v = v.lstrip("#")
        return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(v)


def font(gfx, family, weight, size):
    return T.font(family, weight, size)


def _apply_gradient(spr: S.Sprite, c_top, c_bottom, radial=False) -> S.Sprite:
    """Return a copy of the sprite with a gradient filling its ink (through the alpha)."""
    im = spr.img
    if radial:
        small = Image.new("RGB", (2, 2))
        small.putpixel((0, 0), am_rgb(c_top)); small.putpixel((1, 1), am_rgb(c_bottom))
        grad = small.resize(im.size, Image.BILINEAR)
    else:
        grad = Image.new("RGB", im.size)
        d = grad.load()
        for y in range(im.height):
            f = y / max(1, im.height - 1)
            d[0, y] = tuple(int(a + (b - a) * f) for a, b in zip(am_rgb(c_top), am_rgb(c_bottom)))
        grad = grad.resize((1, im.height)).resize(im.size)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(grad, (0, 0), im.getchannel("A"))
    return S.Sprite(out, (spr.ax, spr.ay))


def gradient_text(gfx, text, fnt, c_top, c_bottom, radial=False) -> S.Sprite:
    return _apply_gradient(gfx.sprite(text, fnt, (255, 255, 255)), c_top, c_bottom, radial)


def char_sprites(gfx, text, fnt):
    """[(sprite, x_advance)] per character (spaces advance without a sprite)."""
    out, x = [], 0.0
    for ch in text:
        if ch != " ":
            out.append((gfx.sprite(ch, fnt, (255, 255, 255)), x))
        x += T.width(fnt, ch)
    return out


def _long_shadow(frame, im, px, py, angle_deg, rgb, length_px, alpha=1.0, steps=12):
    """AM longshadow: repeated offset silhouettes along the angle (0° = up, clockwise)."""
    if length_px < 1:
        return
    a = math.radians(angle_deg)
    dx, dy = math.sin(a), -math.cos(a)
    mask = im.getchannel("A")
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for i in range(steps, 0, -1):
        shifted = Image.new("L", mask.size, 0)
        shifted.paste(mask, (int(round(dx * length_px * i / steps)), int(round(dy * length_px * i / steps))))
        col = Image.new("RGBA", mask.size, tuple(rgb) + (int(255 * alpha),))
        sh.paste(col, (0, 0), shifted)
    G.over(frame, sh, (px, py))


def draw(frame, spr, x, y, shadows=(), glow=None, alpha=1.0, dx=0.0, dy=0.0, **kw):
    """Draw one AM-styled sprite: optional glow, then long shadows, then the transformed sprite.

    shadows: ((angle_deg, rgb, length_px, alpha), …) · glow: (rgb, strength 0..1.5)
    dx/dy are pixel offsets; other kw goes to sprites.transform (scale, sx, sy, rot, blur).
    """
    if alpha <= 0.002:
        return
    im = S.transform(spr, **kw)
    x, y = x + dx, y + dy
    px, py = int(round(x - spr.ax * im.width)), int(round(y - spr.ay * im.height))
    if alpha < 0.999:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    if glow:
        rgb, strength = glow
        g = Image.new("RGBA", im.size, tuple(am_rgb(rgb)) + (255,))
        g.putalpha(im.getchannel("A").point(lambda v: int(v * min(1.0, strength))))
        radius = max(3, int(im.height * 0.22))
        G.over(frame, g.filter(ImageFilter.GaussianBlur(radius)), (px, py))
    for angle, rgb, length, sa in shadows:
        _long_shadow(frame, im, px, py, angle, am_rgb(rgb), length, sa)
    G.over(frame, im, (px, py))

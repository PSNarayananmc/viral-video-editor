"""Sprite engine: cached RGBA images (text or shapes) + per-frame transforms + named animations.

A renderer builds sprites once in prepare() and places them every frame:

    place(frame, self.title, x, y, **anim(t, 0.4, "rise"))

`anim()` returns transform keywords (scale, dx, dy, alpha, blur, rot, sx, sy); anything not
given is at rest. Blur levels are cached per sprite so blurred text costs nothing per frame.
"""
from __future__ import annotations

import math

from PIL import Image, ImageFilter

from . import easing as E, graphics as G, textlayout as T


class Sprite:
    def __init__(self, img: Image.Image, anchor: tuple[float, float] = (0.5, 0.5)):
        self.img = img
        self.ax, self.ay = anchor
        self._blur: dict[int, Image.Image] = {}
        self._scale: dict[tuple, Image.Image] = {}

    @property
    def w(self) -> int:
        return self.img.width

    @property
    def h(self) -> int:
        return self.img.height

    def blurred(self, radius: int) -> Image.Image:
        r = max(0, int(round(radius)))
        if r not in self._blur:
            self._blur[r] = self.img.filter(ImageFilter.GaussianBlur(r)) if r else self.img
        return self._blur[r]


def text(text: str, fnt, color, tracking: float = 0.0, pad: int | None = None, anchor=None) -> Sprite:
    """Sprite of one line of text. Default anchor: horizontal centre, baseline (for aligning words)."""
    img, adv, base = G.text_image(text, fnt, tuple(color) + (255,), tracking, 6 if pad is None else pad)
    return Sprite(img, anchor or (0.5, base / img.height))


def transform(spr: Sprite, scale=1.0, sx=1.0, sy=1.0, rot=0.0, alpha=1.0, blur=0.0) -> Image.Image:
    im = spr.blurred(blur)
    if abs(scale - 1) > 1e-3 or abs(sx - 1) > 1e-3 or abs(sy - 1) > 1e-3:
        w, h = max(1, int(round(im.width * scale * sx))), max(1, int(round(im.height * scale * sy)))
        im = im.resize((w, h), Image.BICUBIC, reducing_gap=2.0)
    if abs(rot) > 0.05:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * max(0.0, alpha)))
        im = im.copy()
        im.putalpha(a)
    return im


def place(frame: Image.Image, spr: Sprite, x: float, y: float, **kw) -> None:
    """Draw spr on frame so that its anchor lands on (x, y), after the transform in kw."""
    if kw.get("alpha", 1.0) <= 0.002 or kw.get("scale", 1.0) <= 0.002:
        return
    im = transform(spr, **{k: v for k, v in kw.items() if k not in ("dx", "dy")})
    ax, ay = spr.ax, spr.ay
    G.over(frame, im, (int(round(x + kw.get("dx", 0.0) - ax * im.width)), int(round(y + kw.get("dy", 0.0) - ay * im.height))))


# ---- named animations: keywords for place() at time t; rest = all defaults ----
def anim(t: float, t0: float, kind: str = "rise", dur: float = 0.4, **o) -> dict:
    """kind: rise · drop · pop · fade · blur · slide_l · slide_r · flip · stretch · zoom · none"""
    p = E.progress(t, t0, t0 + dur)
    if p >= 1:
        return {}
    if p <= 0:
        return {"alpha": 0.0}
    out = {}
    if kind == "rise":
        out = {"dy": (1 - E.out_expo(p)) * o.get("dist", 60), "alpha": min(1.0, p * 2.5)}
    elif kind == "drop":
        out = {"dy": -(1 - E.out_cubic(p)) * o.get("dist", 160), "alpha": min(1.0, p * 3)}
    elif kind == "bounce":
        out = {"dy": -(1 - E.out_bounce(p)) * o.get("dist", 160), "alpha": min(1.0, p * 3)}
    elif kind == "pop":
        s = E.out_back(p, o.get("overshoot", 1.7))
        out = {"scale": max(0.01, s), "alpha": min(1.0, p * 4)}
    elif kind == "fade":
        out = {"alpha": E.in_out_quad(p)}
    elif kind == "blur":
        out = {"blur": (1 - E.out_cubic(p)) * o.get("blur", 14), "alpha": p, "scale": E.mix(o.get("from_scale", 1.08), 1.0, E.out_cubic(p))}
    elif kind == "slide_l":
        out = {"dx": -(1 - E.out_expo(p)) * o.get("dist", 120), "alpha": min(1.0, p * 2)}
    elif kind == "slide_r":
        out = {"dx": (1 - E.out_expo(p)) * o.get("dist", 120), "alpha": min(1.0, p * 2)}
    elif kind == "flip":
        out = {"sx": max(0.01, E.out_back(p, 1.2))}
    elif kind == "stretch":
        out = {"sy": E.mix(o.get("from_scale", 1.8), 1.0, E.out_elastic(p)), "sx": E.mix(0.6, 1.0, E.out_elastic(p))}
    elif kind == "zoom":
        out = {"scale": E.mix(o.get("from_scale", 1.6), 1.0, E.out_expo(p)), "alpha": min(1.0, p * 3)}
    elif kind == "elastic":
        out = {"scale": max(0.01, E.out_elastic(p)), "alpha": min(1.0, p * 4)}
    return out


def exit_anim(t: float, t1: float, kind: str = "rise", dur: float = 0.3, **o) -> dict:
    """Keywords that take a resting sprite away at t1 (reverse of anim)."""
    p = E.progress(t, t1, t1 + dur)
    if p <= 0:
        return {}
    if p >= 1:
        return {"alpha": 0.0}
    if kind == "rise":
        return {"dy": -E.in_quad(p) * o.get("dist", 60), "alpha": 1 - p}
    if kind == "drop":
        return {"dy": E.in_quad(p) * o.get("dist", 160), "alpha": 1 - p}
    if kind == "zoom":
        return {"scale": E.mix(1.0, o.get("to_scale", 1.5), E.in_quad(p)), "alpha": 1 - p}
    if kind == "blur":
        return {"blur": p * o.get("blur", 14), "alpha": 1 - p}
    return {"alpha": 1 - p}


def merge(*dicts: dict) -> dict:
    """Combine animation keyword dicts (later values add; alpha multiplies; scale multiplies)."""
    out: dict = {}
    for d in dicts:
        for k, v in d.items():
            if k in ("alpha", "scale", "sx", "sy") and k in out:
                out[k] = out[k] * v
            elif k in ("dx", "dy", "rot", "blur") and k in out:
                out[k] = out[k] + v
            else:
                out[k] = v
    return out


def typed(text: str, t: float, t0: float, cps: float) -> tuple[str, bool]:
    """Substring of text visible at time t (characters per second) and whether a caret shows."""
    n = 0 if t < t0 else min(len(text), int((t - t0) * cps + 1e-6))
    return text[:n], n < len(text) and int(t * 2.5) % 2 == 0


def wiggle(t: float, amp: float = 1.0, speed: float = 6.0, seed: float = 0.0) -> dict:
    return {"rot": math.sin(t * speed + seed) * amp, "dx": math.cos(t * speed * 1.3 + seed) * amp * 2}


def fmt_number(v: float, decimals: int = 0, prefix: str = "", suffix: str = "", comma: bool = True) -> str:
    s = f"{v:,.{decimals}f}" if comma else f"{v:.{decimals}f}"
    return prefix + s + suffix

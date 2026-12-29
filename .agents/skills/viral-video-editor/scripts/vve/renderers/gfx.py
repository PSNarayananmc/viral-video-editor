"""Shared base for Pillow (graphics layer) renderers: fonts, fitting, sprites, backgrounds."""
from __future__ import annotations

from .. import easing as E, graphics as G, sprites as S, textlayout as T
from .base import Renderer, register  # noqa: F401  (register re-exported for convenience)


class Gfx(Renderer):
    has_graphics = True
    portrait_scale = 1.0

    def prepare(self):
        c = self.ctx
        self.c, self.w, self.h, self.dur = c, c.w, c.h, c.duration
        self.p = {k: float(v) for k, v in c.design["animation"].items()}
        self.unit = c.w / 1280 * (self.p.get("portrait_scale", self.portrait_scale) if c.h > c.w else 1.0)
        self.typo = c.design["typography"]
        self._cache: dict = {}
        self.setup()

    def setup(self) -> None:  # override: build sprites
        pass

    def draw(self, t: float, img) -> None:  # override: paint time t onto the RGBA canvas
        raise NotImplementedError

    def graphics(self, t: float, frame: int):
        img = G.canvas(self.w, self.h)
        self.draw(t, img)
        return img

    # ---- helpers ----
    def px(self, ratio: float) -> float:
        """Ratio of the 1280-unit grid -> pixels."""
        return ratio * self.unit * 1280

    def pal(self, key: str, fallback: str = "#000000"):
        return self.c.pal(key, fallback)

    def font(self, size: float, family: str | None = None, weight: str | None = None):
        return T.font(family or self.typo["family"], weight or self.typo["weight"], size)

    def fit_font(self, text: str, start: float, max_w: float, minimum: float = 0.02, family=None, weight=None, tracking: float = 0.0):
        """Largest font (size ratio start..minimum) whose single line fits max_w pixels."""
        fam, wt = family or self.typo["family"], weight or self.typo["weight"]
        size = self.px(start)
        while size > self.px(minimum) and T.width(T.font(fam, wt, size), text, tracking) > max_w:
            size *= 0.95
        return T.font(fam, wt, max(self.px(minimum), size)), max(self.px(minimum), size)

    def sprite(self, text: str, fnt, color, tracking: float = 0.0, anchor=None) -> S.Sprite:
        key = (text, fnt.size, fnt.path, color, tracking, anchor)
        sp = self._cache.get(key)
        if sp is None:
            sp = S.text(text, fnt, color, tracking, anchor=anchor)
            if len(self._cache) > 400:
                self._cache.clear()
            self._cache[key] = sp
        return sp

    def wrapped(self, text: str, fnt, max_w: float, tracking: float = 0.0) -> list[str]:
        return T.wrap(text, fnt, max_w, tracking) if hasattr(T, "wrap") else _wrap(text, fnt, max_w)

    def lines(self, text: str, fnt, color, max_w: float, tracking: float = 0.0) -> list:
        return [self.sprite(l, fnt, color, tracking) for l in self.wrapped(text, fnt, max_w, tracking)]

    def word_sprites(self, line: str, fnt, color, tracking: float = 0.0) -> list:
        """[(sprite, x_offset)] for each word with real spaces, offsets from the line start."""
        out, x = [], 0.0
        space = fnt.getlength(" ")
        for i, w in enumerate(line.split(" ")):
            if i:
                x += space
            sp = self.sprite(w, fnt, color, tracking)
            out.append((sp, x))
            x += T.width(fnt, w, tracking)
        return out

    def bg_frame(self, color=None, top=None, bottom=None, alpha: float = 1.0) -> G.Image.Image:
        img = G.canvas(self.w, self.h)
        if top is not None:
            from . import shapes as SH
            G.over(img, SH.gradient(self.w, self.h, top, bottom))
        elif color is not None:
            G.over(img, G.rounded_box([0, 0, self.w - 1, self.h - 1], 0, fill=tuple(color) + (int(255 * alpha),), ss=1))
        return img

    def put(self, frame, spr: S.Sprite, x: float, y: float, **kw) -> None:
        S.place(frame, spr, x, y, **kw)

    def text_fit_center(self, frame, text, y, start, max_w_ratio, color, minimum=0.02, t0=0.0, kind="rise", dur=0.4, tracking=0.0, family=None, weight=None, **kw):
        fnt, size = self.fit_font(text, start, max_w_ratio * self.w, minimum, family, weight, tracking)
        self.put(frame, self.sprite(text, fnt, color, tracking), self.w / 2, y, **S.merge(S.anim(t, t0, kind, dur), kw))
        return size


def _wrap(text: str, fnt, max_w: float, tracking: float = 0.0) -> list[str]:
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if cur and T.width(fnt, trial, tracking) > max_w:
            lines.append(cur); cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines

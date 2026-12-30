"""Shared base for Pillow (graphics layer) renderers: fonts, fitting, sprites, backgrounds."""
from __future__ import annotations

from .. import easing as E, graphics as G, sprites as S, textlayout as T, env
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
    def ay(self, default: float) -> float:
        """Vertical anchor (px) for caption blocks: the content's face-aware `anchor_y` when the plan set one."""
        return float(self.c.content.get("anchor_y", default)) * self.h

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

    # ---- reference geometry: measurements of the MotionVid preview at its hold frame ----
    def ref(self) -> dict:
        """{size, ink_bbox (fractions), bg, palette, ink} of the first resolved reference, or {}."""
        if not hasattr(self, "_ref"):
            import json
            self._ref = {}
            titles = {t.lower() for t in self.c.design.get("reference", {}).get("titles", [])}
            gp = env.skill_dir() / "docs/research/reference_geometry.json"
            if titles and gp.is_file():
                g = json.load(open(gp, encoding="utf-8"))
                self._ref = next((g[k] for k in g if g[k].get("title", "").lower() in titles), {}) or {}
        return self._ref

    def ref_w(self, default_ratio: float) -> float:
        """Ink width of the reference hold frame in px for this frame width (falls back to the ratio)."""
        b = self.ref().get("ink_bbox")
        if b and (b[2] - b[0]) < 0.92:
            return (b[2] - b[0]) * self.w
        return default_ratio * self.w

    def ref_box(self):
        b = self.ref().get("ink_bbox")
        return (b[0] * self.w, b[1] * self.h, b[2] * self.w, b[3] * self.h) if b else None

    def fit_width(self, text: str, family: str, weight: str, target_w: float, minimum: float = 0.02, tracking: float = 0.0):
        """Largest font whose single line is exactly target_w px wide."""
        lo, hi = self.px(minimum), max(self.px(0.5), target_w)
        for _ in range(18):
            mid = (lo + hi) / 2
            if T.width(T.font(family, weight, int(mid)), text, tracking) > target_w:
                hi = mid
            else:
                lo = mid
        size = max(self.px(minimum), int(lo))
        return T.font(family, weight, size), size

    def fit_block(self, text: str, family: str, weight: str, target_w: float, max_lines: int = 3, target_h: float | None = None, minimum: float = 0.02, start: float = 0.4, tracking: float = 0.0):
        """Largest font whose wrapped lines fit target_w (and target_h) in at most max_lines lines."""
        lo, hi = self.px(minimum), self.px(start)
        best = lo
        for _ in range(14):
            mid = (lo + hi) / 2
            f = T.font(family, weight, int(mid))
            lines = self.wrapped(text, f, target_w, tracking)
            if len(lines) > max_lines or (target_h and len(lines) * T.line_height(f) > target_h) or max(T.width(f, l, tracking) for l in lines) > target_w:
                hi = mid
            else:
                best = mid; lo = mid
        size = max(self.px(minimum), int(best))
        f = T.font(family, weight, size)
        return f, size, self.wrapped(text, f, target_w, tracking)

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

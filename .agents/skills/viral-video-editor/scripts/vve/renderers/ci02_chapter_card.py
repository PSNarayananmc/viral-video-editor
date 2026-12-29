"""ci-02 chapter-card — cinematic chapter title card.

Reference: MotionVid "Chapter Ribbon" (measured 2026-12-28: lavender graph-paper backdrop with a
soft rotating icon shape; black band sweeps in as a blurred stroke within 0.3 s; title types on
above the band from ~1.0 s; tiny "CHAPTER 1" label inside the band).
"""
from __future__ import annotations

import math

from .. import easing as E, graphics as G, textlayout as T
from .base import Renderer, register


@register("ci02_chapter_card")
class ChapterCard(Renderer):
    has_graphics = True

    def prepare(self):
        c, d = self.ctx, self.ctx.design
        self.p = {k: float(v) for k, v in d["animation"].items()}
        self.unit = c.w / 1280 * (self.p["portrait_scale"] if c.h > c.w else 1.0)
        self.band_y = self.p["band_y"] * c.h
        self.band_h = max(3, int(round(self.p["band_h"] * self.unit)))
        self.bg = c.pal("background", "#D7DFF0")
        self.ink = c.pal("ink", "#000000")
        self.title_color = c.pal("title_color", "#0B0B10")
        self.icon = (238, 241, 249)
        self.grid_color = (185, 195, 220)
        self.label = (self.ctx.content.get("chapter_label") or "CHAPTER 1").upper()
        title = (self.ctx.content.get("title") or "").strip()
        if not title:
            raise ValueError("ci-02 needs a non-empty 'title'")
        self.title = title
        start = self.p["title_size"] * self.unit * 1280
        minimum = start * 0.5
        maxw = self.p["title_max_width"] * c.w
        fam, wt = d["typography"]["family"], d["typography"]["weight"]
        self.size, self.lines = T.fit_size(title, fam, wt, maxw, self.p["title_max_lines"], start, minimum, step=0.03)
        self.fnt = T.font(fam, wt, self.size)
        self.lh = T.line_height(self.fnt) * self.p["line_height"]
        self.type_start = self.p["type_start"]
        self.type_dur = self.p["type_duration"]
        self.type_cps = len(self.title) / self.type_dur
        self.label_f = T.font(fam, "semibold", max(9, int(self.band_h * self.p["label_size"])))
        self._icon_cache: dict[int, G.Image.Image] = {}

    def _title_drawn(self, t: float) -> int:
        return int(max(0.0, t - self.type_start) * self.type_cps + 1e-6) if t >= self.type_start else 0

    def graphics(self, t: float, frame: int):
        c, p = self.ctx, self.p
        img = G.canvas(c.w, c.h)
        G.over(img, G.rounded_box([0, 0, c.w - 1, c.h - 1], 0, fill=self.bg + (int(p["tint_alpha"] * 255),), ss=1))
        G.over(img, G.grid(c.w, c.h, max(8, int(p["grid_step"] * self.unit)), self.grid_color, p["grid_alpha"]))
        # soft rotating icon
        angle = p["icon_speed"] * t
        key = int(angle // 2)
        if key not in self._icon_cache:
            if len(self._icon_cache) > 6:
                self._icon_cache.clear()
            self._icon_cache[key] = G.soft_icon(c.w, c.h, key * 2, p["icon_size"] * c.w, self.icon, p["icon_alpha"])
        G.over(img, self._icon_cache[key])

        # band sweep-in
        sp = E.ease("out_expo", E.progress(t, p["band_start"], p["band_end"]))
        thick = self.band_h * E.mix(p["sweep_thickness"], 1.0, sp)
        blur = p["sweep_blur"] * (1 - sp) * self.unit
        angle_b = p["sweep_angle"] * (1 - sp)
        x_shift = E.mix(-0.45 * c.w, 0.0, sp)
        G.over(img, G.sweep_band(c.w, c.h, self.band_y, thick, self.ink + (255,), angle_b, blur, x_shift))
        if sp < 0.85:
            return img
        # inner white segments + label
        seg_h = max(1, int(round(self.band_h * p["segment_h"])))
        y0 = self.band_y - seg_h / 2
        for xa, xb in ((p["seg_l0"], p["seg_l1"]), (p["seg_r0"], p["seg_r1"])):
            G.over(img, G.rounded_box([xa * c.w, y0, xb * c.w, y0 + seg_h], 0, fill=(255, 255, 255, 255), ss=1))
        lw = T.width(self.label_f, self.label, 0.18)
        lab = G.text_image(self.label, self.label_f, (255, 255, 255, 255), 0.18)
        G.over(img, lab[0], (int(c.w / 2 - lw / 2 - 6), int(self.band_y - lab[2] + seg_h / 2)))

        # title types on above the band, left aligned, bottom line resting on the band
        n = min(len(self.title), self._title_drawn(t))
        if n <= 0:
            return img
        shown = self.title[:n]
        # split the visible text into the same lines as the final layout (prefix of each line)
        remaining = n
        y_bottom = self.band_y - p["title_gap"] * self.unit
        x0 = p["title_x"] * c.w
        for li, line in enumerate(self.lines):
            take = min(len(line), remaining)
            remaining -= take
            if take > 0:
                part = line[:take]
                y_base = y_bottom - (len(self.lines) - 1 - li) * self.lh - (self.lh - T.line_height(self.fnt)) * 0.5
                im, adv, base = G.text_image(part, self.fnt, self.title_color + (255,))
                G.over(img, im, (int(x0 - 6), int(y_base - base)))
            if remaining <= 0:
                break
        return img

    def video_filters(self):
        return [f"gblur=sigma={self.p['backdrop_blur']:.0f}", "eq=saturation=0.35:brightness=0.02"]

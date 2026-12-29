"""kt-01 word-impact — kinetic typography.

Reference: MotionVid "Kinetic Quote" (measured 2026-12-28: punch-in 0.27-0.70 s, second line
1.0-2.1 s, block shrink ~1.45-1.85 s, dark-red rule draws behind line two, near-black paper).
Fixed design lives here; all wording comes from the content file.
"""
from __future__ import annotations

from PIL import Image

from .. import easing as E, graphics as G, textlayout as T
from .base import Renderer, register


@register("kt01_word_impact")
class WordImpact(Renderer):
    has_graphics = True

    def prepare(self):
        c, d = self.ctx, self.ctx.design
        a = d["animation"]
        self.p = {k: float(v) for k, v in a.items()}
        txt = self.ctx.content.get("text", "").strip()
        l1 = (self.ctx.content.get("line1") or "").strip()
        l2 = (self.ctx.content.get("line2") or "").strip()
        if not (l1 and l2):
            words = txt.split()
            if len(words) < 2:
                raise ValueError("kt-01 needs at least two words (text) or both line1 and line2")
            cut = (len(words) + 1) // 2
            l1, l2 = " ".join(words[:cut]), " ".join(words[cut:])
        l1, l2 = l1.upper(), l2.upper()
        start, minimum = self.p["font_start"] * c.w, self.p["font_min"] * c.w
        maxw = self.p["max_width"] * c.w
        s1, _ = T.fit_size(l1, "Anton", "regular", maxw, 1, start, minimum, self.p["tracking"])
        s2, _ = T.fit_size(l2, "Anton", "regular", maxw, 1, start, minimum, self.p["tracking"])
        self.size = min(s1, s2)
        self.fnt = T.font("Anton", "regular", self.size)
        self.w1, self.w2 = l1.split(), l2.split()
        self.tracking = self.p["tracking"]
        self.lh = T.line_height(self.fnt)
        gap = self.p["line_gap"] * self.size
        self.block_h = self.lh * 2 + gap
        self.cy = self.p["center_y"] * c.h
        self.texture = G.paper_texture(c.w, c.h, seed=11, base=(6, 6, 6), line=(36, 36, 36), n=int(900 * c.w / 1080))
        self.backdrop_alpha = float(self.ctx.content.get("backdrop_alpha", self.p["backdrop_alpha"]))
        self.white = (255, 255, 255)
        self.grey = c.pal("entrance_color", "#9A9A9A")
        self.rule = c.pal("rule_color", "#3A0A0E")

    def _slots(self, words: list[str]):
        """Resting-state centre positions of each word on a centred line whose top is y_top."""
        f = self.fnt
        widths = [T.width(f, w, self.tracking) for w in words]
        space = T.width(f, " ", 0) * self.p["space_scale"]
        total = sum(widths) + space * (len(words) - 1)
        x = (self.ctx.w - total) / 2
        out = []
        for w, wd in zip(words, widths):
            out.append((x + wd / 2, wd))
            x += wd + space
        return out, total

    def _word(self, word: str, size: int, sx: float, color, alpha: float):
        f = T.font("Anton", "regular", size)
        img, adv, base = G.text_image(word, f, color + (int(alpha * 255),), self.tracking)
        if abs(sx - 1.0) > 0.01:
            nw = max(1, int(img.width * sx))
            resized = img.resize((nw, img.height), Image.BILINEAR)
            resized = resized.crop((0, 0, nw, img.height))
            return resized, adv * sx, base
        return img, adv, base

    def graphics(self, t: float, frame: int):
        c, p = self.ctx, self.p
        img = self.texture.convert("RGBA")
        img.putalpha(int(self.backdrop_alpha * 255))
        # block scale: large during the punch-in, settles to 1
        bs = E.mix(p["large_scale"], 1.0, E.ease("in_out_cubic", E.progress(t, p["shrink_start"], p["shrink_end"])))
        y_top_large = self.cy - self.block_h / 2
        # line tops in resting coordinates
        l1_top = y_top_large
        l2_top = y_top_large + self.lh + p["line_gap"] * self.size
        # --- rule behind line 2 ---
        rp = E.ease("out_cubic", E.progress(t, p["rule_start"], p["rule_end"]))
        slots2, total2 = self._slots(self.w2)
        if rp > 0:
            rule_w = total2 * p["rule_width"] * rp
            ymid = (l2_top + self.lh * 0.52 - self.cy) * bs + self.cy
            thick = max(1, int(self.size * p["rule_thickness"] * bs))
            layer, dr = G.shapes(c.w, c.h, 1)
            dr.rectangle([(c.w - rule_w * bs) / 2, ymid - thick / 2, (c.w + rule_w * bs) / 2, ymid + thick / 2], fill=self.rule + (255,))
            G.over(img, layer)

        def place(word, cx, cy_word, size, sx, color, alpha):
            im, adv, base = self._word(word, size, sx, color, alpha)
            # centre the word image on its (scaled) slot centre
            px = int((cx - self.ctx.w / 2) * bs + self.ctx.w / 2 - adv / 2)
            py = int((cy_word - self.cy) * bs + self.cy - base + (self.lh - base) * 0)
            G.over(img, im, (px, py))

        # --- line 1: words squash in (tall/narrow -> normal), grey -> white ---
        slots1, _ = self._slots(self.w1)
        for i, (word, (cx, wd)) in enumerate(zip(self.w1, slots1)):
            t0 = p["line1_start"] + i * p["word_stagger"]
            pr = E.progress(t, t0, t0 + p["word_entrance"])
            if pr <= 0:
                continue
            e = E.ease("out_expo", pr)
            sx = E.mix(p["enter_sx"], 1.0, e)
            sy = E.mix(p["enter_sy"], 1.0, e)
            alpha = min(1.0, pr / 0.3)
            col = E.mix_color(self.grey, self.white, E.clamp01((pr - 0.45) / 0.55))
            size = int(self.size * bs * sy)
            place(word, cx, l1_top, size, sx / sy, col, alpha)

        # --- line 2: words drop in large and grey, settle to size ---
        for i, (word, (cx, wd)) in enumerate(zip(self.w2, slots2)):
            t0 = p["line2_start"] + i * p["line2_stagger"]
            pr = E.progress(t, t0, t0 + p["line2_entrance"])
            if pr <= 0:
                continue
            e = E.ease("out_cubic", pr)
            sc = E.mix(p["line2_enter_scale"], 1.0, e)
            col = E.mix_color(self.grey, self.white, E.clamp01((pr - 0.5) / 0.5))
            place(word, cx, l2_top - (sc - 1) * self.lh * 0.5, int(self.size * bs * sc), 1.0, col, min(1.0, pr / 0.25))
        return img

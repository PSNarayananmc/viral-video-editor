"""Minimalist mi-01 … mi-03 and experimental ex-01 … ex-03."""
from __future__ import annotations

import math
import random

from PIL import ImageDraw, ImageFilter

from .. import easing as E, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from .dc_group import _left


@register("mi01_centered_type")
class CenteredType(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.name, self.role = str(c.content.get("name", "")), str(c.content.get("role", "")).upper()
        fnt, self.size = self.fit_font(self.name, p["font_start"], 0.8 * self.w, 0.02, "Source Serif 4", "regular")
        self.ns = self.sprite(self.name, fnt, self.pal("text"))
        self.rs = self.sprite(self.role, self.font(self.px(p["sub_size"]), "Inter", "medium"), self.pal("sub"), tracking=p["tracking"]) if self.role else None

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        cy = self.h * 0.5
        self.put(img, self.ns, self.w / 2, cy, **S.anim(t, 0.2, "fade", 1.0))
        k = E.out_cubic(E.progress(t, 0.8, 0.8 + p["line_dur"]))
        if k > 0:
            lw = self.px(p["line_w"]) * k
            SH.line_at(img, [(self.w / 2 - lw / 2, cy + self.size * 0.55), (self.w / 2 + lw / 2, cy + self.size * 0.55)], self.pal("line") + (255,), max(1, int(self.px(0.0015))))
        if self.rs:
            self.put(img, self.rs, self.w / 2, cy + self.size * 1.1, **S.anim(t, 1.1, "fade", 0.8))


@register("mi02_line_lower_third")
class LineLowerThird(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.name, self.role = str(c.content.get("name", "")), str(c.content.get("role", ""))
        fnt, self.size = self.fit_font(self.name, p["font_start"], 0.6 * self.w, 0.02, "Inter", "semibold")
        self.ns = self.sprite(self.name, fnt, self.pal("text"))
        self.rs = self.sprite(self.role, self.font(self.px(p["sub_size"]), "Inter", "regular"), self.pal("sub"))
        self.lh = self.px(p["line_h"]) * 1.3

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        a = S.anim(t, 0.2, "slide_r", p["slide"], dist=self.w * 0.2)
        x, y = self.w * p["x"], self.h * p["y"]
        k = E.out_cubic(E.progress(t, 0.1, 0.6))
        G.over(img, SH.rect([0, 0, self.px(0.004), self.lh * k], self.pal("line") + (255,), 0), (int(x), int(y - self.lh * k * 0.6)))
        S.place(img, _left(self.ns), x + self.px(0.025) + a.get("dx", 0), y - self.size * 0.1, alpha=a.get("alpha", 1))
        S.place(img, _left(self.rs), x + self.px(0.025) + a.get("dx", 0), y + self.size * 0.9, alpha=a.get("alpha", 1))


@register("mi03_paper_quote")
class PaperQuote(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.q = str(c.content.get("quote", ""))
        self.acc = {w.lower() for w in c.content.get("accent_words", [])}
        fnt, self.size = self.fit_font(self.q[:20], p["font_start"], p["max_width"] * self.w, 0.02, "Source Serif 4", "regular")
        self.fnt = fnt
        self.ifnt = self.font(self.size, "Source Serif 4 Italic", "italic")
        self.lines = self.wrapped(self.q, fnt, p["max_width"] * self.w)
        self.rows = []
        for line in self.lines:
            row, x = [], 0.0
            for i, w in enumerate(line.split(" ")):
                it = w.lower().strip(".,!?") in self.acc
                sp = self.sprite(w, self.ifnt if it else fnt, self.pal("italic" if it else "text"))
                row.append((sp, x, it))
                x += (self.ifnt if it else fnt).getlength(w) + fnt.getlength(" ")
            self.rows.append((row, x))
        self.lh = self.size * p["line_gap"]

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        n = len(self.rows)
        top = self.h / 2 - (n - 1) * self.lh / 2
        for li, (row, rw) in enumerate(self.rows):
            y = top + li * self.lh
            x0 = self.w / 2 - rw / 2
            for sp, x, it in row:
                S.place(img, _left(sp), x0 + x, y, **S.anim(t, 0.1 + li * 0.4 + x / self.w * 0.8, "fade", 0.4))
                if it:
                    k = E.out_cubic(E.progress(t, p["circle_start"], p["circle_start"] + p["circle_dur"]))
                    if k > 0:
                        SH.hand_ellipse(img, x0 + x + sp.w / 2, y - self.size * 0.3, sp.w / 2 + self.size * 0.15, self.size * 0.55, self.pal("accent") + (255,), 3, k)


@register("ex01_neon_sign")
class NeonSign(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.text, self.sub = str(c.content.get("text", "LATE SHOW")).upper(), str(c.content.get("subtitle", ""))
        fnt, self.size = self.fit_font(self.text, p["font_start"], 0.7 * self.w, 0.03, "Inter", "bold")
        self.spr = self.sprite(self.text, fnt, self.pal("text"))
        self.glow = self.sprite(self.text, fnt, self.pal("glow"))
        self.sub_s = self.sprite(self.sub, self.font(self.px(p["script_size"]) * 1.2, "Caveat", "bold"), self.pal("cyan")) if self.sub else None
        self.rnd = random.Random(2)

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        bh = self.h * 0.05
        for r in range(int(self.h / bh) + 1):
            dr.line([(0, r * bh), (self.w, r * bh)], fill=(30, 30, 36, 255), width=2)
            off = (r % 2) * self.w * 0.08
            for x in range(int(off), int(self.w), int(self.w * 0.16)):
                dr.line([(x, r * bh), (x, (r + 1) * bh)], fill=(30, 30, 36, 255), width=2)
        G.over(img, d)
        flick = 1.0 if t > p["flicker_dur"] else (1.0 if self.rnd.random() < t / p["flicker_dur"] * 1.3 else 0.15)
        cx, cy = self.w / 2, self.h * 0.52
        if self.sub_s:
            self.put(img, self.sub_s, cx, cy - self.size * 1.3, **S.anim(t, 0.1, "fade", 0.4))
        fw, fh = self.spr.w + self.px(p["frame_pad"]) * 2, self.spr.h + self.px(p["frame_pad"]) * 1.2
        G.over(img, SH.rect([0, 0, fw, fh], (0, 0, 0, 0), self.px(p["frame_r"]), self.pal("frame") + (int(220 * flick),), max(3, int(self.px(0.004))), ss=2), (int(cx - fw / 2), int(cy - fh / 2)))
        self.put(img, self.glow, cx, cy, blur=p["glow"], alpha=0.9 * flick)
        self.put(img, self.spr, cx, cy, alpha=flick)


@register("ex02_blob_title")
class BlobTitle(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.lines = [str(l) for l in c.content.get("lines", ["Big ideas", "Take shape"])]
        fnt, self.size = self.fit_font(max(self.lines, key=len), p["font_start"], 0.8 * self.w, 0.03, "Inter", "bold")
        self.spr = [self.sprite(l, fnt, self.pal("text")) for l in self.lines]
        self.blobs = [(self.pal("blob_a"), 0.3, 0.4, 0.5, 0.4), (self.pal("blob_b"), 0.7, 0.6, 0.55, 0.5), (self.pal("blob_c"), 0.6, 0.3, 0.35, 0.3)]

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        layer = G.canvas(self.w, self.h)
        for i, (col, x, y, s, sp) in enumerate(self.blobs):
            cx = self.w * (x + 0.12 * math.sin(t * 1.1 * sp * 3 + i))
            cy = self.h * (y + 0.1 * math.cos(t * 0.9 * sp * 3 + i * 2))
            r = self.w * p["blob_scale"] * s * (1 + 0.08 * math.sin(t * 2 + i))
            G.over(layer, SH.blob(int(r * 2), int(r * 1.6), col, 0.95, seed=i, wobble=0.3), (int(cx - r), int(cy - r * 0.8)))
        G.over(img, layer.filter(ImageFilter.GaussianBlur(self.w * p["blur"] / 1000)))
        idx = 1 if t >= p["swap_at"] else 0
        if idx < len(self.spr):
            t0 = 0.0 if idx == 0 else p["swap_at"]
            self.put(img, self.spr[idx], self.w / 2, self.h / 2, **S.anim(t, t0, "blur", 0.6, blur=12))


@register("ex03_text_cylinder")
class TextCylinder(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.text, self.sub = str(c.content.get("text", "MAKE IT MOVE")).upper(), str(c.content.get("subtitle", ""))
        fnt, self.size = self.fit_font(self.text, p["font_start"], 0.8 * self.w, 0.03, "Inter", "bold")
        self.fnt = fnt
        self.unit_w = T.width(fnt, self.text + " · ")
        self.seg = self.sprite(self.text + " · ", fnt, self.pal("text"))
        self.flat = self.sprite(self.text, fnt, self.pal("text"))
        self.sub_s = self.sprite(self.sub, self.font(self.px(p["sub_size"]), "Inter", "medium"), self.pal("sub")) if self.sub else None

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        k = E.in_out_cubic(E.progress(t, 0.2, 0.2 + p["spin_dur"]))
        cy = self.h * 0.5
        R = self.w * p["radius"]
        if k < 1:
            ang0 = (1 - k) * 6.0 + t * 0.0
            n = 7
            for i in range(n):
                a = ang0 + i / n * 2 * math.pi
                sx = math.sin(a)
                depth = math.cos(a)
                if depth <= 0.05:
                    continue
                x = self.w / 2 + sx * R
                sc = 0.55 + 0.45 * depth
                self.put(img, self.seg, x, cy, scale=sc, sy=sc * (0.6 + 0.4 * depth), alpha=0.35 + 0.65 * depth, blur=(1 - depth) * 6)
        else:
            self.put(img, self.flat, self.w / 2, cy, **S.anim(t, 0.2 + p["spin_dur"], "fade", 0.3))
        if self.sub_s:
            self.put(img, self.sub_s, self.w / 2, cy + self.size * 1.1, **S.anim(t, 0.4 + p["spin_dur"], "fade", 0.4))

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
    """Small serif name centred in the lower third, thin rule, tiny letter-spaced role (reference: Simple
    Centered Lower Thirds)."""

    def setup(self):
        c, p = self.c, self.p
        self.name, self.role = str(c.content.get("name", "")), str(c.content.get("role", "")).upper()
        fnt, self.size = self.fit_width(self.name, "Source Serif 4", "semibold", min(self.w * p["name_w"], self.ref_w(0.8) * 0.7), 0.02)
        self.ns = self.sprite(self.name, fnt, self.pal("text"))
        self.rs = self.sprite(self.role, self.font(self.h * p["sub_size"], "Inter", "medium"), self.pal("sub"), tracking=p["tracking"]) if self.role else None

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        cy = self.h * p.get("y", 0.78)
        self.put(img, self.ns, self.w / 2, cy, **S.anim(t, 0.2, "fade", 1.0))
        k = E.out_cubic(E.progress(t, 0.8, 0.8 + p["line_dur"]))
        if k > 0:
            lw = self.w * p["line_w"] * k
            SH.line_at(img, [(self.w / 2 - lw / 2, cy + self.size * 0.6), (self.w / 2 + lw / 2, cy + self.size * 0.6)], self.pal("line") + (255,), max(1, int(self.px(0.0012))))
        if self.rs:
            self.put(img, self.rs, self.w / 2, cy + self.size * 1.35, **S.anim(t, 1.1, "fade", 0.8))

@register("mi02_line_lower_third")
class LineLowerThird(Gfx):
    """Plain name + role in the bottom-left corner, no rule (reference: Simple Line Lower Thirds)."""

    def setup(self):
        c, p = self.c, self.p
        self.name, self.role = str(c.content.get("name", "")), str(c.content.get("role", ""))
        fnt, self.size = self.fit_width(self.name, "Inter", "semibold", min(self.w * 0.42, self.ref_w(0.6)), 0.02)
        self.ns = self.sprite(self.name, fnt, self.pal("text"))
        self.rs = self.sprite(self.role, self.font(self.size * 0.55, "Inter", "regular"), self.pal("sub"))

    def draw(self, t, img):
        p = self.p
        a = S.anim(t, 0.2, "slide_r", p["slide"], dist=self.w * 0.06)
        if a.get("alpha", 1) <= 0:
            return
        x, y = self.w * p["x"], self.h * p["y"]
        S.place(img, _left(self.ns), x + a.get("dx", 0), y, alpha=a.get("alpha", 1))
        S.place(img, _left(self.rs), x + a.get("dx", 0), y + self.size * 0.78, alpha=a.get("alpha", 1))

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
    """Neon sign on a dark brick wall: script kicker, a glowing cyan tube frame with rounded corners, pink
    neon letters that flicker on (reference: Neon Sign)."""

    def setup(self):
        c, p = self.c, self.p
        self.text, self.sub = str(c.content.get("text", "LATE SHOW")).upper(), str(c.content.get("subtitle", ""))
        fnt, self.size = self.fit_font(self.text, p["font_start"], 0.66 * self.w, 0.03, "Inter", "bold")
        self.spr = self.sprite(self.text, fnt, self.pal("text"))
        self.glow = self.sprite(self.text, fnt, self.pal("glow"))
        self.sub_s = self.sprite(self.sub, self.font(self.px(p["script_size"]) * 1.3, "Caveat", "bold"), self.pal("cyan")) if self.sub else None
        self.rnd = random.Random(2)

    def _frame(self, p, fw, fh, alpha):
        layer = G.canvas(int(fw + self.px(0.08)), int(fh + self.px(0.08)))
        pad = self.px(0.04)
        SH_ = SH.rect([pad, pad, pad + fw, pad + fh], (0, 0, 0, 0), self.px(p["frame_r"]), self.pal("cyan") + (int(255 * alpha),), max(4, int(self.px(0.006))), ss=2)
        G.over(layer, SH_)
        glow = layer.filter(ImageFilter.GaussianBlur(self.px(0.014)))
        out = G.canvas(layer.width, layer.height)
        G.over(out, glow); G.over(out, glow); G.over(out, layer)
        return out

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
        cx, cy = self.w / 2, self.h * 0.54
        if self.sub_s:
            self.put(img, self.sub_s, cx, cy - self.size * 1.45, **S.anim(t, 0.1, "fade", 0.4))
        fw, fh = self.spr.w + self.px(p["frame_pad"]) * 1.6, self.spr.h + self.px(p["frame_pad"]) * 1.2
        frame = self._frame(p, fw, fh, flick)
        G.over(img, frame, (int(cx - frame.width / 2), int(cy - frame.height / 2)))
        self.put(img, self.glow, cx, cy, blur=p["glow"], alpha=0.9 * flick)
        self.put(img, self.glow, cx, cy, blur=p["glow"] * 0.4, alpha=0.8 * flick)
        self.put(img, self.spr, cx, cy, alpha=flick)

@register("ex02_blob_title")
class BlobTitle(Gfx):
    """Crisp purple, coral and pink ellipses drifting over a dark card, slowly morphing; a bold white line
    swaps halfway (reference: Morphing Blob Title)."""

    def setup(self):
        c, p = self.c, self.p
        self.lines = [str(l) for l in c.content.get("lines", ["Big ideas", "Take shape"])]
        fnt, self.size = self.fit_font(max(self.lines, key=len), p["font_start"], 0.8 * self.w, 0.03, "Inter", "bold")
        self.spr = [self.sprite(l, fnt, self.pal("text")) for l in self.lines]
        self.blobs = [(self.pal("blob_a"), 0.22, 0.3, 0.26, 0.7), (self.pal("blob_b"), 0.62, 0.22, 0.3, 0.5), (self.pal("blob_c"), 0.4, 0.62, 0.24, 0.9),
                      (self.pal("blob_b"), 0.82, 0.72, 0.2, 0.6), (self.pal("blob_c"), 0.12, 0.78, 0.16, 0.8), (self.pal("blob_a"), 0.9, 0.3, 0.14, 1.1)]

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        for i, (col, x, y, s, sp) in enumerate(self.blobs):
            cx = self.w * (x + 0.05 * math.sin(t * 1.1 * sp + i))
            cy = self.h * (y + 0.06 * math.cos(t * 0.9 * sp + i * 2))
            rx = self.w * p["blob_scale"] * s * (1 + 0.12 * math.sin(t * 1.3 * sp + i))
            ry = self.w * p["blob_scale"] * s * (1 + 0.12 * math.cos(t * 1.1 * sp + i)) * 0.85
            layer = G.canvas(self.w, self.h)
            ImageDraw.Draw(layer).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col + (255,))
            G.over(img, layer)
        idx = 1 if t >= p["swap_at"] else 0
        if idx < len(self.spr):
            t0 = 0.0 if idx == 0 else p["swap_at"]
            self.put(img, self.spr[idx], self.w / 2, self.h / 2, **S.anim(t, t0, "blur", 0.6, blur=12))

@register("ex03_text_cylinder")
class TextCylinder(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.text, self.sub = str(c.content.get("text", "MAKE IT MOVE")).upper(), str(c.content.get("subtitle", ""))
        fnt, self.size = self.fit_width(self.text, "Inter", "bold", self.ref_w(0.8), 0.03)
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

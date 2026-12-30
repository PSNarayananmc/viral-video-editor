"""Cinematic: ci-01, ci-03 … ci-08 (ci-02 is ci02_chapter_card.py)."""
from __future__ import annotations

import math
import random

from PIL import ImageDraw

from .. import easing as E, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from .dc_group import _left


def noise_vignette(w, h, seed=1, amount=14, vig=0.55):
    layer = G.canvas(w, h)
    G.over(layer, SH.noise(w, h, amount, seed))
    d = G.canvas(w, h); dr = ImageDraw.Draw(d)
    dr.rectangle([0, 0, w, h], fill=(0, 0, 0, int(255 * vig)))
    dr.ellipse([-w * 0.3, -h * 0.25, w * 1.3, h * 1.25], fill=(0, 0, 0, 0))
    import PIL.ImageFilter as IF
    G.over(layer, d.filter(IF.GaussianBlur(w * 0.08)))
    return layer


@register("ci01_cinematic_intro")
class CinematicIntro(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.name = str(c.content.get("name", "")).upper()
        self.role = str(c.content.get("role", ""))
        fnt = self.font(self.px(p["font_start"]), "Source Serif 4", "regular")
        self.fnt = fnt
        self.track = p["tracking"] * fnt.size
        self.letters = []
        x = 0.0
        for ch in self.name:
            sp = self.sprite(ch, fnt, self.pal("text"))
            self.letters.append((sp, x))
            x += fnt.getlength(ch) + self.track
        self.width = x - self.track
        self.tag = self.sprite(self.role, self.font(self.px(p["font_start"] * 0.75), "Source Serif 4", "regular"), (255, 255, 255), tracking=0.25) if self.role else None

    def draw(self, t, img):
        p = self.p
        tint = G.canvas(self.w, self.h)
        G.over(tint, SH.gradient(self.w, self.h, tuple(int(v * 0.8) for v in self.pal("background")), self.pal("background")))
        tint.putalpha(tint.getchannel("A").point(lambda v: int(v * 0.62)))
        G.over(img, tint)
        G.over(img, noise_vignette(self.w, self.h, 3, 10, 0.6))
        cx, cy = self.w / 2, self.h * 0.46
        for i, (sp, x) in enumerate(self.letters):
            self.put(img, sp, cx - self.width / 2 + x, cy, **S.anim(t, 0.2 + i * p["letter_stagger"], "fade", 0.5))
        k = E.out_cubic(E.progress(t, 0.2 + len(self.letters) * p["letter_stagger"] + 0.2, 0.2 + len(self.letters) * p["letter_stagger"] + 0.2 + p["line_dur"]))
        if k > 0:
            lw = self.px(p["line_w"]) * k
            SH.line_at(img, [(cx - lw / 2, cy + self.px(p["font_start"]) * 0.55), (cx + lw / 2, cy + self.px(p["font_start"]) * 0.55)], self.pal("text") + (200,), max(1, int(self.px(0.002))))
        if self.tag:
            a = S.anim(t, p["lower_start"], "slide_r", 0.5, dist=self.w * 0.3)
            bw = self.tag.w + self.px(0.12)
            if a.get("alpha", 1) > 0:
                G.over(img, SH.rect([0, 0, bw, self.tag.h + self.px(0.04)], self.pal("accent") + (int(235 * a.get("alpha", 1)),), self.px(0.004)), (int(self.w * 0.06 + a.get("dx", 0)), int(self.h * 0.56)))
            S.place(img, _left(self.tag), self.w * 0.06 + self.px(0.06) + a.get("dx", 0), self.h * 0.56 + (self.tag.h + self.px(0.04)) / 2 + self.tag.h * 0.02, alpha=a.get("alpha", 1))


@register("ci03_lower_third")
class LowerThird(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.name = str(c.content.get("name", ""))
        self.role = str(c.content.get("role", "")).upper()
        fnt, self.size = self.fit_font(self.name, p["font_start"], 0.6 * self.w, 0.03, "Source Serif 4", "semibold")
        self.name_s = self.sprite(self.name, fnt, self.pal("text"))
        self.role_s = self.sprite(self.role, self.font(self.px(p["sub_size"]), "Source Serif 4", "regular"), self.pal("sub"), tracking=0.2) if self.role else None
        self.pad = self.px(p["card_pad"])

    def draw(self, t, img):
        p = self.p
        a = S.anim(t, 0.2, "slide_r", p["slide"], dist=self.w * 0.4)
        if a.get("alpha", 1) <= 0:
            return
        w = max(self.name_s.w, self.role_s.w if self.role_s else 0) + self.pad * 2
        h = self.name_s.h + (self.role_s.h if self.role_s else 0) + self.pad * 1.4
        x0, y0 = self.w * 0.05, self.h * p["y"] - h / 2
        G.over(img, SH.rect([0, 0, w, h], self.pal("card") + (235,), 2, self.pal("gold") + (255,), 2, ss=2), (int(x0 + a.get("dx", 0)), int(y0)))
        S.place(img, _left(self.name_s), x0 + self.pad + a.get("dx", 0), y0 + self.pad * 0.7 + self.name_s.h * self.name_s.ay, alpha=a.get("alpha", 1))
        if self.role_s:
            S.place(img, _left(self.role_s), x0 + self.pad + a.get("dx", 0), y0 + self.pad * 0.7 + self.name_s.h + self.role_s.h * self.role_s.ay + self.pad * 0.2, alpha=a.get("alpha", 1))


@register("ci04_documentary_quote")
class DocumentaryQuote(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.quote = str(c.content.get("quote", ""))
        self.author = str(c.content.get("author", ""))
        self.cw = p["card_w"] * self.w
        fnt, self.size = self.fit_font(self.quote[:24], p["font_start"], self.cw * 0.82, 0.02, "Courier Prime", "regular")
        self.fnt = fnt
        self.lines = self.wrapped(self.quote, fnt, self.cw * 0.82)
        self.lh = self.size * p["line_gap"]
        self.ch_ = p["card_h"] if "card_h" in p else 0
        self.mark = self.sprite("“", self.font(self.size * 2.4, "Source Serif 4", "bold"), self.pal("mark"))
        self.auth = self.sprite("— " + self.author, self.font(self.size * 0.8, "Courier Prime", "regular"), self.pal("mark")) if self.author else None

    def draw(self, t, img):
        p = self.p
        cw = self.cw
        n = len(self.lines)
        chh = n * self.lh + self.size * 3.2
        card = G.canvas(int(cw), int(chh))
        G.over(card, SH.shadowed_box([30, 30, cw - 30, chh - 30], self.pal("paper") + (255,), 4, (0, 0, 0, 120), (0, 14), ss=1), (0, 0))
        # typed text
        shown = self.quote[: int(min(len(self.quote), max(0, t - 0.3) * p["cps"]))]
        rem = shown
        for li, line in enumerate(self.lines):
            part = rem[:len(line)]; rem = rem[len(line):]
            if part:
                S.place(card, _left(self.sprite(part, self.fnt, self.pal("text"))), cw * 0.1, self.size * 1.9 + li * self.lh)
        S.place(card, self.mark, cw * 0.1, self.size * 1.25, alpha=0.9)
        if self.auth and len(shown) >= len(self.quote):
            S.place(card, _left(self.auth), cw * 0.1, self.size * 1.9 + n * self.lh + self.size * 0.3, **S.anim(t, 0.3 + len(self.quote) / p["cps"], "fade", 0.5))
        a = S.anim(t, 0.0, "rise", 0.6, dist=40)
        card = card.rotate(-2.0, resample=2, expand=True)
        S.place(img, S.Sprite(card, (0.5, 0.5)), self.w / 2, self.h * 0.52, alpha=a.get("alpha", 1), dy=a.get("dy", 0))


@register("ci05_headline_reveal")
class HeadlineReveal(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.lines = [str(l) for l in c.content.get("lines", ["Your Text Here"])]
        fnt, self.size = self.fit_font(self.lines[0], p["font_start"], 0.7 * self.w, 0.03, "Source Serif 4", "bold")
        self.fnt = fnt
        f2, self.size2 = self.fit_font(self.lines[-1], p["line2_size"], 0.7 * self.w, 0.02, "Source Serif 4", "semibold") if len(self.lines) > 1 else (None, 0)
        self.f2 = f2
        rnd = random.Random(4)
        self.cols = [(rnd.uniform(0.05, 0.95), rnd.uniform(0.05, 0.95)) for _ in range(0)]
        self.paper = self._paper()

    def _paper(self):
        w, h = int(self.w * 1.12), int(self.h * 1.12)
        im = SH.gradient(w, h, self.pal("background"), tuple(min(255, v + 18) for v in self.pal("background"))).convert("RGB")
        d = ImageDraw.Draw(im)
        rnd = random.Random(8)
        colw = w // 4
        for col in range(4):
            y = int(h * 0.12)
            while y < h * 0.95:
                if rnd.random() < 0.12:
                    y += int(h * 0.04); continue
                x0 = int(w * 0.04 + col * colw * 0.95)
                d.rectangle([x0, y, x0 + int(colw * 0.85 * rnd.uniform(0.5, 1.0)), y + max(2, int(h * 0.004))], fill=(70, 55, 35))
                y += int(h * 0.012)
        d.rectangle([w * 0.08, h * 0.06, w * 0.46, h * 0.22], fill=(60, 45, 30))
        return im

    def draw(self, t, img):
        p = self.p
        z = 1.0 + p["zoom"] * t / max(0.1, self.dur)
        bg = self.paper.resize((int(self.paper.width / z), int(self.paper.height / z)), 1)
        G.over(img, bg.convert("RGBA"), (int((self.w - bg.width) / 2), int((self.h - bg.height) / 2)))
        y = self.h * 0.52
        for i, line in enumerate(self.lines):
            fnt, size = (self.fnt, self.size) if i == 0 else (self.f2, self.size2)
            sp = self.sprite(line, fnt, self.pal("text"))
            k = E.out_cubic(E.progress(t, 0.3 + i * 0.5, 0.3 + i * 0.5 + p["wipe_dur"]))
            if k <= 0:
                continue
            bw = (sp.w + self.px(0.05)) * k
            sh = self.px(p["strip_h"] / 1.75) * 1.0
            x0 = self.w / 2 - (sp.w + self.px(0.05)) / 2
            G.over(img, SH.rect([0, 0, bw, sp.h + self.px(0.04)], self.pal("highlight") + (255,), 2), (int(x0), int(y - sp.h * sp.ay - self.px(0.02))))
            if k >= 1:
                S.place(img, sp, self.w / 2, y, **S.anim(t, 0.3 + i * 0.5 + p["wipe_dur"] * 0.8, "fade", 0.25))
            y += sp.h + self.px(0.03)


@register("ci06_paper_strip_title")
class PaperStripTitle(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.lines = [str(l) for l in c.content.get("lines", ["The founder behind Northwind", "The full story"])]
        fam, wt = self.typo["family"], self.typo["weight"]
        fnt, self.size = self.fit_width(max(self.lines, key=len), fam, wt, p.get("strip_w", 0.6) * self.w, 0.03)
        self.fnt = fnt
        self.spr = [self.sprite(l, fnt, self.pal("text")) for l in self.lines]
        self.pad = self.size * p["strip_pad"]
        self.pin = self.px(0.006)
        self.rnd = random.Random(2)

    def _strip(self, w, h, fill):
        im = G.canvas(int(w), int(h)); d = ImageDraw.Draw(im)
        jag = max(3, int(h * 0.04))
        pts = [(jag, 0), (w - jag, 0)] + [(w - (jag if i % 2 else 0), i * h / 6) for i in range(1, 6)] + [(w - jag, h), (jag, h)] + [(jag if i % 2 else 0, h - i * h / 6) for i in range(1, 6)]
        d.polygon(pts, fill=fill)
        return im

    def draw(self, t, img):
        p = self.p
        y = self.h * 0.5 - (len(self.spr) - 1) * self.size * 1.1 / 2
        for i, sp in enumerate(self.spr):
            k = E.out_cubic(E.progress(t, 0.25 + i * 0.55, 0.25 + i * 0.55 + p["wipe_dur"]))
            if k <= 0:
                y += self.size * p["line_gap"] * 1.25
                continue
            w = sp.w + self.pad * 2
            h = sp.h + self.pad * 0.6
            strip = self._strip(w, h, self.pal("highlight" if i else "strip") + (255,))
            x0 = self.w * p["x"]
            layer = G.canvas(int(w), int(h))
            G.over(layer, strip)
            S.place(layer, _left(sp), self.pad, h / 2 + sp.h * (0.5 - sp.ay))
            G.over(img, layer.crop((0, 0, int(w * k), int(h))), (int(x0), int(y - h / 2)))
            if k >= 1:
                for px_, py_ in ((x0 + self.pad * 0.4, y - h / 2 + self.pad * 0.3), (x0 + w - self.pad * 0.4, y + h / 2 - self.pad * 0.3)):
                    G.over(img, SH.circle(int(self.pin * 2), self.pal("pin") + (255,)), (int(px_ - self.pin), int(py_ - self.pin)))
            y += self.size * p["line_gap"] * 1.25


@register("ci07_glitch_card")
class GlitchCard(Gfx):
    def setup(self):
        c, p = self.c, self.p
        lines = [str(l).upper() for l in c.content.get("lines", ["SIGNAL LOST", "BACK ONLINE"])]
        self.lines = lines
        fnt, self.size = self.fit_width(max(lines, key=len), "Anton", "regular", self.ref_w(0.86), 0.05)
        self.fnt = fnt
        self.spr = [self.sprite(l, fnt, self.pal("text")) for l in lines]
        self.red = [self.sprite(l, fnt, self.pal("red")) for l in lines]
        self.cyan = [self.sprite(l, fnt, self.pal("cyan")) for l in lines]
        subs = str(c.content.get("subtitle", "")).split("|")
        self.subs = [self.sprite("● " + s.strip(), self.font(self.px(p["sub_size"]), "JetBrains Mono", "medium"), self.pal("sub")) for s in subs]
        self.rnd = random.Random(12)

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        idx = 1 if t >= p["swap_at"] else 0
        t0 = 0.0 if idx == 0 else p["swap_at"]
        g = E.progress(t, t0, t0 + p["glitch_dur"])
        a = S.anim(t, t0, "fade", 0.15)
        dx = self.rnd.uniform(-1, 1) * self.size * 0.12 if g < 1 else 0
        if g < 1:
            self.put(img, self.red[idx], self.w / 2 + dx, self.h / 2, alpha=0.8)
            self.put(img, self.cyan[idx], self.w / 2 - dx, self.h / 2, alpha=0.8)
        self.put(img, self.spr[idx], self.w / 2, self.h / 2, **a)
        if g < 1:
            d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
            for _ in range(6):
                y = self.h / 2 + self.rnd.uniform(-0.5, 0.5) * self.spr[idx].h
                dr.rectangle([self.w / 2 - self.spr[idx].w / 2 * self.rnd.uniform(0.3, 1.1), y, self.w / 2 + self.spr[idx].w / 2 * self.rnd.uniform(0.3, 1.1), y + self.rnd.uniform(3, 12)], fill=(10, 12, 16, 255))
            G.over(img, d)
        if self.subs[idx]:
            self.put(img, self.subs[idx], self.w / 2, self.h / 2 + self.spr[idx].h * 0.62, **S.anim(t, t0 + 0.3, "fade", 0.3))


@register("ci08_day_counter")
class DayCounter(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.day = int(c.content.get("day", 1))
        self.total = int(c.content.get("total", 30))
        self.label = str(c.content.get("label", ""))
        self.secs = float(c.content.get("seconds", self.dur))
        fnt, self.size = self.fit_font(f"DAY {self.day:02d}", p["font_start"], 0.86 * self.w, 0.06, "Anton", "regular")
        self.fnt = fnt
        self.spr = self.sprite(f"DAY {self.day:02d}", fnt, self.pal("text"))
        self.lab = self.sprite(self.label, self.font(self.px(p["script_size"]) * 1.3, "Caveat", "bold"), self.pal("script")) if self.label else None
        self.band = self.px(p["perforation"]) * 2.4
        self.perf = max(4, int(self.band * 0.3))

    def draw(self, t, img):
        p = self.p
        G.over(img, SH.gradient(self.w, self.h, self.pal("top"), self.pal("bottom")))
        if p.get("warm_glow", 0):
            G.over(img, SH.radial_glow(self.w, self.h, (self.w * 0.5, self.h * 1.05), self.w * 0.45, (120, 70, 25), 0.55 * p["warm_glow"]))
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        for y0 in ((0, self.band), (self.h - self.band, self.h)):
            dr.rectangle([0, y0[0], self.w, y0[1]], fill=(14, 12, 10, 255))
            for x in range(int(self.perf), self.w, self.perf * 3):
                dr.rounded_rectangle([x, y0[0] + self.band * 0.32, x + self.perf * 1.6, y0[0] + self.band * 0.68], radius=self.perf * 0.3, fill=(235, 230, 220, 255))
        G.over(img, d)
        prog = min(1.0, t / max(0.1, self.secs))
        elapsed = int(prog * self.secs)
        self.put(img, self.spr, self.w / 2, self.h * 0.46, **S.anim(t, 0.1, "zoom", 0.5, from_scale=1.4))
        if self.lab:
            self.put(img, self.lab, self.w / 2, self.h * 0.46 + self.size * 0.95, **S.anim(t, 0.5, "rise", 0.5))
            ku = E.out_cubic(E.progress(t, 1.1, 1.6))
            if ku > 0:
                SH.strikethrough(img, self.w / 2 - self.lab.w * 0.45 * ku, self.w / 2 + self.lab.w * 0.45 * ku, self.h * 0.46 + self.size * 1.3, self.pal("accent") + (255,), max(2, int(self.size * 0.03)), 1.0)
        tc = self.sprite(f"{elapsed:02d} / {int(self.secs):02d}", self.font(self.px(p["timecode_size"]), "JetBrains Mono", "medium"), self.pal("accent"))
        S.place(img, tc, self.w * 0.92 - tc.w / 2, self.h - self.band - self.px(0.03))
        SH.dashed_line(img, (self.w * 0.08, self.h - self.band - self.px(0.03)), (self.w * 0.8, self.h - self.band - self.px(0.03)), self.pal("accent") + (255,), max(2, int(self.px(0.004))), self.perf, self.perf)
        SH.line_at(img, [(self.w * 0.08, self.h - self.band - self.px(0.03)), (self.w * (0.08 + 0.72 * prog), self.h - self.band - self.px(0.03))], (255, 255, 255, 255), max(2, int(self.px(0.004))))

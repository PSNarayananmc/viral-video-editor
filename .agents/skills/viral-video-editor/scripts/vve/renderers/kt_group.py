"""Kinetic typography: kt-02 … kt-10 (kt-01 lives in kt01_word_impact.py)."""
from __future__ import annotations

import math
import random

from .. import easing as E, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from .dc_group import _left as _l


@register("kt02_blur_wheel")
class BlurWheel(Gfx):
    """Vertical word wheel: off-focus rows blurred and dim, active row sharp with an arrow."""

    def setup(self):
        p = self.p
        self.words = [str(w) for w in self.c.content.get("lines", ["Clarity", "Focus", "Design"])]
        fnt, self.size = self.fit_font(max(self.words, key=len), p["font_start"], 0.8 * self.w, 0.03)
        self.spr = [self.sprite(w, fnt, self.pal("text")) for w in self.words]
        self.arrow = self.sprite("→", self.font(self.size * 0.9, "Inter", "medium"), self.pal("text"))
        self.gap = self.size * p["row_gap"] * 1.25
        self.hold = p["hold"]

    def draw(self, t, frame):
        G.over(frame, self.bg_frame(self.pal("background")))
        n = len(self.words)
        idx = min(n - 1, int(t / self.hold))
        prog = E.out_expo(E.progress(t, idx * self.hold, idx * self.hold + self.p["enter"])) if idx > 0 else 0.0
        pos = idx + prog
        cy = self.h / 2
        for i in range(max(0, idx - 1), min(n, idx + 3)):
            off = i - pos
            if abs(off) > 1.6:
                continue
            sp = self.spr[i]
            blur = min(12.0, abs(off) * (self.p["blur_prev"] + self.p["blur_next"]) / 2 + (1 if off < 0 else 3))
            alpha = 1.0 - 0.38 * min(1.0, abs(off))
            self.put(frame, sp, self.w / 2, cy + off * self.gap, blur=blur, alpha=alpha)
            if abs(off) < 0.5:
                self.put(frame, self.arrow, self.w / 2 - sp.w / 2 - self.size * self.p["arrow_gap"], cy + off * self.gap + self.size * 0.02, blur=blur, alpha=alpha)


@register("kt03_marquee_rows")
class MarqueeRows(Gfx):
    """Rows of repeated words scroll in alternating directions, then condense into one giant word."""

    def setup(self):
        c, p = self.c, self.p
        text = str(c.content.get("text", "LAUNCH")).upper()
        vocab = list(dict.fromkeys([w.strip(".,!").upper() for w in (text + " " + str(c.content.get("topic", ""))).split() if w.strip(".,!")])) or [text]
        while len(vocab) < 4:
            vocab = vocab + vocab
        self.final = text
        self.rows = int(p["rows"])
        self.row_h = p["row_h"] * self.h
        self.small = self.font(self.row_h * 0.82, "Anton", "regular")
        self.acc, self.dim, self.white = self.pal("accent"), self.pal("dim"), self.pal("text")
        self.spr = {}
        self.final_fnt = self.fit_width(self.final, "Anton", "regular", self.ref_w(0.92), 0.05)[0] if self.ref() else self.fit_font(self.final, p["final_size"], 0.92 * self.w, 0.05)[0]
        self.final_spr = self.sprite(self.final, self.final_fnt, self.acc)
        self.rnd = random.Random(3)

    def _s(self, w, col):
        return self.spr.setdefault((w, col), self.sprite(w, self.small, col))

    def draw(self, t, frame):
        p = self.p
        G.over(frame, self.bg_frame(self.pal("background")))
        vocab = list(dict.fromkeys([w.strip(".,!").upper() for w in (self.final + " " + str(self.c.content.get("topic", ""))).split() if w.strip(".,")])) or [self.final]
        while len(vocab) < 4:
            vocab = vocab + vocab
        fin = E.progress(t, p["final_start"], p["final_start"] + 0.5)
        gap = self.row_h * p["word_gap"]
        for r in range(self.rows):
            y = self.h / 2 + (r - (self.rows - 1) / 2) * self.row_h * 1.05
            direction = 1 if r % 2 == 0 else -1
            speed = p["speed"] * self.w * (0.8 + 0.3 * ((r * 7) % 3) / 2)
            x = (direction * speed * t) % (self.w + gap * 3) - gap * 1.5
            x = x if direction > 0 else self.w - x
            k = r
            alpha = 1.0 - 0.6 * fin
            scale = 1.0 - 0.35 * fin
            while x < self.w + gap * 2 if direction > 0 else x > -gap * 2:
                w = vocab[k % len(vocab)]
                col = [self.white, self.dim, self.white, self.dim, self.acc][(k + r) % 5] if (k + r) % 7 else self.acc
                sp = self._s(w, col)
                self.put(frame, sp, x + sp.w / 2 * scale, y, alpha=alpha, scale=scale)
                x += (sp.w + gap) * (1 if direction > 0 else -1)
                k += 1
        self.put(frame, self.final_spr, self.w / 2, self.h / 2, scale=E.mix(0.4, 1.0, E.out_expo(fin)), alpha=fin)


@register("kt04_gradient_reveal")
class GradientReveal(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.text = str(c.content.get("text", ""))
        fnt, self.size, _lines = self.fit_block(self.text, "Inter", "medium", self.ref_w(p["max_width"]), 2, None, 0.02, 0.12)
        self.lines = _lines
        self.grey = [self.sprite(l, fnt, self.pal("text")) for l in self.lines]
        self.grad = [self._gradient_sprite(l, fnt) for l in self.lines]
        self.lh = self.size * 1.35

    def _gradient_sprite(self, line, fnt):
        base = self.sprite(line, fnt, (255, 255, 255))
        a, b = self.pal("gradient_a"), self.pal("gradient_b")
        grad = SH.gradient(base.w, base.h, a, b, horizontal=True)
        grad.putalpha(base.img.getchannel("A"))
        return S.Sprite(grad, base.ax, base.ay) if False else _spr(grad, (base.ax, base.ay))

    def draw(self, t, frame):
        p = self.p
        G.over(frame, self.bg_frame(self.pal("background")))
        prog = E.in_out_quad(E.progress(t, p["reveal_start"], p["reveal_end"]))
        edge = (prog * 1.2 - 0.1) * self.w
        for i, (g, gr) in enumerate(zip(self.grey, self.grad)):
            y = self.h / 2 + (i - (len(self.lines) - 1) / 2) * self.lh
            self.put(frame, g, self.w / 2, y, **S.anim(t, 0.0, "fade", 0.4))
            cut = int(max(0, min(gr.w, edge - (self.w / 2 - gr.w / 2))))
            if cut > 0:
                S.place(frame, _spr(gr.img.crop((0, 0, cut, gr.h)), (0, 0)), self.w / 2 - gr.w / 2, y - gr.h * gr.ay)


def _spr(img, anchor):
    s = S.Sprite(img, anchor)
    return s


@register("kt05_magnifier")
class Magnifier(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.text = str(c.content.get("text", "FOCUS")).upper()
        fnt, self.size = (self.fit_width(self.text, "Inter", "bold", self.ref_w(0.86) * 0.84, 0.04) if self.ref() else self.fit_font(self.text, p["font_start"], 0.86 * self.w, 0.04))
        self.sharp = self.sprite(self.text, fnt, self.pal("text"))
        self.soft = self.sprite(self.text, fnt, self.pal("dim"))
        self.sub = self.sprite(str(c.content.get("subtitle", "")), self.font(self.px(p["sub_size"]), "Inter", "medium"), self.pal("text")) if c.content.get("subtitle") else None
        self.r = self.px(p["lens_r"]) * 2.2

    def draw(self, t, frame):
        p = self.p
        G.over(frame, self.bg_frame(self.pal("background")))
        cx, cy = self.w / 2, self.h / 2 - self.size * 0.2
        prog = E.in_out_quad(E.progress(t, 0.3, 0.3 + p["travel"]))
        done = E.progress(t, 0.3 + p["travel"], 0.3 + p["travel"] + 0.3)
        self.put(frame, self.soft, cx, cy, blur=p["blur"] * (1 - done), alpha=1 - 0.6 * done)
        if prog > 0:
            lx = E.mix(cx - self.sharp.w / 2 - self.r, cx + self.sharp.w / 2 + self.r, prog)
            layer = G.canvas(self.w, self.h)
            S.place(layer, self.sharp, cx, cy, alpha=(done if prog >= 1 else 1.0))
            if done < 1 and prog < 1:
                mask = G.canvas(self.w, self.h).getchannel("A")
                from PIL import ImageDraw
                ImageDraw.Draw(mask).ellipse([lx - self.r, cy - self.r, lx + self.r, cy + self.r], fill=255)
                cur = layer.getchannel("A")
                from PIL import ImageChops
                layer.putalpha(ImageChops.multiply(cur, mask))
            G.over(frame, layer)
            if prog < 1:
                d = G.canvas(self.w, self.h)
                from PIL import ImageDraw
                dr = ImageDraw.Draw(d)
                dr.line([(lx + self.r * 0.7, cy + self.r * 0.7), (lx + self.r * 1.6, cy + self.r * 1.6)], fill=(30, 30, 35, 255), width=int(self.r * 0.22))
                dr.ellipse([lx - self.r, cy - self.r, lx + self.r, cy + self.r], outline=(30, 30, 35, 255), width=int(self.r * 0.14))
                G.over(frame, d)
        if self.sub:
            self.put(frame, self.sub, cx + self.sharp.w / 2 - self.sub.w / 2 + self.r * 0.4, cy + self.size * 0.75, **S.anim(t, 0.3 + p["travel"] + 0.2, "fade", 0.5))


@register("kt06_stretch_type")
class StretchType(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.lines = [str(l).upper() for l in c.content.get("lines", ["BEND", "THE", "RULES"])]
        widest = max(self.lines, key=len)
        fnt, self.size = (self.fit_width(widest, "Anton", "regular", self.ref_w(0.8), 0.06) if self.ref() else self.fit_font(widest, p["font_start"], 0.8 * self.w, 0.06))
        self.fnt = fnt
        self.letter_rows = []
        for i, line in enumerate(self.lines):
            col = self.pal("accent") if i == int(p["accent_index"]) else self.pal("text")
            self.letter_rows.append(self.letters(line, fnt, col))

    def letters(self, text, fnt, color):
        out, x = [], 0.0
        for ch in text:
            sp = self.sprite(ch, fnt, color)
            out.append((sp, x))
            x += fnt.getlength(ch)
        return out, x

    def draw(self, t, frame):
        p = self.p
        G.over(frame, self.bg_frame(self.pal("background")))
        lh = self.size * p["line_gap"]
        for i, (row, width) in enumerate(self.letter_rows):
            y = self.h / 2 + (i - (len(self.letter_rows) - 1) / 2) * lh + self.size * 0.25
            for j, (sp, x) in enumerate(row):
                t0 = 0.15 + (i * 3 + j) * p["stagger"]
                a = S.anim(t, t0, "stretch", p["stretch_dur"])
                if "sy" in a:
                    a["dy"] = -(a["sy"] - 1) * self.size * 0.35
                self.put(frame, sp, self.w / 2 - width / 2 + x, y, anchor_left=True, **a) if False else self.put(frame, _spr(sp.img, (0, 1)), self.w / 2 - width / 2 + x, y, **a)


@register("kt07_gravity_quote")
class GravityQuote(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.quote = str(c.content.get("quote", "")).strip()
        self.author = str(c.content.get("author", "")).strip()
        self.accents = {w.lower() for w in c.content.get("accent_words", [])}
        fnt, self.size, _lines = self.fit_block(self.quote, "Source Serif 4", "regular", self.ref_w(p["max_width"]), 3, None, 0.025, 0.14)
        self.fnt = fnt
        self.lines = _lines
        self.rows = []
        for l in self.lines:
            row, x = [], 0.0
            for w in l.split(" "):
                col = self.pal("accent") if w.strip(".,!?").lower() in self.accents else self.pal("text")
                sp = self.sprite(w, fnt, col)
                row.append((sp, x, sp.w))
                x += T.width(fnt, w) + fnt.getlength(" ")
            self.rows.append(row)
        self.row_w = [T.width(fnt, l) for l in self.lines]
        self.lh = self.size * p["line_gap"]
        self.mark = self.sprite("“", self.font(self.size * 1.6), self.pal("quote_mark"))
        self.attr = self.sprite("— " + self.author.upper(), self.font(self.px(p["attribution_size"]), "Inter", "medium"), self.pal("quote_mark"), tracking=0.18) if self.author else None

    def draw(self, t, frame):
        p = self.p
        G.over(frame, G.paper_texture(self.w, self.h, 11, self.pal("background"), tuple(min(255, v + 14) for v in self.pal("background")), 700).convert("RGBA"))
        n = len(self.rows)
        top = self.h / 2 - (n - 1) * self.lh / 2 - self.size * 0.2
        for i, (row, rw) in enumerate(zip(self.rows, self.row_w)):
            y = top + i * self.lh
            for j, (sp, x, _) in enumerate(row):
                is_acc = sp.img is not None and self.lines[i].split(" ")[j].strip(".,!?").lower() in self.accents
                a = S.anim(t, p["drop_start"], "bounce", 0.9, dist=self.h * 0.5) if is_acc else S.anim(t, 0.2 + (i * 3 + j) * 0.06, "fade", 0.5)
                S.place(frame, _l(sp), self.w / 2 - rw / 2 + x, y, **a)
        self.put(frame, self.mark, self.w / 2, top - self.size * 1.1, **S.anim(t, 0.1, "fade", 0.5))
        if self.attr:
            self.put(frame, self.attr, self.w / 2, top + n * self.lh + self.size * 0.3, **S.anim(t, 0.6, "fade", 0.6))


@register("kt08_scattered_letters")
class ScatteredLetters(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.text = str(c.content.get("text", ""))
        fnt, self.size, _lines = self.fit_block(self.text, "Inter", "bold", self.ref_w(p["max_width"]), 2, None, 0.03, 0.16)
        self.fnt = fnt
        self.lines = _lines
        self.rnd = random.Random(5)
        self.letters = []
        words = self.text.split(" ")
        self.accent = words[int(p["accent_index"])] if words else ""
        for li, line in enumerate(self.lines):
            x = 0.0
            for ch in line:
                in_acc = li == len(self.lines) - 1 and fnt.getlength(line[: line.rfind(self.accent)]) - 1 <= x < fnt.getlength(line[: line.rfind(self.accent) + len(self.accent)])
                sp = self.sprite(ch, fnt, self.pal("accent") if in_acc else self.pal("text"))
                self.letters.append([sp, li, x, self.rnd.uniform(-0.4, 0.4) * self.w, self.rnd.uniform(-0.5, 0.3) * self.h, self.rnd.uniform(-80, 80), self.rnd.uniform(0, 0.5), [self.pal("blue"), self.pal("red"), self.pal("accent")][self.rnd.randint(0, 2)]])
                x += fnt.getlength(ch)
        self.lh = self.size * 1.3

    def draw(self, t, frame):
        p = self.p
        G.over(frame, self.bg_frame(self.pal("background")))
        prog = E.progress(t, 0.2, 0.2 + p["scatter_dur"])
        for sp, li, x, dx, dy, rot, delay, col in self.letters:
            k = E.out_cubic(E.clamp01((prog - delay * 0.5) / 0.5))
            a = {"dx": dx * (1 - k), "dy": dy * (1 - k), "rot": rot * (1 - k), "alpha": max(k, 0.3 * (1 - k) + 0.3)}
            row_w = self.fnt.getlength(self.lines[li])
            S.place(frame, _l(sp), self.w / 2 - row_w / 2 + x, self.h / 2 - (len(self.lines) - 1) * self.lh / 2 + li * self.lh + self.size * 0.3, **a)
        if prog >= 1:
            u = E.progress(t, 0.2 + p["scatter_dur"] + 0.1, 0.2 + p["scatter_dur"] + 0.6)
            row_w = self.fnt.getlength(self.lines[-1])
            start = "".join(self.lines[:-1])
            idx = self.text.rfind(self.accent)
            x0 = self.w / 2 - row_w / 2 + self.fnt.getlength(self.lines[-1][: self.lines[-1].rfind(self.accent)])
            x1 = x0 + self.fnt.getlength(self.accent)
            y = self.h / 2 - (len(self.lines) - 1) * self.lh / 2 + (len(self.lines) - 1) * self.lh + self.size * 0.3
            SH.wavy_underline(frame, x0, x1, y + self.size * 0.12, self.pal("accent"), self.size * 0.03, self.size * 0.15, max(3, int(self.size * 0.04)), u)


@register("kt09_split_flap")
class SplitFlap(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", "DEPARTURES"))
        self.items = c.content.get("items", [])
        fnt, self.size = self.fit_font(max((i["label"] for i in self.items), key=len, default="09:40 TOKYO"), p["font_start"], 0.5 * self.w, 0.02)
        self.fnt = fnt
        self.status = {1: ("ok", "sub"), 2: ("warn", "sub"), 3: ("bad", "sub")}
        self.header = self.sprite(self.title, self.font(self.size * 0.6, "JetBrains Mono", "medium"), self.pal("header"), tracking=0.2)
        self.clock = self.sprite("10:12", self.font(self.size * 0.6, "JetBrains Mono", "medium"), self.pal("header"))

    def draw(self, t, frame):
        p = self.p
        G.over(frame, self.bg_frame(self.pal("background")))
        top = self.h / 2 - len(self.items) * self.px(p["row_h"]) / 2 - self.size * 1.2
        self.put(frame, self.header, self.w * 0.5 - self.px(2.2), top, **S.anim(t, 0.0, "fade", 0.4))
        self.put(frame, self.clock, self.w * 0.5 + self.px(2.2), top, **S.anim(t, 0.0, "fade", 0.4))
        rh = self.px(p["row_h"])
        for i, it in enumerate(self.items):
            t0 = 0.3 + i * p["stagger"]
            y = top + self.size * 1.4 + i * rh
            G.over(frame, SH.rect([self.w * 0.08, y - rh * 0.42, self.w * 0.92, y + rh * 0.42], self.pal("panel") + (255,), rh * 0.12), (int(self.w * 0.08), int(y - rh * 0.42)))
            a = S.anim(t, t0, "flip", p["flip_dur"])
            cw = self.fnt.getlength("0") + self.size * 0.08
            cx = self.w * 0.11
            for ch in it["label"]:
                G.over(frame, SH.rect([0, 0, cw, rh * 0.66], (30, 34, 40, 255), rh * 0.08), (int(cx), int(y - rh * 0.33)))
                S.place(frame, _l(self.sprite(ch, self.fnt, self.pal("text"))), cx + cw * 0.5 - self.fnt.getlength(ch) / 2, y, **a)
                cx += cw
            key = self.status[int(it.get("value", 1))][0]
            blk = self.sprite(str(it.get("sub", "")).upper(), self.font(self.size * 0.62, "JetBrains Mono", "bold"), (16, 17, 20))
            b = S.anim(t, t0 + 0.2, "flip", p["flip_dur"])
            box_w = blk.w + self.size * 0.8
            if b.get("alpha", 1) > 0:
                x1 = self.w * 0.92 - self.size * 0.3
                x0 = x1 - box_w
                strip = SH.rect([0, 0, box_w, rh * 0.66], self.pal(key) + (255,), rh * 0.1)
                if "sx" in b:
                    strip = strip.resize((max(1, int(strip.width * b["sx"])), strip.height))
                G.over(frame, strip, (int(x1 - strip.width), int(y - strip.height / 2)))
                gx, gy = x0 + self.size * 0.25, y - rh * 0.22
                cell = (rh * 0.44) / 4
                for r_ in range(4):
                    for c_ in range(8):
                        on = ((r_ * 8 + c_) * 7 + i) % 3 != 0
                        col = self.pal(key) if on else tuple(int(v * 0.35) for v in self.pal(key))
                        G.over(frame, SH.rect([0, 0, cell * 0.8, cell * 0.8], col + (255,), 1), (int(gx + c_ * cell), int(gy + r_ * cell)))


@register("kt10_pixel_type")
class PixelType(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.lines = [str(l).upper() for l in c.content.get("lines", ["HELLO", "2026"])]
        fnt, self.size = self.fit_font(max(self.lines, key=len), p["font_start"], self.ref_w(0.86), 0.06, "VT323", "regular")
        self.fnt = fnt
        self.spr = [self.sprite(l, fnt, self.pal("text")) for l in self.lines]
        self.glow = [self.sprite(l, fnt, self.pal("glow")) for l in self.lines]
        self.sub = self.sprite(str(c.content.get("subtitle", "")), self.font(self.px(p["sub_size"]), "VT323"), self.pal("sub"), tracking=0.3) if c.content.get("subtitle") else None
        rnd = random.Random(9)
        self.stars = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0.4, 1.4), rnd.uniform(0, 6)) for _ in range(int(p["stars"]))]
        self.rnd = random.Random(21)

    def draw(self, t, frame):
        p = self.p
        G.over(frame, self.bg_frame(self.pal("background")))
        d = G.canvas(self.w, self.h)
        from PIL import ImageDraw
        dr = ImageDraw.Draw(d)
        for sx, sy, r, ph in self.stars:
            a = int(255 * (0.5 + 0.5 * math.sin(t * 3 + ph)))
            dr.ellipse([sx * self.w - r, sy * self.h - r, sx * self.w + r, sy * self.h + r], fill=(255, 240, 250, a))
        G.over(frame, d)
        lh = self.size * p["line_gap"]
        g = E.progress(t, 0.1, 0.1 + p["glitch_dur"])
        for i, (sp, gl) in enumerate(zip(self.spr, self.glow)):
            y = self.h / 2 + (i - (len(self.spr) - 1) / 2) * lh + self.size * 0.12
            a = S.anim(t, 0.1 + i * 0.25, "fade", 0.3)
            self.put(frame, gl, self.w / 2, y, blur=p["glow"] if "glow" in p else 16, alpha=0.8 * a.get("alpha", 1))
            dx = 0
            if g < 1 and self.rnd.random() < 0.5:
                dx = self.rnd.uniform(-1, 1) * self.size * 0.08
            self.put(frame, sp, self.w / 2 + dx, y, **a)
        if self.sub:
            self.put(frame, self.sub, self.w / 2, self.h / 2 + (len(self.spr) - 1) / 2 * lh + self.size * 0.75, **S.anim(t, 0.8, "fade", 0.4))


@register("kt11_backdrop_word")
class BackdropWord(Gfx):
    """A giant condensed word slams in and sits like a backdrop behind the speaker — placed AWAY
    from the face when the plan knows one (Edit Kit Real Estate: "giant word behind the agent",
    HOPE / SOLD / DONE). Dark ink by default, accent ink for dark footage."""

    def setup(self):
        c, p = self.c, self.p
        self.word = str(c.content.get("word", "SOLD")).upper()
        self.label = str(c.content.get("label", ""))[:26]
        self.col = self.pal("accent") if str(c.content.get("variant", "ink")).lower() == "accent" else self.pal("ink")
        fnt, self.size = self.fit_width(self.word, "Anton", "regular", p["word_w"] * self.w, 0.06)
        self.spr = self.sprite(self.word, fnt, self.col)
        self.lab = self.sprite(self.label, self.font(self.size * p["label_scale"], "JetBrains Mono", "medium"), self.pal("accent")) if self.label else None

    def draw(self, t, frame):
        p, c = self.p, self.c
        anchor = c.content.get("anchor_y")  # face centre from the plan -> word goes to the other end
        if anchor is None:
            y = self.h * p["y_default"]
        else:
            y = self.h * (p["y_low"] if float(anchor) < 0.5 else p["y_high"])
        k = E.out_cubic(E.progress(t, p["enter_delay"], p["enter_delay"] + p["enter"]))
        if k <= 0:
            return
        out = E.progress(t, self.dur - p["exit"], self.dur)
        a = min(1.0, k * 1.6) * (1 - E.in_quad(out))
        if a <= 0.01:
            return
        scale = E.mix(p["enter_scale"], 1.0, k) * E.mix(1.0, p["exit_scale"], E.in_quad(out))
        blur = p["blur_em"] * self.size * (1 - k) + p["blur_em"] * self.size * 0.7 * E.in_quad(out)
        self.put(frame, self.spr, self.w / 2, y, scale=scale, alpha=a * p["ink_alpha"], blur=blur)
        if self.lab is not None:
            lk = E.out_back(E.progress(t, p["enter_delay"] + p["label_gap"], p["enter_delay"] + p["label_gap"] + 0.35), 1.4)
            if lk > 0:
                pad = self.size * 0.16
                chip_w = self.lab.w + pad * 2
                y0 = y + self.spr.h * 0.62
                G.over(frame, G.rounded_box([self.w / 2 - chip_w / 2, y0, self.w / 2 + chip_w / 2, y0 + self.size * 0.42],
                                            self.size * 0.1, fill=self.pal("chip") + (int(255 * a),), ss=2), )
                self.put(frame, self.lab, self.w / 2, y0 + self.size * 0.21, alpha=a * min(1.0, lk * 2), scale=max(0.01, lk))

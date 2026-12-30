"""Podcast: pc-01 … pc-06. Social media: sm-01 … sm-06."""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw

from .. import easing as E, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from .dc_group import _left, chunks
from .gm_group import card


@register("pc01_speaker_pill")
class SpeakerPill(Gfx):
    """Centred speaker title: condensed uppercase name with a small letter-spaced role in the accent
    colour underneath (reference: Simple Profile Lower Thirds / Name Title)."""

    def setup(self):
        c, p = self.c, self.p
        self.name, self.role = str(c.content.get("name", "")), str(c.content.get("role", "")).upper()
        fnt, self.size = self.fit_width(self.name.upper(), "Anton", "regular", min(self.ref_w(0.5), self.w * 0.86), 0.03)
        self.ns = self.sprite(self.name.upper(), fnt, self.pal("text"))
        self.rs = self.sprite(self.role, self.font(self.size * p["sub_ratio"], "Poppins", "semibold"), self.pal("role"), tracking=0.22) if self.role else None

    def draw(self, t, img):
        p = self.p
        cy = self.h * p["y"]
        a = S.anim(t, 0.1, "blur", 0.6, blur=10)
        self.put(img, self.ns, self.w / 2, cy, **a)
        k = E.out_cubic(E.progress(t, 0.6, 0.6 + p["slide"]))
        if self.rs:
            self.put(img, self.rs, self.w / 2, cy + self.size * 0.75, alpha=k, dy=(1 - k) * self.size * 0.3)

@register("pc02_handle_pill")
class HandlePill(Gfx):
    def setup(self):
        c, p = self.c, self.p
        fnt, self.size = self.fit_font(str(c.content.get("name", "")) + "  " + str(c.content.get("handle", "")), p["font_start"], 0.5 * self.w, 0.02, "Inter", "semibold")
        self.name = self.sprite(str(c.content.get("name", "")), fnt, self.pal("text"))
        self.handle = self.sprite(str(c.content.get("handle", "")), self.font(self.size * 0.8, "Inter", "medium"), self.pal("text"))
        self.btn = self.sprite(str(c.content.get("button", "Follow")), self.font(self.size * 0.85, "Inter", "semibold"), self.pal("button_text"))
        self.ph = self.px(p["pill_h"]) * 1.4
        self.r = self.px(p["icon_r"]) * 1.4

    def draw(self, t, img):
        p = self.p
        k = E.out_expo(E.progress(t, 0.2, 0.2 + p["expand_dur"]))
        h = self.ph
        w_icon = h * 1.0
        w_full = w_icon + self.name.w + self.handle.w + self.btn.w + self.px(p["button_w"]) + self.size * 1.2
        w = E.mix(w_icon, w_full, k)
        x0, y0 = (self.w - w) / 2, self.h * 0.74
        G.over(img, SH.pill(int(w), int(h), self.pal("glass") + (int(255 * 0.22 * k + 60),), self.pal("glass") + (int(255 * 0.5),), 2), (int(x0), int(y0)))
        G.over(img, SH.circle(int(self.r * 2), self.pal("icon") + (255,)), (int(x0 + h / 2 - self.r), int(y0 + h / 2 - self.r)))
        d = G.canvas(int(h), int(h)); dr = ImageDraw.Draw(d)
        dr.rounded_rectangle([h * 0.38, h * 0.38, h * 0.62, h * 0.62], radius=int(h * 0.05), outline=(255, 255, 255, 255), width=max(2, int(h * 0.03)))
        G.over(img, d, (int(x0), int(y0)))
        if k > 0.3:
            al = (k - 0.3) / 0.7
            x = x0 + h + self.size * 0.3
            S.place(img, _left(self.name), x, y0 + h * 0.4, alpha=al)
            S.place(img, _left(self.handle), x, y0 + h * 0.72, alpha=al)
            bx = x0 + w_full - self.btn.w - self.px(p["button_w"]) * 0.6
            G.over(img, SH.pill(int(self.btn.w + self.px(0.04)), int(h * 0.6), self.pal("button") + (int(255 * al),)), (int(bx - self.px(0.02)), int(y0 + h * 0.2)))
            S.place(img, self.btn, bx + self.btn.w / 2, y0 + h * 0.5, alpha=al)


@register("pc03_audiogram")
class Audiogram(Gfx):
    """Podcast clip: a wide purple-to-pink waveform with a reflection, title bottom-left and a progress
    bar with timecodes (reference: Audio Visualizer)."""

    def setup(self):
        c, p = self.c, self.p
        self.title, self.sub = str(c.content.get("title", "")), str(c.content.get("subtitle", ""))
        self.total = float(c.content.get("total", self.dur))
        fnt, self.size = self.fit_font(self.title, p["font_start"], 0.8 * self.w, 0.02, "Inter", "bold")
        self.ts = self.sprite(self.title, fnt, self.pal("text"))
        self.ss = self.sprite(self.sub, self.font(self.px(p["sub_size"]), "Inter", "regular"), self.pal("sub")) if self.sub else None
        self.tf = self.font(self.px(p["time_size"]), "Inter", "medium")
        self.bars = int(p["bars"]) if self.h < self.w else int(p["bars"]) * 2 // 3
        self.span = (p.get("wave_w", 0.92) * self.w)
        self.bw = self.span / self.bars * 0.42
        self.rnd = random.Random(4)
        self.ph = [self.rnd.uniform(0, 6.283) for _ in range(self.bars)]

    def _wave(self, t):
        n = self.bars
        layer = G.canvas(self.w, self.h)
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        amp = self.h * self.p["amp"]
        gap = self.span / n
        x0 = (self.w - self.span) / 2
        cy = self.h * self.p.get("wave_y", 0.3)
        for i in range(n):
            env = math.sqrt(abs(math.sin(math.pi * i / (n - 1))))
            a = (0.3 + 0.7 * abs(math.sin(t * 5.5 + self.ph[i]) * math.sin(t * 2.1 + self.ph[i] * 0.5))) * env
            hgt = max(self.bw, amp * a)
            col = tuple(int(E.mix(self.pal("bar_a")[k], self.pal("bar_b")[k], i / (n - 1))) for k in range(3))
            x = x0 + i * gap
            dr.rounded_rectangle([x, cy - hgt, x + self.bw, cy + hgt], radius=self.bw / 2, fill=col + (255,))
        G.over(layer, d)
        return layer, cy

    def draw(self, t, img):
        p = self.p
        G.over(img, SH.gradient(self.w, self.h, self.pal("background"), (22, 18, 40)))
        wave, cy = self._wave(t)
        refl = wave.transpose(Image.FLIP_TOP_BOTTOM)
        ya = cy * 2 - self.h
        refl = refl.crop((0, 0, self.w, self.h)) if ya <= 0 else refl
        if ya > 0:
            refl = G.canvas(self.w, self.h); refl.paste(wave.crop((0, 0, self.w, self.h - ya)).transpose(Image.FLIP_TOP_BOTTOM), (0, ya))
        refl.putalpha(refl.getchannel("A").point(lambda v: int(v * 0.28)))
        G.over(img, refl)
        G.over(img, wave)
        tx, ty = self.w * 0.04, self.h * 0.78
        S.place(img, _left(self.ts), tx, ty, **S.anim(t, 0.0, "fade", 0.4))
        if self.ss:
            S.place(img, _left(self.ss), tx + self.px(0.002), ty + self.size * 0.95, **S.anim(t, 0.2, "fade", 0.4))
        y = self.h * 0.93
        x0, x1 = self.w * 0.04, self.w * 0.96
        prog = min(1.0, t / max(0.1, self.total))
        G.over(img, SH.rect([0, 0, x1 - x0, self.px(0.003)], self.pal("track") + (255,), 2), (int(x0), int(y)))
        G.over(img, SH.rect([0, 0, (x1 - x0) * prog, self.px(0.003)], (255, 255, 255, 255), 2), (int(x0), int(y)))
        G.over(img, SH.circle(int(self.px(0.012)), (255, 255, 255, 255)), (int(x0 + (x1 - x0) * prog - self.px(0.006)), int(y - self.px(0.003))))
        e = int(prog * self.total)
        S.place(img, _left(self.sprite(f"{e // 60}:{e % 60:02d}", self.tf, self.pal("sub"))), x0, y + self.px(0.024))
        tot = self.sprite(f"{int(self.total) // 60}:{int(self.total) % 60:02d}", self.tf, self.pal("sub"))
        S.place(img, tot, x1 - tot.w / 2, y + self.px(0.024))

@register("pc04_quote_card")
class QuoteCard(Gfx):
    """White testimonial card: indigo quote mark, typed quote in the upper part, avatar + name + role and
    five stars along the bottom (reference: Modern Quote Card)."""

    def setup(self):
        c, p = self.c, self.p
        self.q, self.author, self.role = str(c.content.get("quote", "")), str(c.content.get("author", "")), str(c.content.get("role", ""))
        self.cw, self.ch = p["card_w"] * self.w, self.h * p.get("card_h", 0.62)
        fnt, self.size, self.lines = self.fit_block(self.q, "Inter", "semibold", self.cw * 0.8, 3, target_h=self.ch * 0.42, start=p["font_start"])
        self.fnt = fnt
        self.flat = "".join(self.lines)
        r = self.ch * 0.045
        mk = G.canvas(int(r * 6), int(r * 4)); md = ImageDraw.Draw(mk)
        for k in range(2):
            cx = r * 1.2 + k * r * 2.6
            md.ellipse([cx - r, r * 1.6, cx + r, r * 3.6], fill=self.pal("mark") + (255,))
            md.polygon([(cx - r * 0.9, r * 2.1), (cx + r * 0.9, r * 2.1), (cx + r * 0.3, r * 0.1)], fill=self.pal("mark") + (255,))
        self.mark = S.Sprite(mk, (0.0, 0.0))
        self.au = self.sprite(self.author, self.font(self.ch * 0.055, "Inter", "semibold"), self.pal("text"))
        self.ro = self.sprite(self.role, self.font(self.ch * 0.04, "Inter", "regular"), self.pal("sub"))
        self.stars = self.sprite("★★★★★", self.font(self.ch * 0.055), self.pal("star"))

    def draw(self, t, img):
        p = self.p
        G.over(img, SH.gradient(self.w, self.h, self.pal("background"), self.pal("bg_b")))
        x0, y0 = (self.w - self.cw) / 2, (self.h - self.ch) / 2
        a = S.anim(t, 0.0, "rise", 0.5, dist=40)
        card(img, x0, y0 + a.get("dy", 0), self.cw, self.ch, self.pal("card"), self.px(0.03), a.get("alpha", 1))
        pad = self.cw * 0.09
        self.put(img, self.mark, x0 + pad, y0 + self.ch * 0.09, alpha=a.get("alpha", 1))
        n = int(min(len(self.flat), max(0, t - 0.4) * p["cps"]))
        shown = self.flat[:n]
        y = y0 + self.ch * 0.27
        for line in self.lines:
            part = shown[:len(line)]; shown = shown[len(line):]
            if part:
                S.place(img, _left(self.sprite(part, self.fnt, self.pal("text"))), x0 + pad, y, alpha=a.get("alpha", 1))
            y += self.size * 1.35
        if n >= len(self.flat):
            b = S.anim(t, 0.4 + len(self.flat) / p["cps"], "fade", 0.4)
            yy = y0 + self.ch * 0.84
            r = self.ch * 0.06
            G.over(img, SH.circle(int(r * 2), self.pal("avatar") + (int(255 * b.get("alpha", 1)),)), (int(x0 + pad), int(yy - r)))
            S.place(img, _left(self.au), x0 + pad + r * 2.4, yy - r * 0.35, alpha=b.get("alpha", 1))
            S.place(img, _left(self.ro), x0 + pad + r * 2.4, yy + r * 0.55, alpha=b.get("alpha", 1))
            S.place(img, self.stars, x0 + self.cw - pad - self.stars.w / 2, yy, alpha=b.get("alpha", 1))

@register("pc05_punch_in_caption")
class PunchInCaption(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.chunks = chunks(c.content["words"], int(c.content.get("max_per_chunk", 2)))
        fnt, self.size = self.fit_font(max((" ".join(w["text"] for w in ch) for ch in self.chunks), key=len), p["font_start"], p["max_width"] * self.w, 0.03, "Poppins", "bold")
        self.rows = [(ch[0]["start"], ch[-1]["end"], [self.sprite(w["text"], fnt, self.pal("accent") if w.get("emphasis") == "accent" else self.pal("text")) for w in ch], fnt.getlength(" ")) for ch in self.chunks]

    def draw(self, t, img):
        for i, (s, e, words, gap) in enumerate(self.rows):
            nxt = self.rows[i + 1][0] if i + 1 < len(self.rows) else e + 1
            a = S.merge(S.anim(t, s, "pop", self.p["pop_dur"]), S.exit_anim(t, min(e, nxt - 0.05), "zoom", 0.2, to_scale=1.3))
            width = sum(w.w for w in words) + gap * (len(words) - 1)
            x = self.w / 2 - width / 2
            for w in words:
                S.place(img, _left(w), x, self.h * 0.62, **a)
                x += w.w + gap


@register("pc06_progress_bar")
class ProgressBar(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.label = str(c.content.get("label", ""))
        self.prog = float(c.content.get("progress", 0))
        self.ls = self.sprite(self.label, self.font(self.px(p["label_size"]), "Inter", "medium"), self.pal("text")) if self.label else None
        self.bh = self.px(p["bar_h"])

    def draw(self, t, img):
        p = self.p
        k = E.out_cubic(E.progress(t, 0.1, 1.2))
        y = self.h * 0.94
        G.over(img, SH.rect([0, 0, self.w, self.bh], self.pal("track") + (255,), 0))
        G.over(img, SH.rect([0, 0, self.w * self.prog * k, self.bh], self.pal("bar") + (255,), 0))
        if self.ls:
            S.place(img, _left(self.ls), self.w * 0.04, y - self.bh * 4, **S.anim(t, 0.2, "fade", 0.4))


@register("sm01_hook_title")
class HookTitle(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.lines = [str(l) for l in c.content.get("lines", ["You're", "editing", "wrong."])]
        b = self.ref_box()
        if b and self.h > self.w:  # vertical reference (404x720): match its block
            fnt, self.size = self.fit_font(max(self.lines, key=len), 0.3, b[2] - b[0], 0.03, "Inter", "bold")
            self.lh = (b[3] - b[1]) / len(self.lines)
        else:
            fnt, self.size = self.fit_font(max(self.lines, key=len), p["font_start"], p["max_width"] * self.w, 0.03, "Inter", "bold")
            self.lh = self.size * p["line_gap"]
        self.spr = [self.sprite(l, fnt, self.pal("text")) for l in self.lines]
        self.block_top = (b[1] if b and self.h > self.w else None)

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        k = min(1.0, t / max(0.1, self.dur))
        y = self.h * p["bar_y"]
        G.over(img, SH.rect([self.w * 0.04, y, self.w * 0.96, y + self.px(p["bar_h"])], self.pal("track") + (255,), self.px(0.004)))
        x = self.w * (0.04 + 0.92 * k)
        G.over(img, SH.rect([self.w * 0.04, y, x, y + self.px(p["bar_h"])], self.pal("bar") + (255,), self.px(0.004)))
        G.over(img, SH.circle(int(self.px(0.014)), self.pal("knob") + (255,)), (int(x - self.px(0.007)), int(y + self.px(p["bar_h"]) / 2 - self.px(0.007))))
        top = (self.block_top if self.block_top is not None else self.h * 0.52 - (len(self.spr) - 1) * self.lh / 2) + self.lh * 0.6
        for i, sp in enumerate(self.spr):
            a = S.anim(t, 0.1 + i * 0.3, "rise", p["slide"], dist=self.size * 1.5)
            S.place(img, _left(sp), self.w * 0.06, top + i * self.lh, **a)


@register("sm02_subscribe_cta")
class SubscribeCta(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.txt = str(c.content.get("button", "Subscribe"))
        fnt, self.size = self.fit_font(self.txt, p["font_start"], 0.6 * self.w, 0.02, "Inter", "semibold")
        self.spr = self.sprite(self.txt, fnt, self.pal("pill_text"))
        self.spr_red = self.sprite(self.txt, fnt, (255, 255, 255))
        self.icon_w = self.size * 1.6  # room for the drawn like/bell icons
        self.sub = self.sprite(str(c.content.get("sub", "")), self.font(self.size * 0.7, "Inter", "semibold"), (255, 255, 255)) if c.content.get("sub") else None
        self.ph = self.px(p["pill_h"]) * 1.3
        self.pw = self.px(p["pill_w"]) * 1.3

    def draw(self, t, img):
        p = self.p
        y = self.h * p["y"]
        clicked = t >= p["click_at"]
        a = S.anim(t, 0.2, "pop", 0.4)
        w = self.pw
        G.over(img, SH.pill(int(w), int(self.ph), (self.pal("pill") if not clicked else self.pal("bar")) + (int(255 * a.get("alpha", 1)),)), (int(self.w / 2 - w / 2), int(y - self.ph / 2)))
        self.put(img, self.spr_red if clicked else self.spr, self.w / 2 + self.icon_w * 0.15, y, alpha=a.get("alpha", 1))
        ic = G.canvas(self.w, self.h); dr = ImageDraw.Draw(ic)
        col = (255, 255, 255, 255) if clicked else tuple(self.pal("pill_text")) + (255,)
        s_ = self.size * 0.55
        bx, by = self.w / 2 - self.spr.w / 2 - s_ * 0.9, y  # thumbs-up: rounded bar + raised thumb
        dr.rounded_rectangle([bx - s_ * 0.9, by - s_ * 0.1, bx - s_ * 0.1, by + s_ * 0.8], radius=int(s_ * 0.15), fill=col)
        dr.polygon([(bx - s_ * 0.1, by + s_ * 0.8), (bx + s_ * 0.9, by + s_ * 0.8), (bx + s_ * 1.0, by - s_ * 0.1), (bx + s_ * 0.4, by - s_ * 0.1), (bx + s_ * 0.5, by - s_ * 0.9), (bx + s_ * 0.1, by - s_ * 0.9)], fill=col)
        nx, ny = self.w / 2 + self.spr.w / 2 + s_ * 1.0, y  # bell: dome + clapper
        dr.pieslice([nx - s_ * 0.6, ny - s_ * 0.9, nx + s_ * 0.6, ny + s_ * 0.3], 180, 360, fill=col)
        dr.rectangle([nx - s_ * 0.6, ny - s_ * 0.3, nx + s_ * 0.6, ny + s_ * 0.3], fill=col)
        dr.rounded_rectangle([nx - s_ * 0.8, ny + s_ * 0.2, nx + s_ * 0.8, ny + s_ * 0.45], radius=int(s_ * 0.12), fill=col)
        dr.ellipse([nx - s_ * 0.2, ny + s_ * 0.5, nx + s_ * 0.2, ny + s_ * 0.9], fill=col)
        G.over(img, ic)
        k = E.out_expo(E.progress(t, 0.6, 1.1))
        if k > 0:
            bw = self.pw * 0.9 * k
            G.over(img, SH.rect([0, 0, bw, self.px(p["bar_h"])], self.pal("bar") + (255,), self.px(0.01)), (int(self.w / 2 - bw / 2), int(y + self.ph * 0.75)))
            if self.sub and k >= 1:
                self.put(img, self.sub, self.w / 2, y + self.ph * 0.75 + self.px(p["bar_h"]) / 2, alpha=min(1, t - 1.2))
        ck = E.out_cubic(E.progress(t, p["click_at"], p["click_at"] + 0.3))
        if 0 < ck < 1:
            G.over(img, SH.ring(int(self.ph * ck * 1.6), (255, 255, 255, int(255 * (1 - ck))), 4), (int(self.w / 2 + self.pw * 0.25 - self.ph * ck * 0.8), int(y - self.ph * ck * 0.8)))
        if 0.4 < t:
            cx = E.mix(self.w * 0.9, self.w * 0.75, E.out_cubic(E.progress(t, 0.4, 1.6)))
            d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
            dr.polygon([(cx, y + self.ph * 0.1), (cx + self.px(0.03), y + self.ph * 0.1 + self.px(0.045)), (cx + self.px(0.012), y + self.ph * 0.1 + self.px(0.05)), (cx + self.px(0.02), y + self.ph * 0.1 + self.px(0.075))], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
            G.over(img, d)


@register("sm03_comment_reply")
class CommentReply(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.c_text, self.user, self.reply = str(c.content.get("comment", "")), str(c.content.get("user", "")), str(c.content.get("reply", ""))
        self.likes = int(c.content.get("likes", 0))
        fnt, self.size = self.fit_font(self.c_text[:30], p["font_start"], p["bubble_w"] * self.w * 0.72, 0.02, "Inter", "semibold")
        self.bf = self.font(self.size, "Inter", "regular")
        self.words = self.c_text.split(" ")
        self.bold = {w for w in self.words if len(w) > 4}
        self.user_s = self.sprite(self.user, self.font(self.size * 0.75, "Inter", "medium"), self.pal("dim"))
        self.likes_s = self.sprite(f"♥ {self.likes:,}", self.font(self.size * 0.75, "Inter", "semibold"), self.pal("heart"))
        self.reply_s = self.sprite(self.reply, self.font(self.size * 0.8, "Inter", "semibold"), self.pal("reply")) if self.reply else None
        self.ar = self.px(p["avatar_r"]) * 1.5

    def draw(self, t, img):
        p = self.p
        bw = p["bubble_w"] * self.w
        x0 = self.w * 0.08
        y0 = self.h * 0.5
        a = S.anim(t, 0.2, "pop", 0.4)
        if a.get("alpha", 1) <= 0:
            return
        # wrap words
        rows, cur, cw = [], [], 0.0
        space = self.bf.getlength(" ")
        for w in self.words:
            ww = T.width(self.bf, w)
            if cur and cw + space + ww > bw * 0.82:
                rows.append(cur); cur, cw = [], 0.0
            cur.append(w); cw += ww + space
        rows.append(cur)
        bh = self.size * 1.4 * len(rows) + self.size * 1.6
        d = G.canvas(int(bw + self.size), int(bh + self.size))
        G.over(d, SH.shadowed_box([self.size * 0.5, self.size * 0.5, bw - self.size * 0.5, bh - self.size * 0.5], self.pal("bubble") + (255,), self.size * 0.3, ss=2), (0, 0))
        ImageDraw.Draw(d).polygon([(self.size * 0.5, bh * 0.6), (self.size * 0.5 - self.size * 0.4, bh * 0.6 + self.size * 0.5), (self.size * 0.5 + self.size * 0.4, bh * 0.6 + self.size * 0.05)], fill=self.pal("bubble") + (255,))
        G.over(img, d, (int(x0 + self.ar * 1.6), int(y0 - bh / 2)))
        S.place(img, _left(self.user_s), x0 + self.ar * 1.6 + self.size * 0.5, y0 - bh / 2 + self.size * 0.55, alpha=a.get("alpha", 1))
        S.place(img, self.likes_s, x0 + self.ar * 1.6 + bw - self.size * 0.6, y0 - bh / 2 + self.size * 0.55, alpha=a.get("alpha", 1))
        y = y0 - bh / 2 + self.size * 1.5
        for row in rows:
            x = x0 + self.ar * 1.6 + self.size * 0.5
            for w in row:
                sp = self.sprite(w, self.bf, self.pal("text"))
                S.place(img, _left(sp), x, y, alpha=a.get("alpha", 1))
                if w in self.bold:  # bold key words: heavy weight sprite over the regular one
                    S.place(img, _left(self.sprite(w, self.font(self.size, "Inter", "bold"), self.pal("text"))), x, y, alpha=a.get("alpha", 1))
                x += sp.w + space
            y += self.size * 1.4
        G.over(img, SH.circle(int(self.ar * 2), self.pal("avatar") + (int(255 * a.get("alpha", 1)),)), (int(x0), int(y0 - self.ar)))
        if self.reply_s:
            b = S.anim(t, p["reply_at"], "rise", 0.4, dist=20)
            S.place(img, _left(self.reply_s), x0 + self.ar * 2, y0 + bh / 2 + self.size * 0.8, **b)


@register("sm04_poll_sticker")
class PollSticker(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.q = str(c.content.get("question", ""))
        self.opts = [str(o) for o in c.content.get("options", [])]
        fnt, self.size = self.fit_font(self.q, p["font_start"], p["pill_w"] * self.w * 0.9, 0.02, "Inter", "semibold")
        self.qs = self.sprite(self.q, fnt, self.pal("text"))
        self.os_ = [self.sprite(o, self.font(self.size * 0.8, "Inter", "semibold"), self.pal("text")) for o in self.opts]
        self.ph = self.px(p["pill_h"]) * 1.3

    def draw(self, t, img):
        p = self.p
        w = max(self.qs.w + self.px(0.1), self.px(p["pill_w"]))
        y = self.h * p["y"]
        a = S.anim(t, 0.2, "pop", p["pop_dur"])
        G.over(img, SH.pill(int(w), int(self.ph), self.pal("pill") + (int(255 * a.get("alpha", 1)),)), (int(self.w / 2 - w / 2), int(y - self.ph / 2)))
        self.put(img, self.qs, self.w / 2, y, alpha=a.get("alpha", 1))
        for i, o in enumerate(self.os_):
            b = S.anim(t, 0.6 + i * 0.2, "pop", 0.35)
            ow = o.w + self.px(0.08)
            G.over(img, SH.pill(int(ow), int(self.ph * 0.7), self.pal("option") + (int(255 * b.get("alpha", 1)),)), (int(self.w / 2 - ow - self.px(0.01)), int(y + self.ph * 0.7 + i * self.ph * 0.8)))
            self.put(img, o, self.w / 2 - self.px(0.01) - ow / 2, y + self.ph * 0.7 + i * self.ph * 0.8 + self.ph * 0.35, alpha=b.get("alpha", 1))


@register("sm05_milestone_counter")
class MilestoneCounter(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.name, self.unit_s = str(c.content.get("name", "")), str(c.content.get("unit", ""))
        self.v, self.v0 = int(c.content.get("value", 0)), int(c.content.get("start_value", 0))
        fnt, self.size = self.fit_font(f"{self.v:,}", p["font_start"], p["card_w"] * self.w * 0.85, 0.03, "Inter", "bold")
        self.fnt = fnt
        self.ns = self.sprite(self.name, self.font(self.px(p["name_size"]), "Inter", "semibold"), self.pal("sub"))
        self.us = self.sprite(self.unit_s, self.font(self.px(p["name_size"]), "Inter", "medium"), self.pal("sub"))
        self.cw, self.ch = p["card_w"] * self.w, p["card_h"] * self.h * (0.75 if self.h > self.w else 1.0)

    def draw(self, t, img):
        p = self.p
        cx, cy = self.w / 2, self.h / 2
        G.over(img, SH.radial_glow(self.w, self.h, (cx, cy), self.w * 0.6, self.pal("glow"), 0.8))
        k = E.out_cubic(E.progress(t, 0.1, 0.7))
        v = int(E.mix(self.v0, self.v, E.out_cubic(E.progress(t, 0.3, 0.3 + p["count_dur"]))))
        layer = G.canvas(int(self.cw), int(self.ch))
        G.over(layer, SH.rect([0, 0, self.cw, self.ch], self.pal("card") + (245,), self.px(0.03), self.pal("glow") + (160,), 2, ss=2))
        S.place(layer, self.ns, self.cw / 2, self.ch * 0.22)
        col = self.pal("gold") if v >= self.v else self.pal("text")
        S.place(layer, self.sprite(f"{v:,}", self.fnt, col), self.cw / 2, self.ch * 0.55)
        S.place(layer, self.us, self.cw / 2, self.ch * 0.8)
        tilt = (1 - k) * p["tilt"]
        S.place(img, S.Sprite(layer.rotate(tilt, resample=2, expand=True)), cx, cy, alpha=min(1.0, k * 2))


@register("sm06_panel_reveal")
class PanelReveal(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title, self.sub = str(c.content.get("title", "")), str(c.content.get("subtitle", ""))
        self.caps = [str(x) for x in c.content.get("captions", [])]
        fnt, self.size = self.fit_font(self.title, p["font_start"], p["panel_w"] * self.w * 1.6, 0.02, "Inter", "semibold")
        self.ts, self.ss = self.sprite(self.title, fnt, self.pal("text")), self.sprite(self.sub, self.font(self.size * 0.75, "Inter", "medium"), self.pal("dim"))
        self.cs = [self.sprite(x, self.font(self.size * 0.6, "Inter", "semibold"), (255, 255, 255)) for x in self.caps]
        self.pw, self.ph = p["panel_w"] * self.w, p["panel_h"] * self.h
        rnd = random.Random(9)
        self.tints = [(rnd.randint(60, 200), rnd.randint(60, 200), rnd.randint(60, 200)) for _ in self.caps]

    def draw(self, t, img):
        p = self.p
        S.place(img, _left(self.ss), self.w * 0.06, self.h * 0.12, **S.anim(t, 0.0, "fade", 0.4))
        S.place(img, _left(self.ts), self.w * 0.06, self.h * 0.12 + self.size * 1.3, **S.anim(t, 0.1, "fade", 0.4))
        n = max(1, len(self.cs))
        for i, (cap, tint) in enumerate(zip(self.cs, self.tints)):
            a = S.anim(t, 0.4 + i * p["stagger"], "slide_r", p["slide"], dist=self.w * 0.4)
            if a.get("alpha", 1) <= 0:
                continue
            x = self.w * 0.08 + i * self.w * 0.03
            y = self.h * 0.32 + i * self.h * 0.03
            layer = G.canvas(int(self.pw), int(self.ph))
            G.over(layer, SH.rect([0, 0, self.pw, self.ph], tint + (255,), self.px(0.03)))
            G.over(layer, SH.rect([0, self.ph * 0.55, self.pw, self.ph], (0, 0, 0, 140), self.px(0.03)))
            S.place(layer, S.Sprite(cap.img, (0, 0.5)), self.px(0.04), self.ph * 0.8)
            S.place(img, S.Sprite(layer, (0, 0)), x + a.get("dx", 0), y, alpha=a.get("alpha", 1))

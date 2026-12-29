"""Educational: ed-01 … ed-06 (gm-08 shares ed-04)."""
from __future__ import annotations

import math
import random

from PIL import ImageDraw, ImageFilter

from .. import easing as E, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from .dc_group import _left
from .gm_group import card


@register("ed01_numbered_steps")
class NumberedSteps(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", ""))
        self.steps = c.content["steps"]
        tf, self.tsize = self.fit_font(self.title, p["title_size"], 0.8 * self.w, 0.02, "Source Serif 4", "semibold")
        self.ts = self.sprite(self.title, tf, self.pal("text"))
        self.r = self.px(p["dot_r"]) * 1.6
        self.nums = [self.sprite(str(i + 1), self.font(self.r * 0.5, "Source Serif 4", "semibold"), (255, 255, 255)) for i in range(len(self.steps))]
        self.labs = [self.sprite(str(s["label"]), self.font(self.px(p["label_size"]), "Source Serif 4", "semibold"), self.pal("label")) for s in self.steps]

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        self.put(img, self.ts, self.w / 2, self.h * 0.2, **S.anim(t, 0.0, "fade", 0.4))
        n = len(self.steps)
        x0, x1 = self.w * 0.14, self.w * 0.86
        y = self.h * 0.5
        k = E.out_cubic(E.progress(t, 0.2, 0.2 + p["line_dur"]))
        SH.line_at(img, [(x0, y), (E.mix(x0, x1, k), y)], self.pal("line") + (255,), max(2, int(self.px(0.002))))
        for i in range(n):
            x = E.mix(x0, x1, i / max(1, n - 1))
            a = S.anim(t, 0.3 + i * p["stagger"], "pop", 0.4)
            if a.get("alpha", 1) <= 0:
                continue
            G.over(img, SH.circle(int(self.r * 2), self.pal("accent") + (int(255 * a.get("alpha", 1)),)), (int(x - self.r * a.get("scale", 1)), int(y - self.r * a.get("scale", 1))))
            self.put(img, self.nums[i], x, y, alpha=a.get("alpha", 1))
            self.put(img, self.labs[i], x, y + self.r * 2.3, **S.anim(t, 0.3 + i * p["stagger"] + 0.15, "rise", 0.4))


@register("ed02_definition_card")
class DefinitionCard(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.word, self.kind, self.defn, self.hl = str(c.content.get("word", "")), str(c.content.get("kind", "")), str(c.content.get("definition", "")), str(c.content.get("highlight", ""))
        wf, self.size = self.fit_font(self.word, p["font_start"], 0.7 * self.w, 0.03, "Inter", "semibold")
        self.wf = wf
        self.ws = self.sprite(self.word, wf, self.pal("text"))
        self.ks = self.sprite(self.kind, self.font(self.px(p["tag_size"]), "Inter", "semibold"), self.pal("tag"), tracking=0.2)
        self.df = self.font(self.px(p["def_size"]), "Inter", "regular")
        self.lines = self.wrapped(self.defn, self.df, 0.72 * self.w)
        self.step = p["grid_step"] * self.w

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        x = 0
        while x < self.w:
            dr.line([(x, 0), (x, self.h)], fill=self.pal("grid") + (255,), width=1)
            x += int(self.step)
        y = 0
        while y < self.h:
            dr.line([(0, y), (self.w, y)], fill=self.pal("grid") + (255,), width=1)
            y += int(self.step)
        dr.rounded_rectangle([self.w * 0.7, self.h * 0.12, self.w * 0.95, self.h * 0.3], radius=self.px(0.03), fill=self.pal("block") + (255,))
        dr.rounded_rectangle([self.w * 0.05, self.h * 0.72, self.w * 0.22, self.h * 0.86], radius=self.px(0.03), fill=self.pal("block") + (255,))
        G.over(img, d)
        self.put(img, self.ks, self.w * 0.08 + self.ks.w / 2, self.h * 0.22, **S.anim(t, 0.1, "fade", 0.4))
        self.put(img, self.ws, self.w * 0.08 + self.ws.w / 2, self.h * 0.36, **S.anim(t, 0.2, "rise", 0.5))
        shown = self.defn[: int(min(len(self.defn), max(0, t - 0.8) * p["cps"]))]
        rem = shown
        y = self.h * 0.5
        for line in self.lines:
            part = rem[:len(line)]; rem = rem[len(line):]
            if part:
                S.place(img, _left(self.sprite(part, self.df, self.pal("text"))), self.w * 0.08, y)
            y += self.px(p["def_size"]) * 1.6
        if self.hl and shown.endswith(self.hl) or (self.hl and self.hl in shown):
            k = E.out_cubic(E.progress(t, 0.8 + len(self.defn) / p["cps"], 0.8 + len(self.defn) / p["cps"] + 0.4))
            for line in self.lines:
                if self.hl in line and k > 0:
                    j = line.find(self.hl)
                    x0 = self.w * 0.08 + T.width(self.df, line[:j])
                    G.over(img, SH.rect([0, 0, T.width(self.df, self.hl) * k, self.px(p["def_size"]) * 1.2], self.pal("highlight") + (255,), 1), (int(x0), int(y - self.px(p["def_size"]) * 1.6 * (len(self.lines) - self.lines.index(line)) + self.px(p["def_size"]) * 0.35)))
                    S.place(img, _left(self.sprite(self.hl, self.df, self.pal("text"))), x0, y - self.px(p["def_size"]) * 1.6 * (len(self.lines) - self.lines.index(line)))


@register("ed03_checklist_card")
class ChecklistCard(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", ""))
        self.items = c.content["items"]
        tf, self.size = self.fit_font(max([self.title] + [i["label"] for i in self.items]), p["font_start"], 0.5 * self.w, 0.02, "Inter", "medium")
        self.ts = self.sprite(self.title, self.font(self.size * 1.4, "Inter", "semibold"), self.pal("title"))
        self.rows = [(self.sprite(i["label"], tf, self.pal("text")), i.get("state", "todo")) for i in self.items]
        self.later = self.sprite("Later", self.font(self.px(p["later_size"]), "Caveat", "bold"), self.pal("later"))
        self.cw, self.ch = p["card_w"] * self.w, p["card_h"] * self.h * (0.75 if self.h > self.w else 1.0)

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        x0, y0 = (self.w - self.cw) / 2, (self.h - self.ch) / 2
        G.over(img, SH.shadowed_box([x0, y0, x0 + self.cw, y0 + self.ch], self.pal("card") + (255,), self.px(0.025), ss=2), (int(x0 - 30), int(y0 - 30)))
        self.put(img, self.ts, x0 + self.px(0.04) + self.ts.w / 2, y0 + self.px(0.05), **S.anim(t, 0.0, "fade", 0.4))
        y = y0 + self.px(0.12)
        for i, (sp, state) in enumerate(self.rows):
            k = E.out_cubic(E.progress(t, 0.4 + i * p["stagger"], 0.4 + i * p["stagger"] + 0.3))
            a = S.anim(t, 0.2 + i * p["stagger"] * 0.5, "fade", 0.3).get("alpha", 1)
            bx = x0 + self.px(0.05)
            G.over(img, SH.rect([0, 0, self.size * 0.6, self.size * 0.6], self.pal("check") + (int(255 * k),) if state != "todo" else self.pal("box") + (int(255 * a),), self.size * 0.1), (int(bx), int(y - self.size * 0.5)))
            S.place(img, _left(sp), bx + self.size * 0.9, y, alpha=a)
            if state == "done":
                SH.check(img, bx + self.size * 0.3, y - self.size * 0.2, self.size * 0.4, (255, 255, 255, 255), max(2, int(self.size * 0.08)), k)
            if state == "later":
                SH.strikethrough(img, bx + self.size * 0.9, bx + self.size * 0.9 + sp.w, y - self.size * 0.25, self.pal("strike") + (255,), max(2, int(self.size * 0.07)), k)
                self.put(img, self.later, bx + self.size * 1.6 + sp.w + self.later.w / 2, y + self.size * 0.5, **S.anim(t, 0.4 + i * p["stagger"] + 0.3, "pop", 0.35))
            y += self.size * 2.0


@register("ed04_versus_lists")
class VersusLists(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.left, self.right = str(c.content.get("left", "Wasters")), str(c.content.get("right", "Savers"))
        self.li = [str(x) for x in c.content.get("left_items", [])]
        self.ri = [str(x) for x in c.content.get("right_items", [])]
        fnt, self.size = self.fit_font(max([self.left, self.right] + self.li + self.ri, key=len), p["font_start"], 0.4 * self.w, 0.02, "Inter", "bold")
        self.lh = self.px(p["strip_h"]) * 1.6
        self.ls = self.sprite(self.left, fnt, self.pal("text"))
        self.rs = self.sprite(self.right, fnt, self.pal("text"))
        self.li_s = [self.sprite(s, self.font(self.size * 0.8, "Inter", "semibold"), self.pal("text")) for s in self.li]
        self.ri_s = [self.sprite(s, self.font(self.size * 0.8, "Inter", "semibold"), self.pal("text")) for s in self.ri]

    def _strip(self, img, spr, x, y, col, a, rot):
        if a <= 0:
            return
        w = spr.w + self.size * 0.9
        layer = G.canvas(int(w), int(self.lh))
        G.over(layer, SH.rect([0, 0, w, self.lh], self.pal("strip") + (255,), self.size * 0.08))
        S.place(layer, spr, w / 2 + self.size * 0.2, self.lh / 2)
        G.over(layer, SH.circle(int(self.size * 0.5), col + (255,)), (int(self.size * 0.2), int(self.lh / 2 - self.size * 0.25)))
        S.place(img, S.Sprite(layer.rotate(rot, resample=2, expand=True)), x, y, alpha=a)

    def draw(self, t, img):
        p = self.p
        y = self.h * p["y"]
        self._strip(img, self.ls, self.w * p["left_x"], y, self.pal("no"), S.anim(t, 0.1, "pop", 0.4).get("alpha", 1), -4)
        self._strip(img, self.rs, self.w * p["right_x"], y, self.pal("yes"), S.anim(t, 0.35, "pop", 0.4).get("alpha", 1), 3)
        for i, sp in enumerate(self.li_s):
            a = S.anim(t, 0.9 + i * p["stagger"], "pop", 0.35)
            self._strip(img, sp, self.w * p["left_x"], y + self.lh * (1.3 + i * 1.2), self.pal("no"), a.get("alpha", 1), 2 * (1 if i % 2 else -1))
        for i, sp in enumerate(self.ri_s):
            a = S.anim(t, 1.1 + i * p["stagger"], "pop", 0.35)
            self._strip(img, sp, self.w * p["right_x"], y + self.lh * (1.3 + i * 1.2), self.pal("yes"), a.get("alpha", 1), 2 * (1 if i % 2 else -1))


@register("ed05_sticky_notes")
class StickyNotes(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.centre = str(c.content.get("centre", "BRAINSTORM")).upper()
        self.notes = [str(n) for n in c.content.get("notes", [])]
        rnd = random.Random(6)
        n = int(p["notes"])
        self.pos = []
        while len(self.pos) < n:
            x, y = rnd.uniform(0.08, 0.92), rnd.uniform(0.1, 0.9)
            if 0.3 < x < 0.7 and 0.35 < y < 0.65:
                continue
            if all(math.hypot(x - a, y - b) > 0.16 for a, b, _ in self.pos):
                self.pos.append((x, y, rnd.uniform(-14, 14)))
        self.cols = [self.pal("note_a"), self.pal("note_b"), self.pal("note_c"), self.pal("note_a")]
        self.cf, self.csize = self.fit_font(self.centre, p["centre_size"], 0.46 * self.w, 0.03, "Caveat", "bold")
        self.cs = self.sprite(self.centre, self.cf, self.pal("text"))
        self.ns = [self.sprite(s, self.font(self.px(0.03), "Caveat", "bold"), self.pal("text")) for s in self.notes]
        self.side = self.px(0.16)

    def _note(self, img, spr, x, y, col, rot, a, scale):
        if a <= 0:
            return
        side = max(spr.w + self.px(0.03), self.side)
        layer = G.canvas(int(side * 1.3), int(side * 1.3))
        G.over(layer, SH.rect([side * 0.15, side * 0.15 + 8, side * 1.15, side * 1.15 + 8], (0, 0, 0, 70), 2), (0, 0))
        G.over(layer, SH.rect([side * 0.15, side * 0.15, side * 1.15, side * 1.15], col + (255,), 2), (0, 0))
        S.place(layer, spr, side * 0.65, side * 0.65)
        G.over(layer, SH.circle(int(self.px(p_pin := 0.012)), (90, 60, 60, 255)), (int(side * 0.65 - self.px(0.006)), int(side * 0.12)))
        S.place(img, S.Sprite(layer.rotate(rot, resample=2, expand=True)), x, y, alpha=a, scale=scale)

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        rnd = random.Random(3)
        for _ in range(400):
            ex, ey = rnd.uniform(0, self.w), rnd.uniform(0, self.h)
            dr.ellipse([ex, ey, ex + self.px(0.03), ey + self.px(0.03)], fill=(200, 170, 120, 40))
        G.over(img, d.filter(ImageFilter.GaussianBlur(3)))
        for i, ((x, y, rot), spr) in enumerate(zip(self.pos, self.ns)):
            a = S.anim(t, 0.15 + i * 0.08, "pop", 0.4)
            self._note(img, spr, self.w * x, self.h * y, self.cols[i % 4], rot, a.get("alpha", 1), a.get("scale", 1))
        a = S.anim(t, 0.1 + len(self.ns) * 0.08, "pop", 0.5)
        self._note(img, self.cs, self.w / 2, self.h / 2, self.pal("centre"), -3, a.get("alpha", 1), a.get("scale", 1))


@register("ed06_top_list")
class TopList(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", ""))
        self.items = c.content["items"]
        tf, self.ts = self.fit_font(self.title, p["title_size"], 0.4 * self.w, 0.02, "Inter", "semibold")
        self.title_s = self.sprite(self.title, tf, self.pal("text"))
        fnt, self.size = self.fit_font(max(i["label"] for i in self.items), p["font_start"], 0.5 * self.w, 0.02, "Inter", "semibold")
        self.rows = [(self.sprite(str(i.get("sub", k + 1)), self.font(self.size, "Inter", "semibold"), self.pal("num")), self.sprite(i["label"], fnt, self.pal("text"))) for k, i in enumerate(self.items)]
        self.rh = p["row_h"] * self.h * (1.6 if self.h > self.w else 1.0)

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        S.place(img, _left(self.title_s), self.w * 0.07, self.h * 0.3, **S.anim(t, 0.0, "fade", 0.4))
        y = self.h * 0.18
        x0 = self.w * (0.1 if self.h > self.w else 0.45)
        for i, (num, lab) in enumerate(self.rows):
            a = S.anim(t, 0.3 + i * p["stagger"], "slide_r", p["slide"], dist=self.w * 0.2)
            if a.get("alpha", 1) <= 0:
                y += self.rh; continue
            top = i == 0
            G.over(img, SH.rect([0, 0, self.w * 0.86, self.rh * 0.82], (self.pal("top") if top else self.pal("row")) + (int(255 * a.get("alpha", 1)),), self.rh * 0.14), (int(self.w * 0.07 + a.get("dx", 0)), int(y)))
            col = (255, 255, 255) if top else self.pal("num")
            S.place(img, _left(self.sprite(num.img and str(self.items[i].get("sub", i + 1)), self.font(self.size, "Inter", "semibold"), col)), self.w * 0.1 + a.get("dx", 0), y + self.rh * 0.41)
            S.place(img, _left(self.sprite(lab.img and self.items[i]["label"], self.font(self.size, "Inter", "semibold"), (255, 255, 255) if top else self.pal("text"))), self.w * 0.16 + a.get("dx", 0), y + self.rh * 0.41)
            y += self.rh

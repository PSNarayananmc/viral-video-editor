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
    """Glossary card: small source tag, a big lowercase term with its phonetics, the typed definition, grid
    paper in the top-right corner and two soft blocks (reference: Definition Card)."""

    def setup(self):
        c, p = self.c, self.p
        self.word, self.kind, self.defn, self.hl = str(c.content.get("word", "")), str(c.content.get("kind", "")), str(c.content.get("definition", "")), str(c.content.get("highlight", ""))
        wf, self.size = self.fit_width(self.word, "Poppins", "bold", min(self.w * 0.5, self.h * 0.9), 0.03)
        self.ws = self.sprite(self.word, wf, self.pal("text"))
        self.tag = self.sprite("◉  " + self.kind, self.font(self.h * p["tag_size"], "Inter", "semibold"), self.pal("tag"))
        self.df = self.font(self.h * p["def_size"], "Inter", "regular")
        self.lines = self.wrapped(self.defn, self.df, 0.78 * self.w)
        self.flat = "".join(self.lines)
        self.step = p["grid_step"] * self.w

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        x = self.w * 0.68
        while x < self.w:
            dr.line([(x, 0), (x, self.h * 0.26)], fill=self.pal("grid") + (255,), width=1)
            x += int(self.step)
        y = 0
        while y < self.h * 0.26:
            dr.line([(self.w * 0.68, y), (self.w, y)], fill=self.pal("grid") + (255,), width=1)
            y += int(self.step)
        dr.rounded_rectangle([self.w * 0.82, self.h * 0.05, self.w * 1.0, self.h * 0.19], radius=self.h * 0.05, fill=self.pal("block") + (255,))
        dr.rounded_rectangle([self.w * 0.06, self.h * 0.82, self.w * 0.2, self.h * 0.95], radius=self.h * 0.04, fill=self.pal("block") + (255,))
        G.over(img, d)
        lx = self.w * 0.035
        S.place(img, _left(self.tag), lx, self.h * 0.3, **S.anim(t, 0.1, "fade", 0.4))
        S.place(img, _left(self.ws), lx - self.size * 0.04, self.h * 0.49, **S.anim(t, 0.2, "rise", 0.5))
        n = int(min(len(self.flat), max(0, t - 0.8) * p["cps"]))
        shown = self.flat[:n]
        y = self.h * 0.62
        for line in self.lines:
            part = shown[:len(line)]; shown = shown[len(line):]
            if part:
                S.place(img, _left(self.sprite(part, self.df, self.pal("text"))), lx, y)
            y += self.h * p["def_size"] * 1.6
        if self.hl and self.hl in self.flat and n >= self.flat.find(self.hl) + len(self.hl):
            k = E.out_cubic(E.progress(t, 0.8 + (self.flat.find(self.hl) + len(self.hl)) / p["cps"], 0.8 + (self.flat.find(self.hl) + len(self.hl)) / p["cps"] + 0.4))
            for li, line in enumerate(self.lines):
                if self.hl in line and k > 0:
                    j = line.find(self.hl)
                    x0 = lx + T.width(self.df, line[:j])
                    yy = self.h * 0.62 + li * self.h * p["def_size"] * 1.6
                    G.over(img, SH.rect([0, 0, T.width(self.df, self.hl) * k, self.h * p["def_size"] * 1.15], self.pal("highlight") + (255,), 1), (int(x0), int(yy - self.h * p["def_size"] * 0.75)))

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
    """Two-column countdown: title with a small accent dash on the left, white rounded rows on the right;
    the row that just arrived is the accent colour with a white number disc (reference: Top 5 Countdown List)."""

    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", ""))
        self.items = c.content["items"]
        self.portrait = self.h > self.w
        tf, self.tsize, self.tlines = self.fit_block(self.title, "Poppins", "semibold", (0.86 if self.portrait else 0.3) * self.w, 3, start=p["title_size"])
        self.ts = [self.sprite(l, tf, self.pal("text")) for l in self.tlines]
        self.rx0 = self.w * (0.05 if self.portrait else 0.38)
        self.rw = self.w * (0.9 if self.portrait else 0.56)
        avail = self.h * (0.44 if self.portrait else 0.78)
        self.n_rows = len(self.items)
        self.rh = min(p["row_h"] * self.h, avail / self.n_rows)
        self.row_h = self.rh * 0.86
        fnt, self.size = self.fit_font(max(str(i["label"]) for i in self.items), 0.5, self.rw * 0.72, 0.02, "Inter", "semibold")
        self.size = min(self.size, self.row_h * 0.42)
        fnt = self.font(self.size, "Inter", "semibold")
        self.fnt = fnt
        self.rows = [(self.sprite(str(i.get("sub", k + 1)), self.font(self.size * 0.95, "Inter", "semibold"), self.pal("top")), self.sprite(str(i["label"]), fnt, self.pal("text"))) for k, i in enumerate(self.items)]
        self.hot_rows = [self.sprite(str(i["label"]), fnt, (255, 255, 255)) for i in self.items]
        self.hot_nums = [self.sprite(str(i.get("sub", k + 1)), self.font(self.size * 0.95, "Inter", "semibold"), self.pal("top")) for k, i in enumerate(self.items)]
        self.ty = (self.h * 0.1 + th_h(self.ts)) if self.portrait else self.h / 2

    def _arrival(self, i):
        return 0.3 + i * self.p["stagger"] + self.p["slide"]

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        th = th_h(self.ts)
        y = self.ty - th / 2
        x = self.w * (0.05 if self.portrait else 0.035)
        if not self.portrait:
            SH.line_at(img, [(x, y - self.h * 0.035), (x + self.w * 0.02, y - self.h * 0.035)], self.pal("top") + (255,), max(2, int(self.h * 0.006)))
        for sp in self.ts:
            S.place(img, _left(sp), x, y + sp.h * 0.8, **S.anim(t, 0.0, "fade", 0.4))
            y += sp.h * 0.8 * 1.15
        top_y = self.ty + th / 2 + self.h * 0.02 if self.portrait else self.h / 2 - self.rh * self.n_rows / 2 + self.rh * 0.07
        cur = -1
        for i in range(self.n_rows):
            if t >= self._arrival(i):
                cur = i
        for i in range(self.n_rows):
            a = S.anim(t, 0.3 + i * p["stagger"], "slide_r", p["slide"], dist=self.w * 0.2)
            if a.get("alpha", 1) <= 0:
                continue
            yy = top_y + i * self.rh
            hot = i == cur
            al = a.get("alpha", 1)
            G.over(img, SH.rect([0, 0, self.rw, self.row_h], (self.pal("top") if hot else self.pal("row")) + (int(255 * al),), self.row_h * 0.3), (int(self.rx0 + a.get("dx", 0)), int(yy)))
            r = self.row_h * 0.26
            cx = self.rx0 + self.row_h * 0.5 + a.get("dx", 0)
            G.over(img, SH.circle(int(r * 2), (255, 255, 255, int(255 * al)) if hot else self.pal("top") + (int(45 * al),)), (int(cx - r), int(yy + self.row_h / 2 - r)))
            S.place(img, (self.hot_nums[i] if hot else self.rows[i][0]), cx, yy + self.row_h / 2, alpha=al)
            S.place(img, _left(self.hot_rows[i] if hot else self.rows[i][1]), self.rx0 + self.row_h * 1.05 + a.get("dx", 0), yy + self.row_h / 2, alpha=al)


def th_h(sprites):
    return sum(sp.h * 0.8 * 1.15 for sp in sprites)


@register("ed09_measurement_lines")
class MeasurementLines(Gfx):
    """Construction-style dimension callouts: an arrowed measure line draws on, end ticks snap in,
    then the measurement chip pops in the mono face ("24 ft") — the Edit Kit's measurement lines
    snapping onto walls. One or two measures, stacked with a stagger."""

    def setup(self):
        c, p = self.c, self.p
        rows = list(c.content.get("measures") or [])
        if not rows:
            rows = [{"value": str(c.content.get("value", "24 ft")), "label": str(c.content.get("label", "SPAN"))}]
        self.rows = [r for r in rows if r.get("value")][:2]
        self.chip_font = self.font(self.px(0.028), "JetBrains Mono", "medium")
        self.chips = [(self.sprite(f"{r['value']}", self.chip_font, self.pal("accent")),
                       self.sprite(str(r.get("label", ""))[:18], self.font(self.px(0.014), "JetBrains Mono", "medium"), self.pal("dim")))
                      for r in self.rows]

    def draw(self, t, frame):
        p = self.p
        n = len(self.rows)
        for i, (chip, lab) in enumerate(self.chips):
            t0 = i * p["stagger"]
            y = self.h * (0.5 + (i - (n - 1) / 2) * p["row_gap"])
            half = self.w * p["line_len"] / 2
            x0, x1 = self.w / 2 - half, self.w / 2 + half
            k = E.out_cubic(E.progress(t, t0, t0 + p["draw"]))   # line draws on, left -> right
            if k <= 0:
                continue
            SH.line_at(frame, [(x0, y), (x0 + (x1 - x0) * k, y)], self.pal("line") + (int(255 * p["line_alpha"]),), max(3, int(self.h * 0.0035)))
            # end ticks snap when the line reaches them
            for tx, kk in ((x0, 0.05), (x1, 1.0)):
                if k >= kk:
                    tk = E.out_back(E.progress(t, t0 + p["draw"] * kk, t0 + p["draw"] * kk + 0.18), 1.6)
                    th = self.h * 0.02 * tk
                    G.over(frame, SH.rect([tx - self.w * 0.001, y - th / 2, self.w * 0.002, y + th / 2],
                                           self.pal("line") + (255,), 0), (0, 0))
            # measurement chip + label pop after the line lands
            ck = E.out_back(E.progress(t, t0 + p["draw"] * 0.55, t0 + p["draw"] * 0.55 + 0.3), 1.5)
            if ck > 0:
                pad = chip.h * 0.5
                bw = chip.w + pad * 2
                G.over(frame, G.rounded_box([self.w / 2 - bw / 2, y - chip.h * 0.62, self.w / 2 + bw / 2, y + chip.h * 0.62],
                                             chip.h * 0.3, fill=self.pal("chip") + (int(255 * min(1, ck * 2)),), ss=2))
                self.put(frame, chip, self.w / 2, y - chip.h * 0.02, scale=max(0.01, ck))
                if lab is not None and lab.w > 2:
                    lk = E.out_cubic(E.progress(t, t0 + p["draw"] * 0.55 + 0.22, t0 + p["draw"] * 0.55 + 0.5))
                    self.put(frame, lab, self.w / 2, y - chip.h * 0.62 - lab.h * 0.8, alpha=lk * 0.9)

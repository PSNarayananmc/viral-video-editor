"""Gaming / esports and infographics: gm-01, gm-02, gm-04 … gm-06, in-01 … in-04
(gm-03 shares in-01, gm-07 shares kt-10, gm-08 shares ed-04)."""
from __future__ import annotations

import math

from PIL import ImageDraw

from .. import easing as E, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from .dc_group import _left


def card(img, x0, y0, w, h, fill, radius, alpha=1.0, outline=None):
    G.over(img, SH.rect([0, 0, w, h], tuple(fill) + (int(255 * alpha),), radius, outline, 2, ss=2), (int(x0), int(y0)))


@register("gm01_kill_feed")
class KillFeed(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.ev = c.content["events"]
        fnt, self.size = self.fit_font(max((e["text"] + " " + e.get("tag", "") for e in self.ev), key=len), p["font_start"], 0.5 * self.w, 0.02, "JetBrains Mono", "bold")
        self.rows = [(self.sprite(e["text"], fnt, self.pal("text")), self.sprite(e.get("tag", ""), self.font(self.size * 0.8, "JetBrains Mono", "medium"), self.pal("accent"))) for e in self.ev]
        self.rh = self.px(p["row_h"])

    def draw(self, t, img):
        p = self.p
        for i, (txt, tag) in enumerate(self.rows):
            a = S.merge(S.anim(t, 0.2 + i * p["stagger"], "slide_l", p["slide"], dist=self.w * 0.3), S.exit_anim(t, 0.2 + i * p["stagger"] + p["life"], "fade", 0.4))
            if a.get("alpha", 1) <= 0:
                continue
            w = txt.w + tag.w + self.size * 1.6
            x0 = self.w * p["x"] - w / 2 + a.get("dx", 0)
            y = self.h * 0.12 + i * self.rh
            card(img, x0, y, w, self.rh * 0.8, self.pal("panel"), self.size * 0.15, 0.85 * a.get("alpha", 1))
            S.place(img, _left(txt), x0 + self.size * 0.4, y + self.rh * 0.4, alpha=a.get("alpha", 1))
            S.place(img, _left(tag), x0 + self.size * 0.9 + txt.w, y + self.rh * 0.4, alpha=a.get("alpha", 1))


@register("gm02_scoreboard_bar")
class ScoreboardBar(Gfx):
    def setup(self):
        c, p = self.c, self.p
        fnt, self.size = self.fit_font(max(c.content.get("a", "BCN"), c.content.get("b", "CPH")), 0.075, 0.3 * self.w, 0.03, "JetBrains Mono", "bold")
        self.a, self.b = self.sprite(str(c.content.get("a", "BCN")), fnt, self.pal("text")), self.sprite(str(c.content.get("b", "CPH")), fnt, self.pal("text"))
        sf = self.font(self.px(p["tag_size"]), "JetBrains Mono", "medium")
        self.status = self.sprite("● " + str(c.content.get("status", "on schedule")), sf, self.pal("ok" if "time" in str(c.content.get("status")) else "warn"))
        self.ta, self.tb = self.sprite(str(c.content.get("ta", "09:40")), sf, self.pal("text")), self.sprite(str(c.content.get("tb", "12:20")), sf, self.pal("dim"))
        self.cw, self.ch = p["card_w"] * self.w, p["card_h"] * self.h * (0.75 if self.h > self.w else 1.0)

    def draw(self, t, img):
        p = self.p
        x0, y0 = (self.w - self.cw) / 2, (self.h - self.ch) / 2
        card(img, x0, y0, self.cw, self.ch, self.pal("card"), self.px(0.03), 1.0)
        card(img, x0, y0, self.cw, self.ch * 0.1, self.pal("accent"), self.px(0.03), 1.0)
        cy = y0 + self.ch * 0.5
        ax, bx = x0 + self.cw * 0.17, x0 + self.cw * 0.83
        self.put(img, self.a, ax, cy, **S.anim(t, 0.1, "fade", 0.3))
        self.put(img, self.b, bx, cy, **S.anim(t, 0.1, "fade", 0.3))
        k = E.out_cubic(E.progress(t, 0.3, 0.3 + p["arc_dur"]))
        pts = []
        for i in range(41):
            u = i / 40 * k
            pts.append((E.mix(ax, bx, u), cy - self.size * 0.9 * math.sin(u * math.pi)))
        if k > 0:
            SH.line_at(img, pts, self.pal("accent") + (255,), max(2, int(self.px(0.0025))))
            G.over(img, SH.circle(int(self.px(0.006)), self.pal("accent") + (255,)), (int(pts[-1][0] - self.px(0.003)), int(pts[-1][1] - self.px(0.003))))
        self.put(img, self.status, (ax + bx) / 2, cy + self.size * 0.9, **S.anim(t, 0.8, "fade", 0.4))
        self.put(img, self.ta, ax, cy + self.size * 1.6, **S.anim(t, 0.4, "fade", 0.4))
        self.put(img, self.tb, bx, cy + self.size * 1.6, **S.anim(t, 0.4, "fade", 0.4))


@register("in01_count_up_stat")
class CountUpStat(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.v, self.v0 = float(c.content.get("value", 0)), float(c.content.get("start_value", 0))
        self.dec = int(c.content.get("decimals", 0))
        self.prefix, self.suffix = str(c.content.get("prefix", "")), str(c.content.get("suffix", ""))
        self.label, self.sub = str(c.content.get("label", "")), str(c.content.get("sublabel", ""))
        fnt, self.size = self.fit_font(self.prefix + f"{self.v:,.{self.dec}f}" + self.suffix, p["font_start"], p["card_w"] * self.w * 0.9, 0.04, "Inter", "bold")
        self.fnt = fnt
        self.lab = self.sprite(self.label, self.font(self.px(0.03), "Inter", "medium"), self.pal("label")) if self.label else None
        self.sub_s = self.sprite(self.sub, self.font(self.px(p["delta_size"]), "Inter", "bold"), self.pal("accent")) if self.sub else None
        self.cw, self.ch = p["card_w"] * self.w, p["card_h"] * self.h * (0.75 if self.h > self.w else 1.0)

    def draw(self, t, img):
        p = self.p
        x0, y0 = (self.w - self.cw) / 2, (self.h - self.ch) / 2
        card(img, x0, y0, self.cw, self.ch, self.pal("card"), self.px(0.03), 1.0)
        if self.lab:
            self.put(img, self.lab, self.w / 2, y0 + self.ch * 0.22, **S.anim(t, 0.1, "fade", 0.3))
        v = E.mix(self.v0, self.v, E.out_cubic(E.progress(t, 0.2, 0.2 + p["count_dur"])))
        self.put(img, self.sprite(self.prefix + f"{v:,.{self.dec}f}" + self.suffix, self.fnt, self.pal("text")), self.w / 2, y0 + self.ch * 0.55)
        if self.sub_s:
            self.put(img, self.sub_s, self.w / 2, y0 + self.ch * 0.8, **S.anim(t, 0.2 + p["count_dur"] * 0.7, "rise", 0.4))


@register("gm04_moment_zoom")
class MomentZoom(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.v = float(c.content.get("value", 0))
        self.txt = str(c.content.get("prefix", "")) + (f"{self.v:,.{int(c.content.get('decimals', 0))}f}") + str(c.content.get("suffix", ""))
        fnt, self.size = (self.fit_width(self.txt, "Inter", "bold", self.ref_w(0.9), 0.05) if self.ref() else self.fit_font(self.txt, p["font_start"], 0.9 * self.w, 0.05, "Inter", "bold"))
        self.spr = self.sprite(self.txt, fnt, self.pal("text"))

    def draw(self, t, img):
        G.over(img, G.rounded_box([0, 0, self.w - 1, self.h - 1], 0, fill=(0, 0, 0, 90), ss=1))
        self.put(img, self.spr, self.w / 2, self.h * 0.55, **S.anim(t, 0.15, "pop", self.p["pop_dur"], overshoot=1.4))


@register("gm05_round_timer")
class RoundTimer(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.q = str(c.content.get("question", ""))
        self.n0 = int(c.content.get("count_from", 3))
        fnt, self.size = self.fit_font(self.q, p["font_start"], 0.84 * self.w, 0.03, "Inter", "bold")
        self.qs = self.sprite(self.q, fnt, self.pal("text"))
        self.r = self.px(p["ring_r"]) * 2.4
        self.nums = [self.sprite(str(i), self.font(self.r * 0.5, "Inter", "bold"), self.pal("text")) for i in range(self.n0 + 1)]

    def draw(self, t, img):
        p = self.p
        G.over(img, SH.gradient(self.w, self.h, self.pal("background"), tuple(min(255, v + 22) for v in self.pal("background"))))
        self.put(img, self.qs, self.w / 2, self.h * 0.36, **S.anim(t, 0.0, "fade", 0.4))
        step = min(self.n0, int(max(0, t - 0.3) / p["beat"]))
        n = self.n0 - step
        k = 1 - E.progress(t, 0.3 + step * p["beat"], 0.3 + (step + 1) * p["beat"])
        col = self.pal("ring_a") if n > 0 else self.pal("ring_b")
        cx, cy, r = self.w / 2, self.h * 0.6, self.r
        G.over(img, SH.ring(int(r * 2), self.pal("track") + (255,), int(r * 0.12)), (int(cx - r), int(cy - r)))
        G.over(img, SH.ring(int(r * 2), col + (255,), int(r * 0.12), k), (int(cx - r), int(cy - r)))
        self.put(img, self.nums[n], cx, cy, **S.anim(t, 0.3 + step * p["beat"], "pop", 0.3))


@register("gm06_upload_progress")
class UploadProgress(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.label, self.done = str(c.content.get("label", "")), str(c.content.get("done", "Ready!"))
        self.target = float(c.content.get("value", 100))
        fnt, self.size = self.fit_font(self.label, p["font_start"], 0.5 * self.w, 0.02, "Inter", "medium")
        self.lab = self.sprite(self.label, fnt, self.pal("text"))
        self.done_s = self.sprite(self.done, self.font(self.size * 1.2, "Inter", "semibold"), self.pal("text"))
        self.cw, self.ch = p["card_w"] * self.w, p["card_h"] * self.h * (0.75 if self.h > self.w else 1.0)
        self.bh = self.px(p["bar_h"])

    def draw(self, t, img):
        p = self.p
        x0, y0 = (self.w - self.cw) / 2, (self.h - self.ch) / 2
        k = E.in_out_quad(E.progress(t, 0.3, 0.3 + p["load_dur"]))
        ready = k >= 1
        card(img, x0, y0, self.cw, self.ch, self.pal("card"), self.px(0.025), 1.0)
        if not ready:
            self.put(img, self.lab, x0 + self.px(0.03) + self.lab.w / 2, y0 + self.ch * 0.3)
            pct = self.sprite(f"{int(round(self.target * k))}%", self.font(self.size * 1.3, "Inter", "semibold"), self.pal("text"))
            self.put(img, pct, x0 + self.cw - self.px(0.03) - pct.w / 2, y0 + self.ch * 0.3)
            bw = self.cw - self.px(0.06)
            G.over(img, SH.rect([0, 0, bw, self.bh], self.pal("track") + (255,), self.bh), (int(x0 + self.px(0.03)), int(y0 + self.ch * 0.58)))
            G.over(img, SH.rect([0, 0, bw * k, self.bh], self.pal("bar") + (255,), self.bh), (int(x0 + self.px(0.03)), int(y0 + self.ch * 0.58)))
        else:
            a = S.anim(t, 0.3 + p["load_dur"], "pop", 0.4)
            self.put(img, self.done_s, x0 + self.cw / 2, y0 + self.ch * 0.5, **a)
            SH.check(img, x0 + self.cw / 2, y0 + self.ch * 0.5 - self.size * 2.2, self.size * 1.6, self.pal("check") + (255,), max(3, int(self.size * 0.18)), E.progress(t, 0.3 + p["load_dur"] + 0.2, 0.3 + p["load_dur"] + 0.6))


@register("in02_bar_chart")
class BarChart(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title, self.sub = str(c.content.get("title", "")), str(c.content.get("subtitle", ""))
        self.items = c.content["items"]
        tf, self.ts = self.fit_font(self.title, p["font_start"], 0.86 * self.w, 0.02, "Source Serif 4", "semibold")
        self.title_s = self.sprite(self.title, tf, self.pal("text"))
        self.sub_s = self.sprite(self.sub, self.font(self.px(p["sub_size"]), "Source Serif 4", "regular"), self.pal("dim")) if self.sub else None
        self.lf = self.font(self.px(p["label_size"]), "Inter", "semibold")
        self.vf = self.font(self.px(p["label_size"]), "Inter", "semibold")
        self.labels = [self.sprite(str(i["label"]).upper(), self.lf, self.pal("text")) for i in self.items]
        self.values = [self.sprite(f"{int(round(float(i.get('value', 0))))}%", self.vf, self.pal("text")) for i in self.items]
        self.note = next((i.get("note") for i in self.items if i.get("note")), None)
        self.note_s = self.sprite(self.note, self.font(self.px(p["sub_size"]), "Caveat", "bold"), self.pal("mark")) if self.note else None
        self.maxv = max(float(i.get("value", 0)) for i in self.items) or 1
        self.rh = p["row_h"] * self.h
        self.cw = p["chart_w"] * self.w

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        x0 = self.w * 0.07
        self.put(img, self.title_s, self.w / 2, self.h * 0.16, **S.anim(t, 0.0, "fade", 0.4))
        if self.sub_s:
            self.put(img, self.sub_s, self.w / 2, self.h * 0.16 + self.ts * 1.3, **S.anim(t, 0.2, "fade", 0.4))
        y = self.h * 0.32
        lab_w = max(l.w for l in self.labels) + self.px(0.02)
        for i, it in enumerate(self.items):
            k = E.out_cubic(E.progress(t, 0.4 + i * p["stagger"], 0.4 + i * p["stagger"] + p["bar_dur"]))
            S.place(img, _left(self.labels[i]), x0, y)
            bw = (self.cw - lab_w - self.values[i].w - self.px(0.04)) * float(it.get("value", 0)) / self.maxv * k
            G.over(img, SH.rect([0, 0, max(1, bw), self.rh * 0.5], self.pal("bar_a" if i % 2 == 0 else "bar_b") + (255,), 2), (int(x0 + lab_w), int(y - self.rh * 0.22)))
            S.place(img, _left(self.values[i]), x0 + lab_w + bw + self.px(0.02), y, alpha=k)
            if self.note and i == 0:
                kn = E.progress(t, p["note_start"], p["note_start"] + 0.6)
                if kn > 0:
                    SH.hand_ellipse(img, x0 + lab_w + bw + self.values[i].w / 2 + self.px(0.01), y - self.rh * 0.05, self.values[i].w * 0.9, self.rh * 0.45, self.pal("mark") + (255,), 3, kn, seed=2)
                    self.put(img, self.note_s, x0 + lab_w + bw + self.values[i].w + self.px(0.08), y - self.rh * 0.4, **S.anim(t, p["note_start"] + 0.4, "fade", 0.4))
            y += self.rh


@register("in03_ring_progress")
class RingProgress(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", ""))
        self.opts = c.content["options"]
        self.tag = str(c.content.get("tag", ""))
        tf, self.ts = self.fit_font(self.title, p["title_size"], 0.86 * self.w, 0.02, "Inter", "semibold")
        self.title_s = self.sprite(self.title, tf, self.pal("text"))
        self.r = self.px(p["ring_r"]) * 1.6
        self.labs = [self.sprite(str(o["label"]), self.font(self.r * 0.17, "Inter", "semibold"), self.pal("text")) for o in self.opts]
        self.nums = [self.sprite(f"{int(round(float(o['value'])))}%", self.font(self.r * 0.3, "Inter", "semibold"), self.pal("text")) for o in self.opts]
        self.tag_s = self.sprite(self.tag, self.font(self.r * 0.15, "Inter", "semibold"), self.pal("tag_text")) if self.tag else None

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        self.put(img, self.title_s, self.w / 2, self.h * 0.2, **S.anim(t, 0.0, "fade", 0.4))
        n = len(self.opts)
        rw = self.r * 2
        gap = self.w * 0.12
        total = n * rw + (n - 1) * gap
        x = self.w / 2 - total / 2 + rw / 2
        cy = self.h * 0.5
        for i, o in enumerate(self.opts):
            k = E.out_cubic(E.progress(t, 0.4, 0.4 + p["count_dur"]))
            G.over(img, SH.ring(int(rw), self.pal("track") + (255,), int(self.px(p["ring_w"]))), (int(x - rw / 2), int(cy - rw / 2)))
            G.over(img, SH.ring(int(rw), self.pal("ring") + (255,), int(self.px(p["ring_w"])), float(o["value"]) / 100 * k), (int(x - rw / 2), int(cy - rw / 2)))
            self.put(img, self.labs[i], x, cy - self.r * 0.25, **S.anim(t, 0.2 + i * 0.2, "fade", 0.3))
            self.put(img, self.sprite(f"{int(round(float(o['value']) * k))}%", self.font(self.r * 0.3, "Inter", "semibold"), self.pal("text")), x, cy + self.r * 0.2)
            x += rw + gap
        if self.tag_s:
            best = max(range(n), key=lambda j: float(self.opts[j]["value"]))
            bx = self.w / 2 - total / 2 + best * (rw + gap) + rw / 2
            a = S.anim(t, p["tag_start"], "pop", 0.35)
            if a.get("alpha", 1) > 0:
                G.over(img, SH.pill(self.tag_s.w + self.r * 0.3, self.tag_s.h + self.r * 0.1, self.pal("tag") + (int(255 * a.get("alpha", 1)),)), (int(bx - (self.tag_s.w + self.r * 0.3) / 2), int(cy + rw / 2 + self.r * 0.05)))
                self.put(img, self.tag_s, bx, cy + rw / 2 + self.r * 0.05 + (self.tag_s.h + self.r * 0.1) / 2, alpha=a.get("alpha", 1))


@register("in04_line_chart")
class LineChart(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title, self.sub, self.src = str(c.content.get("title", "")), str(c.content.get("subtitle", "")), str(c.content.get("source", ""))
        self.pts = [float(v) for v in c.content["points"]]
        self.years = [str(y) for y in c.content.get("years", [])]
        self.tag = str(c.content.get("tag", ""))
        tf, self.ts = self.fit_font(self.title, p["font_start"], 0.86 * self.w, 0.02, "Source Serif 4", "semibold")
        self.title_s = self.sprite(self.title, tf, self.pal("text"))
        self.sub_s = self.sprite(self.sub, self.font(self.px(p["sub_size"]), "Source Serif 4", "regular"), self.pal("dim")) if self.sub else None
        self.src_s = self.sprite(self.src, self.font(self.px(p["sub_size"] * 0.9), "Source Serif 4", "regular"), self.pal("dim")) if self.src else None
        self.tag_s = self.sprite(self.tag, self.font(self.px(p["tag_size"]), "Inter", "semibold"), self.pal("tag_text")) if self.tag else None
        self.yf = self.font(self.px(p["sub_size"]), "Inter", "medium")
        self.xf = self.font(self.px(p["sub_size"]), "Inter", "medium")

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        self.put(img, self.title_s, self.w / 2, self.h * 0.12, **S.anim(t, 0.0, "fade", 0.4))
        if self.sub_s:
            self.put(img, self.sub_s, self.w / 2, self.h * 0.12 + self.ts * 1.2, **S.anim(t, 0.15, "fade", 0.4))
        x0, x1 = self.w * 0.1, self.w * 0.92
        y1, y0 = self.h * 0.78, self.h * (0.78 - p["chart_h"] * 0.6)
        vmax = max(self.pts) * 1.15
        n = len(self.pts)
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        for g in range(5):
            yy = y1 - (y1 - y0) * g / 4
            dr.line([(x0, yy), (x1, yy)], fill=self.pal("grid") + (255,), width=1)
            dr.text((x0 - self.px(0.005), yy), f"{vmax * g / 4:.0f}%", font=self.yf, fill=self.pal("dim") + (255,), anchor="rm")
        G.over(img, d)
        k = E.in_out_quad(E.progress(t, 0.4, 0.4 + p["draw_dur"]))
        m = max(2, int(n * k))
        xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
        ys = [y1 - (y1 - y0) * v / vmax for v in self.pts]
        if m >= 2:
            poly = list(zip(xs[:m], ys[:m])) + [(xs[m - 1], y1), (xs[0], y1)]
            d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
            dr.polygon(poly, fill=self.pal("fill") + (120,))
            G.over(img, d)
            SH.line_at(img, list(zip(xs[:m], ys[:m])), self.pal("line") + (255,), max(2, int(self.px(0.003))))
        for i, y in enumerate(self.years):
            if y:
                S.place(img, self.sprite(y, self.xf, self.pal("dim")), xs[i] if i < n else x0, y1 + self.px(0.025))
        if self.tag_s and k >= 1:
            bi = self.pts.index(max(self.pts))
            a = S.anim(t, 0.4 + p["draw_dur"], "pop", 0.35)
            G.over(img, SH.rect([0, 0, self.tag_s.w + self.px(0.02), self.tag_s.h + self.px(0.01)], self.pal("tag") + (int(255 * a.get("alpha", 1)),), self.px(0.004)), (int(xs[bi] - self.tag_s.w / 2 - self.px(0.01)), int(ys[bi] - self.tag_s.h - self.px(0.045))))
            self.put(img, self.tag_s, xs[bi], ys[bi] - self.px(0.035) - self.tag_s.h * (0.5 - self.tag_s.ay), alpha=a.get("alpha", 1))
        if self.src_s:
            S.place(img, _left(self.src_s), x0, self.h * 0.9, alpha=min(1.0, max(0.0, t - 0.5)))

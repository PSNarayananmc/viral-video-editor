"""Documentary storytelling: st-02 … st-08 (st-01 shares dc-05's marker list)."""
from __future__ import annotations

import math
import random

from PIL import ImageDraw, ImageFilter

from .. import easing as E, geo, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from .dc_group import _left


def newspaper(w, h, base, seed=8):
    im = SH.gradient(w, h, base, tuple(min(255, v + 18) for v in base)).convert("RGB")
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    colw = w // 4
    for col in range(4):
        y = int(h * 0.12)
        while y < h * 0.95:
            if rnd.random() < 0.12:
                y += int(h * 0.04); continue
            x0 = int(w * 0.04 + col * colw * 0.95)
            d.rectangle([x0, y, x0 + int(colw * 0.85 * rnd.uniform(0.5, 1.0)), y + max(2, int(h * 0.004))], fill=(70, 55, 35))
            y += int(h * 0.012)
    return im


@register("st02_year_gauge")
class YearGauge(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.label = str(c.content.get("label", ""))
        self.value = float(c.content.get("value", 2026))
        self.dec = int(c.content.get("decimals", 0))
        self.prefix, self.suffix = str(c.content.get("prefix", "")), str(c.content.get("suffix", ""))
        self.lab = self.sprite(self.label, self.font(self.px(p["font_start"]), "Inter", "medium"), self.pal("text")) if self.label else None
        self.fnt = self.font(self.px(p["number_size"]), "Inter", "medium")
        self.gw = p["gauge_w"] * self.w

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        gw = self.gw
        gx, gy = (self.w - gw) / 2, self.h * 0.33
        if self.lab:
            self.put(img, self.lab, self.w / 2, self.h * 0.18, **S.anim(t, 0.0, "fade", 0.4))
        g = E.out_cubic(E.progress(t, p["gauge_start"], p["gauge_start"] + p["gauge_dur"]))
        G.over(img, SH.arc_gauge(int(gw), int(gw / 2), self.pal("needle") + (255,), int(self.px(0.012)), g, bg=(40, 46, 70, 255)), (int(gx), int(gy)))
        ang = math.radians(180 + 180 * g)
        cx, cy = self.w / 2, gy + gw / 2 - self.px(0.01)
        nl = gw / 2 * 0.78
        SH.line_at(img, [(cx, cy), (cx + math.cos(ang) * nl, cy + math.sin(ang) * nl)], self.pal("needle") + (255,), max(3, int(self.px(0.008))))
        v = self.value * E.out_cubic(E.progress(t, p["gauge_start"] + 0.3, p["gauge_start"] + 0.3 + p["count_dur"]))
        txt = self.prefix + (f"{v:,.{self.dec}f}" if (self.dec or self.prefix or self.suffix) else f"{v:.0f}") + self.suffix
        self.put(img, self.sprite(txt, self.fnt, self.pal("number")), self.w / 2, self.h * 0.62, **S.anim(t, p["gauge_start"] + 0.3, "fade", 0.3))


@register("st03_map_spotlight")
class MapSpotlight(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.place = str(c.content.get("place", "Italy"))
        self.label = str(c.content.get("label", "")).upper()
        self.f = geo.find(self.place)
        self.lab = self.sprite(self.label, self.font(self.px(p["font_start"]), "Inter", "semibold"), self.pal("text"), tracking=0.12) if self.label else None

    def draw(self, t, img):
        p = self.p
        sea = SH.gradient(self.w, self.h, tuple(int(v * 0.7) for v in self.pal("sea")), self.pal("sea"))
        G.over(img, sea)
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        if self.f:
            polys = geo.project(geo.rings(self.f), self.w, self.h, 0.18)
        else:
            polys = [[(self.w * (0.5 + 0.3 * math.cos(a)), self.h * (0.5 + 0.3 * math.sin(a))) for a in [i / 40 * 6.283 for i in range(40)]]]
        for poly in polys:
            if len(poly) > 2:
                dr.polygon(poly, fill=self.pal("land") + (255,))
        G.over(img, d)
        k = E.in_out_quad(E.progress(t, 0.2, 0.2 + p["glow_dur"]))
        if k > 0:
            gl = G.canvas(self.w, self.h); gd = ImageDraw.Draw(gl)
            for poly in polys:
                if len(poly) > 2:
                    gd.polygon(poly, fill=self.pal("glow") + (255,))
            glow = gl.filter(ImageFilter.GaussianBlur(self.w * 0.02))
            glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.9 * k)))
            G.over(img, glow)
            fill = gl.copy()
            a = fill.getchannel("A").point(lambda v: int(v * 0.75 * E.progress(t, 0.8, 0.8 + p["glow_dur"])))
            fill.putalpha(a)
            G.over(img, fill)
        if self.lab and t >= 0.2 + p["glow_dur"] * 0.7:
            a = S.anim(t, 0.2 + p["glow_dur"] * 0.7, "drop", 0.5, dist=self.h * 0.15)
            px, py = self.w * 0.5, self.h * 0.3
            G.over(img, SH.circle(int(self.px(0.016)), self.pal("glow") + (255,), (255, 255, 255, 255), 3), (int(px - self.px(0.008)), int(py - self.px(0.008) + a.get("dy", 0))))
            self.put(img, self.lab, px, py + self.px(0.045), **S.merge(a, {"dy": a.get("dy", 0) + self.px(0.03)}))


@register("st04_timeline_marker")
class TimelineMarker(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.steps = c.content["steps"]
        self.chev_h = p["chevron_h"] * self.h
        self.chev_w = self.chev_h * 1.5
        self.labels = [self.sprite(str(s["label"]), self.font(self.px(p["font_start"]), "Inter", "semibold"), self.pal("label")) for s in self.steps]
        self.nums = [self.sprite(str(s.get("sub", f"{i+1:02d}")), self.font(self.chev_h * 0.42, "Inter", "bold"), self.pal("background")) for i, s in enumerate(self.steps)]

    def draw(self, t, img):
        p = self.p
        tint = G.canvas(self.w, self.h)
        G.over(tint, SH.gradient(self.w, self.h, self.pal("background"), tuple(min(255, v + 30) for v in self.pal("background"))))
        tint.putalpha(tint.getchannel("A").point(lambda v: int(v * 0.55)))
        G.over(img, tint)
        n = len(self.steps)
        total_w = n * self.chev_w * 0.78 + (n - 1) * self.chev_w * 0.1
        x = self.w / 2 - total_w / 2
        y = self.h * 0.5
        for i in range(n):
            a = S.anim(t, 0.2 + i * p["stagger"], "slide_r", p["slide"], dist=self.w * 0.25)
            if a.get("alpha", 1) <= 0:
                x += self.chev_w * 0.88; continue
            G.over(img, SH.chevron(int(self.chev_w), int(self.chev_h), self.pal("chevron") + (int(255 * a.get("alpha", 1)),)), (int(x + a.get("dx", 0)), int(y - self.chev_h / 2)))
            self.put(img, self.nums[i], x + self.chev_w * 0.45 + a.get("dx", 0), y, alpha=a.get("alpha", 1))
            self.put(img, self.labels[i], x + self.chev_w * 0.45 + a.get("dx", 0), y + self.chev_h * 1.1, **S.anim(t, 0.2 + i * p["stagger"] + 0.2, "rise", 0.4))
            x += self.chev_w * 0.88


@register("st05_source_card")
class SourceCard(Gfx):
    def video_filters(self):
        return ["gblur=sigma=18", "eq=brightness=-0.05"]

    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", "")).upper()
        self.items = [str(i["label"]) for i in c.content["items"]]
        self.ts = self.sprite(self.title, self.font(self.px(p["font_start"]), "Inter", "bold"), self.pal("text"))
        self.is_ = [self.sprite(s, self.font(self.px(p["item_size"]), "Inter", "medium"), self.pal("text")) for s in self.items]
        self.pw, self.ph = p["panel_w"] * self.w, p["panel_h"] * self.h

    def draw(self, t, img):
        p = self.p
        a = S.anim(t, 0.1, "slide_r", 0.5, dist=self.w * 0.3)
        x0, y0 = self.w * p["panel_x"] - self.pw / 2, self.h * p["panel_y"]
        panel = SH.rect([0, 0, self.pw, self.ph], self.pal("panel") + (int(225 * a.get("alpha", 1)),), self.px(0.02))
        if a.get("alpha", 1) <= 0:
            return
        G.over(img, panel, (int(x0 + a.get("dx", 0)), int(y0)))
        self.put(img, self.ts, x0 + self.px(0.03) + a.get("dx", 0), y0 + self.px(0.04), alpha=a.get("alpha", 1))
        y = y0 + self.px(0.09)
        for i, sp in enumerate(self.is_):
            k = S.anim(t, 0.5 + i * p["stagger"], "rise", 0.35, dist=20)
            if k.get("alpha", 1) > 0:
                G.over(img, SH.circle(int(self.px(0.008)), self.pal("text") + (int(255 * k.get("alpha", 1)),)), (int(x0 + self.px(0.03) + a.get("dx", 0)), int(y - self.px(0.004))))
                S.place(img, _left(sp), x0 + self.px(0.05) + a.get("dx", 0), y, alpha=k.get("alpha", 1), dy=k.get("dy", 0))
            y += self.px(p["item_size"]) * 1.9


@register("st06_reveal_list")
class RevealList(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", "")).upper()
        self.items = [f"{i+1}.  " + str(it["label"]).upper() for i, it in enumerate(c.content["items"])]
        tf, self.tsize = self.fit_font(self.title, p["title_size"], 0.86 * self.w, 0.03, "Anton", "regular")
        fnt, self.size = self.fit_font(max(self.items, key=len), p["font_start"], 0.86 * self.w, 0.02, "Anton", "regular")
        self.fnt = fnt
        self.ts = self.sprite(self.title, tf, self.pal("text"))
        self.rows = []
        for s in self.items:
            num, rest = s.split(".  ", 1) if ".  " in s else ("", s)
            self.rows.append((self.sprite(num + ".", self.font(self.size * 0.7, "Inter", "semibold"), self.pal("text")), self.sprite(rest, fnt, self.pal("text"))))
        self.lh = self.size * p["line_gap"]

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        x0 = self.w * 0.07
        y = self.h * 0.14
        self.put(img, self.ts, self.w / 2, y, **S.anim(t, 0.0, "fade", 0.4))
        y += self.tsize * 1.2
        for i, (num, rest) in enumerate(self.rows):
            k = E.out_cubic(E.progress(t, 0.5 + i * p["stagger"], 0.5 + i * p["stagger"] + p["reveal_dur"]))
            if k <= 0:
                y += self.lh; continue
            w = num.w + rest.w + self.size * 0.2
            S.place(img, _left(num), x0, y)
            S.place(img, _left(rest), x0 + num.w + self.size * 0.2, y)
            bw = w * (1 - k)
            if bw > 1:
                G.over(img, SH.rect([0, 0, bw, self.size * 1.1], self.pal("bar") + (255,), 0), (int(x0 + w * k), int(y - self.size * 0.8)))
            y += self.lh


@register("st07_clipping_scan")
class ClippingScan(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.head = str(c.content.get("headline", ""))
        self.body = str(c.content.get("body", ""))
        self.hl = str(c.content.get("highlight", ""))
        self.hf, self.hs = self.fit_font(self.head.split(" ")[0] + " " + self.head.split(" ")[1] if " " in self.head else self.head, p["font_start"] * 1.2, 0.86 * self.w, 0.02, "Source Serif 4", "bold")
        self.hf = self.font(self.px(p["font_start"] * 1.3), "Source Serif 4", "bold")
        self.hlines = self.wrapped(self.head, self.hf, 0.86 * self.w)
        self.bf = self.font(self.px(p["font_start"] * 0.8), "Source Serif 4", "regular")
        self.blines = self.wrapped(self.body, self.bf, 0.86 * self.w)
        self.paper = newspaper(int(self.w * 1.15), int(self.h * 1.15), self.pal("background"))

    def draw(self, t, img):
        p = self.p
        z = 1.0 + p["zoom"] * t / max(0.1, self.dur)
        bg = self.paper.resize((int(self.paper.width / z), int(self.paper.height / z)), 1)
        G.over(img, bg.convert("RGBA"), (int((self.w - bg.width) / 2), int((self.h - bg.height) / 2)))
        x0, y = self.w * 0.07, self.h * 0.16
        lh = self.hs * 1.1
        for li, line in enumerate(self.hlines):
            S.place(img, _left(self.sprite(line, self.hf, self.pal("text"))), x0, y)
            y += lh
        y += self.hs * 0.4
        hl_pos = []
        for li, line in enumerate(self.blines):
            S.place(img, _left(self.sprite(line, self.bf, self.pal("text"))), x0, y)
            if self.hl and self.hl in line:
                k = line.find(self.hl)
                hl_pos.append((y, x0 + T.width(self.bf, line[:k]), x0 + T.width(self.bf, line[:k + len(self.hl)])))
            y += self.hs * 0.95
        ka = E.progress(t, p["arrow_start"], p["arrow_start"] + 0.5)
        if ka > 0 and hl_pos:
            hy, hx0, hx1 = hl_pos[0]
            SH.arrow(img, (hx0 - self.hs * 2.5, hy + self.hs * 2.2), (hx0 - self.hs * 0.6, hy + self.hs * 0.6), self.pal("mark") + (255,), max(3, int(self.hs * 0.08)), self.hs * 0.4, ka, 0.35)
            SH.hand_ellipse(img, (hx0 + hx1) / 2, hy - self.hs * 0.35, (hx1 - hx0) / 2 + self.hs * 0.3, self.hs * 0.75, self.pal("mark") + (255,), max(3, int(self.hs * 0.07)), E.progress(t, p["circle_start"], p["circle_start"] + p["circle_dur"]), seed=3)


@register("st08_contrast_arrow")
class ContrastArrow(Gfx):
    def video_filters(self):
        return ["gblur=sigma=16", "eq=brightness=-0.08"]

    def setup(self):
        c, p = self.c, self.p
        self.left, self.right = str(c.content.get("left", "")), str(c.content.get("right", ""))
        fnt, self.size = self.fit_font(max(self.left, self.right, key=len), p["font_start"], 0.42 * self.w, 0.03, "Inter", "semibold")
        self.l = self.sprite(self.left, fnt, self.pal("text"))
        self.r = self.sprite(self.right, fnt, self.pal("accent"))

    def draw(self, t, img):
        p = self.p
        y = self.h * 0.62
        self.put(img, self.l, self.w * 0.28, y, **S.anim(t, 0.1, "rise", 0.4))
        k = E.out_cubic(E.progress(t, p["arrow_start"], p["arrow_start"] + p["arrow_dur"]))
        if k > 0:
            SH.arrow(img, (self.w * 0.28 + self.l.w / 2 + self.px(0.02), y - self.size * 0.9), (self.w * 0.72 - self.r.w / 2 - self.px(0.02), y - self.size * 0.9), self.pal("arrow") + (255,), max(3, int(self.px(0.006))), self.px(0.02), k, 0.35)
        self.put(img, self.r, self.w * 0.72, y, **S.anim(t, p["right_start"], "rise", 0.4))

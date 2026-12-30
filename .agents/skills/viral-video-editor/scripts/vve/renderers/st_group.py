"""Documentary storytelling: st-02 … st-08 (st-01 shares dc-05's marker list)."""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter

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
    """Satellite-style map: dark sea, dim neighbouring land, the country in pale sand with an orange
    border glow, a caption and a "#1 ITALY" tag (reference: Map Spotlight)."""

    def setup(self):
        c, p = self.c, self.p
        self.place = str(c.content.get("place", "Italy"))
        self.label = str(c.content.get("label", "")).upper()
        v = c.content.get("value", 1)
        self.rank = ("#" + str(int(v))) if isinstance(v, (int, float)) else str(v)
        self.f = geo.find(self.place)
        self.tag = self.sprite(f"{self.rank}  {self.place.upper()}", self.font(self.h * p.get("tag_size", 0.05), "Inter", "bold"), self.pal("text"), tracking=0.04)
        self.cap = self.sprite(self.label, self.font(self.h * p.get("cap_size", 0.024), "Inter", "semibold"), self.pal("text"), tracking=0.14) if self.label else None
        self.nb = geo.neighbours(self.f) if self.f else []

    def _polys(self, fn, f):
        return [[fn(*pt) for pt in r] for r in geo.rings(f)]

    def draw(self, t, img):
        p = self.p
        sea = self.pal("sea")
        G.over(img, SH.gradient(self.w, self.h, tuple(int(v * 0.7) for v in sea), tuple(min(255, int(v * 1.15)) for v in sea)))
        G.over(img, SH.noise(self.w, self.h, 18, seed=5))
        if self.f:
            fn = geo.projector(geo.rings(self.f), self.w, self.h, p.get("map_pad", 0.22))
            ctx = G.canvas(self.w, self.h); cd = ImageDraw.Draw(ctx)
            for f in self.nb:
                for poly in self._polys(fn, f):
                    if len(poly) > 2:
                        cd.polygon(poly, fill=self.pal("neighbour") + (255,))
            G.over(img, ctx.filter(ImageFilter.GaussianBlur(self.w * 0.0015)))
            polys = self._polys(fn, self.f)
        else:
            polys = [[(self.w * (0.5 + 0.3 * math.cos(a)), self.h * (0.5 + 0.3 * math.sin(a))) for a in [i / 40 * 6.283 for i in range(40)]]]
        shape = G.canvas(self.w, self.h); sd = ImageDraw.Draw(shape)
        for poly in polys:
            if len(poly) > 2:
                sd.polygon(poly, fill=(255, 255, 255, 255))
        k = E.out_cubic(E.progress(t, 0.1, 0.1 + p["glow_dur"]))
        alpha = shape.getchannel("A")
        if k > 0:
            halo = alpha.filter(ImageFilter.GaussianBlur(self.w * 0.014)).point(lambda v: int(v * 0.95 * k))
            glow = G.canvas(self.w, self.h)
            G.over(glow, SH.gradient(self.w, self.h, tuple(min(255, v + 40) for v in self.pal("glow")), self.pal("glow")))
            glow.putalpha(halo)
            G.over(img, glow)
        fill = G.canvas(self.w, self.h); G.over(fill, SH.gradient(self.w, self.h, tuple(min(255, v + 14) for v in self.pal("land")), self.pal("land")))
        G.over(img, Image.composite(fill, G.canvas(self.w, self.h), alpha.point(lambda v: int(v * 0.97 * E.progress(t, 0.5, 0.5 + p["glow_dur"] * 0.8)))))
        outline = G.canvas(self.w, self.h); od = ImageDraw.Draw(outline)
        for poly in polys:
            if len(poly) > 2:
                od.line(poly + [poly[0]], fill=self.pal("glow") + (int(255 * k),), width=max(2, int(self.w * 0.003)), joint="curve")
        G.over(img, outline)
        t1 = 0.2 + p["glow_dur"] * 0.6
        a = S.anim(t, t1, "slide_r", 0.5, dist=self.w * 0.08)
        if a.get("alpha", 1) > 0:
            bx, by = self.w * 0.08, self.h * 0.4
            G.over(img, SH.rect([0, 0, self.tag.w + self.h * 0.04, self.tag.h + self.h * 0.03], self.pal("tag_bg") + (int(215 * a.get("alpha", 1)),), self.h * 0.01), (int(bx - self.h * 0.02 + a.get("dx", 0)), int(by - self.tag.h * 0.62)))
            S.place(img, _left(self.tag), bx + a.get("dx", 0), by + a.get("dy", 0), alpha=a.get("alpha", 1))
            if self.cap:
                S.place(img, _left(self.cap), bx, by - self.h * 0.075, alpha=a.get("alpha", 1))

@register("st04_timeline_marker")
class TimelineMarker(Gfx):
    """Numbered white chevrons in a row over a blurred tint; step labels alternate above / below with a
    tiny description (reference: Arrow Timeline)."""

    def setup(self):
        c, p = self.c, self.p
        self.steps = c.content["steps"]
        self.chev_h = p["chevron_h"] * self.h
        self.chev_w = self.chev_h * 1.9
        self.pitch = self.chev_w * 0.86
        self.nums = [self.sprite(str(s.get("sub") or f"{i + 1:02d}"), self.font(self.chev_h * 0.4, "Inter", "bold"), self.pal("number")) for i, s in enumerate(self.steps)]
        self.labels = [self.sprite(str(s["label"]), self.font(self.h * p["font_start"], "Inter", "semibold"), self.pal("label")) for s in self.steps]
        self.subs = [self.sprite(str(s.get("desc", "")), self.font(self.h * p.get("desc_size", 0.014), "Inter", "regular"), self.pal("label")) for s in self.steps]

    def draw(self, t, img):
        p = self.p
        tint = G.canvas(self.w, self.h)
        G.over(tint, SH.gradient(self.w, self.h, self.pal("background"), tuple(min(255, v + 30) for v in self.pal("background"))))
        tint.putalpha(tint.getchannel("A").point(lambda v: int(v * 0.6)))
        G.over(img, tint)
        n = len(self.steps)
        total_w = (n - 1) * self.pitch + self.chev_w
        x = self.w / 2 - total_w / 2
        y = self.h * 0.56
        for i in range(n):
            a = S.anim(t, 0.2 + i * p["stagger"], "slide_r", p["slide"], dist=self.w * 0.25)
            if a.get("alpha", 1) > 0:
                G.over(img, SH.chevron(int(self.chev_w), int(self.chev_h), self.pal("chevron") + (int(255 * a.get("alpha", 1)),)), (int(x + a.get("dx", 0)), int(y - self.chev_h / 2)))
                self.put(img, self.nums[i], x + self.chev_w * 0.45 + a.get("dx", 0), y, alpha=a.get("alpha", 1))
            lab = S.anim(t, 0.2 + i * p["stagger"] + 0.25, "fade", 0.4)
            if lab.get("alpha", 1) > 0:
                cx = x + self.chev_w * 0.45
                above = i % 2 == 1
                lh = self.labels[i].h * 0.75
                yl = y - self.chev_h * 0.75 - lh * 1.2 if above else y + self.chev_h * 0.75 + lh * 0.9
                self.put(img, self.labels[i], cx, yl, **lab)
                if self.subs[i].w > 4:
                    self.put(img, self.subs[i], cx, yl + (lh * 1.1 if above else lh * 1.15), **lab)
            x += self.pitch

@register("st05_source_card")
class SourceCard(Gfx):
    """Frosted side card: bold title, then the items type on one after another (reference: Frosted List Card)."""

    def video_filters(self):
        return ["gblur=sigma=18", "eq=brightness=-0.05"]

    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", "")).upper()
        self.items = [str(i["label"]) for i in c.content["items"]]
        self.pw, self.ph = p["panel_w"] * self.w, p["panel_h"] * self.h
        self.ts = self.sprite(self.title, self.font(self.h * p["font_start"], "Inter", "bold"), self.pal("text"))
        self.fnt = self.font(self.h * p["item_size"], "Inter", "regular")
        self.is_ = [self.sprite(s, self.fnt, self.pal("text")) for s in self.items]
        self.cps = p.get("cps", 28)

    def draw(self, t, img):
        p = self.p
        a = S.anim(t, 0.1, "slide_r", 0.5, dist=self.w * 0.3)
        if a.get("alpha", 1) <= 0:
            return
        x0, y0 = self.w * p["panel_x"] - self.pw / 2, self.h * p["panel_y"]
        G.over(img, SH.rect([0, 0, self.pw, self.ph], self.pal("panel") + (int(235 * a.get("alpha", 1)),), self.px(0.02)), (int(x0 + a.get("dx", 0)), int(y0)))
        S.place(img, self.ts, x0 + self.pw / 2 + a.get("dx", 0), y0 + self.ph * 0.16, alpha=a.get("alpha", 1))
        y = y0 + self.ph * 0.3
        clock = 0.6
        for i, sp in enumerate(self.is_):
            full = self.items[i]
            n = int(max(0, min(len(full), (t - clock) * self.cps)))
            if n > 0:
                part = self.sprite(full[:n], self.fnt, self.pal("text"))
                S.place(img, _left(part), x0 + self.pw * 0.22 + a.get("dx", 0), y, alpha=a.get("alpha", 1))
                if n < len(full) and int(t * 2.5) % 2 == 0:
                    ImageDraw.Draw(img).rectangle([x0 + self.pw * 0.22 + part.w + 2, y - self.fnt.size * 0.7, x0 + self.pw * 0.22 + part.w + 3, y + self.fnt.size * 0.2], fill=(90, 90, 90, 255))
            clock += len(full) / self.cps + p["stagger"]
            y += self.h * p["item_size"] * 2.0

@register("st06_reveal_list")
class RevealList(Gfx):
    """Newspaper-style list: condensed uppercase headline centred on top, numbered bold rows revealed by a
    black bar wiping right (reference: Who Gets Rich Off the Poor)."""

    def setup(self):
        c, p = self.c, self.p
        self.title = str(c.content.get("title", "")).upper()
        self.items = [str(it["label"]).upper() for it in c.content["items"]]
        tf, self.tsize, self.tlines = self.fit_block(self.title, self.typo["family"], self.typo["weight"], p.get("title_w", 0.6) * self.w, int(p.get("title_lines", 2)))
        self.ts = [self.sprite(l, tf, self.pal("text")) for l in self.tlines]
        fnt, self.size = self.fit_font(max(self.items, key=len), p["font_start"], 0.84 * self.w, 0.02, "Poppins", "extrabold")
        self.fnt = fnt
        n = len(self.items)
        th = sum(sp.h * 1.15 for sp in self.ts)
        y0 = self.h * 0.16 + th + self.h * 0.02
        self.lh = min(self.h * p.get("row_h", 0.12), (self.h * 0.93 - y0) / max(1, n))
        self.size = min(self.size, self.lh * 0.8)
        fnt = self.font(self.size, "Poppins", "extrabold")
        self.rows = [(self.sprite(f"{i + 1}.", self.font(self.size * 0.6, "Inter", "semibold"), self.pal("text")), self.sprite(s, fnt, self.pal("text"))) for i, s in enumerate(self.items)]

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        x0 = self.w * 0.05
        y = self.h * 0.16
        for sp in self.ts:
            self.put(img, sp, self.w / 2, y, **S.anim(t, 0.0, "fade", 0.4))
            y += self.tsize * 1.15
        y += self.h * 0.02
        for i, (num, rest) in enumerate(self.rows):
            k = E.out_cubic(E.progress(t, 0.5 + i * p["stagger"], 0.5 + i * p["stagger"] + p["reveal_dur"]))
            if k > 0:
                w = num.w + rest.w + self.size * 0.3
                S.place(img, _left(num), x0, y)
                S.place(img, _left(rest), x0 + num.w + self.size * 0.3, y)
                bw = w * (1 - k)
                if bw > 1:
                    G.over(img, SH.rect([0, 0, bw, self.size * 1.15], self.pal("bar") + (255,), 0), (int(x0 + w * k), int(y - self.size * 0.82)))
            y += self.lh

@register("st07_clipping_scan")
class ClippingScan(Gfx):
    """A newspaper clipping card (slightly tilted) zooms in; a red hand-drawn ellipse rings the highlighted
    line and a red arrow points at it from the margin (reference: Marker Callouts)."""

    def setup(self):
        c, p = self.c, self.p
        self.head = str(c.content.get("headline", ""))
        self.body = str(c.content.get("body", ""))
        self.hl = str(c.content.get("highlight", ""))
        self.cw, self.ch = p.get("card_w", 0.5) * self.w, p.get("card_h", 0.8) * self.h
        self.pad = self.cw * 0.07
        self.hf, self.hs, self.hlines = self.fit_block(self.head, "Source Serif 4", "bold", self.cw - 2 * self.pad, 3)
        colw = (self.cw - 2 * self.pad - self.px(0.015)) / 2
        self.colw = colw
        self.bf = self.font(self.h * p.get("body_size", 0.016), "Source Serif 4", "regular")
        self.blines = self.wrapped(self.body, self.bf, colw)
        n = len(self.blines)
        self.cols = (self.blines[:(n + 1) // 2], self.blines[(n + 1) // 2:])
        self.paper = newspaper(int(self.w * 1.3), int(self.h * 1.3), self.pal("background")).convert("L").convert("RGB")
        self.hl_col, self.hl_row = self._find()

    def _find(self):
        for ci, col in enumerate(self.cols):
            for ri, line in enumerate(col):
                if self.hl and self.hl in line:
                    return ci, ri
        return (1, 0) if self.cols[1] else (0, 0)

    def _card(self):
        card = G.canvas(int(self.cw), int(self.ch))
        G.over(card, G.rounded_box([0, 0, self.cw - 1, self.ch - 1], 0, fill=(248, 245, 238, 255), ss=1))
        d = ImageDraw.Draw(card)
        d.rectangle([self.pad * 0.5, self.pad * 0.5, self.cw - self.pad * 0.5, self.ch - self.pad * 0.5], outline=(60, 50, 40, 255), width=max(2, int(self.cw * 0.002)))
        y = self.pad
        for line in self.hlines:
            S.place(card, _left(self.sprite(line, self.hf, self.pal("text"))), self.pad, y)
            SH.strikethrough(card, self.pad, self.pad + T.width(self.hf, line), y + self.hs * 0.08, self.pal("mark") + (255,), max(2, int(self.hs * 0.03)), 1.0)
            y += self.hs * 1.15
        y += self.hs * 0.5
        for ci, col in enumerate(self.cols):
            yy = y
            x = self.pad + ci * (self.colw + self.px(0.015))
            for line in col:
                S.place(card, _left(self.sprite(line, self.bf, self.pal("text"))), x, yy)
                yy += self.bf.size * 1.25
        return card

    def draw(self, t, img):
        p = self.p
        z = 1.0 + p["zoom"] * E.in_out_quad(E.progress(t, 0.0, self.dur))
        bg = self.paper.resize((int(self.paper.width / z), int(self.paper.height / z)), Image.BILINEAR)
        G.over(img, bg.convert("RGBA"), (int((self.w - bg.width) / 2), int((self.h - bg.height) / 2)))
        card = self._card().rotate(-1.2, resample=Image.BICUBIC, expand=True)
        a = S.anim(t, 0.1, "zoom", 0.5, from_scale=1.12)
        cw, ch = card.width * z * a.get("scale", 1.0), card.height * z * a.get("scale", 1.0)
        card = card.resize((int(cw), int(ch)), Image.BILINEAR)
        if a.get("alpha", 1) < 1:
            card.putalpha(card.getchannel("A").point(lambda v: int(v * a.get("alpha", 1))))
        cx, cy = self.w / 2, self.h * 0.5
        G.over(img, card, (int(cx - cw / 2), int(cy - ch / 2)))
        ka = E.progress(t, p["arrow_start"], p["arrow_start"] + 0.5)
        kc = E.progress(t, p["circle_start"], p["circle_start"] + p["circle_dur"])
        if ka <= 0 and kc <= 0:
            return
        # geometry of the highlighted line on the (rotated + scaled) card
        col_x = self.pad + self.hl_col * (self.colw + self.px(0.015))
        y0 = self.pad + len(self.hlines) * self.hs * 1.15 + self.hs * 0.5
        line_y = y0 + self.hl_row * self.bf.size * 1.25 + self.bf.size * 0.35
        line_w = T.width(self.bf, self.cols[self.hl_col][self.hl_row])
        k = z * a.get("scale", 1.0)
        ox, oy = cx - cw / 2, cy - ch / 2
        ang = math.radians(-1.2)
        def mp(x, y):
            x, y = (x - self.cw / 2) * k, (y - self.ch / 2) * k
            x, y = x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang)
            return cx + x, cy + y
        x0, yy = mp(col_x, line_y)
        x1, _ = mp(col_x + line_w + self.bf.size * 0.3, line_y)
        ry = self.bf.size * 0.75 * k
        if kc > 0:
            SH.hand_ellipse(img, (x0 + x1) / 2, yy - ry * 0.35, (x1 - x0) / 2 + self.bf.size * 0.2, ry, self.pal("mark") + (255,), max(3, int(self.bf.size * 0.12 * k)), kc, seed=3)
        if ka > 0:
            sx, sy = mp(self.pad * 0.3, line_y - self.bf.size * 3.2)
            SH.arrow(img, (sx, sy), (x0 + self.bf.size * 0.4, yy - ry * 0.6), self.pal("mark") + (255,), max(3, int(self.bf.size * 0.12 * k)), self.bf.size * 0.6 * k, ka, 0.3)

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

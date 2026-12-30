"""Transitions tr-01 … tr-08: short overlays placed across a cut (clip start ≈ cut − duration/2).

tr-09 … tr-11 are the Creator Edit Kit's white overlays (kit/05 Transitions), screen-blended:
the kit MP4s are pure white on black, so Screen ≡ compositing white with the video's luminance
as alpha — decoded once in setup() and drawn as the graphics layer.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw

from .. import easing as E, graphics as G, kit as KIT, shapes as SH, sprites as S
from .base import register
from .gfx import Gfx
from .dc_group import _left


@register("tr01_accent_wipe")
class AccentWipe(Gfx):
    def draw(self, t, img):
        p = self.p
        k = E.in_out_cubic(E.progress(t, 0.0, p["wipe_dur"]))
        bw = self.w * p["band_w"]
        x = E.mix(-bw, self.w, k)
        G.over(img, SH.rect([0, 0, bw, self.h], self.pal("background") + (255,), 0), (int(x), 0))
        G.over(img, SH.rect([0, 0, bw * 0.08, self.h], self.pal("accent") + (255,), 0), (int(x + bw * 0.46), 0))


@register("tr02_split_slide")
class SplitSlide(Gfx):
    def draw(self, t, img):
        p = self.p
        half = self.dur / 2
        close = E.out_cubic(E.progress(t, 0.0, half * 0.8))
        open_ = E.in_quad(E.progress(t, half, half + p["split_dur"]))
        cover = close * (1 - open_)
        gap = (0.02 + p["gap"] * (1 - cover)) * self.w
        if cover > 0.01:
            G.over(img, SH.rect([0, 0, self.w / 2 - gap, self.h], self.pal("background") + (int(255 * min(1, cover * 3)),)), (0, 0))
            G.over(img, SH.rect([0, 0, self.w / 2 - gap, self.h], self.pal("background") + (int(255 * min(1, cover * 3)),)), (int(self.w / 2 + gap), 0))
            G.over(img, SH.rect([0, 0, self.px(0.006), self.h], self.pal("accent") + (int(255 * min(1, cover * 3)),)), (int(self.w / 2 - gap - self.px(0.006)), 0))
            G.over(img, SH.rect([0, 0, self.px(0.006), self.h], self.pal("accent") + (int(255 * min(1, cover * 3)),)), (int(self.w / 2 + gap), 0))


@register("tr03_paper_tear")
class PaperTear(Gfx):
    def setup(self):
        self.paper = G.paper_texture(self.w, int(self.h * 1.05), 21, self.pal("background"), tuple(min(255, v - 25) for v in self.pal("background")), 1200).convert("RGBA")
        rnd = random.Random(1)
        self.jag = [rnd.uniform(0.9, 1.0) for _ in range(24)]

    def draw(self, t, img):
        p = self.p
        k = E.in_out_cubic(E.progress(t, 0.0, p["tear_dur"]))
        y0 = int(-self.h * k)
        layer = G.canvas(self.w, int(self.h * 1.05) + 2)
        G.over(layer, self.paper)
        d = ImageDraw.Draw(layer)
        pts = [(i * self.w / 23, layer.height * self.jag[i]) for i in range(24)] + [(self.w, layer.height + 2), (0, layer.height + 2)]
        d.polygon(pts, fill=(0, 0, 0, 0))
        G.over(img, layer, (0, y0))


@register("tr04_flap_flip")
class FlapFlip(Gfx):
    def draw(self, t, img):
        p = self.p
        n = int(p["rows"])
        rh = self.h / n
        for i in range(n):
            k = E.in_quad(E.progress(t, 0.05 + i * 0.06, 0.05 + i * 0.06 + p["flip_dur"]))
            h = rh * (1 - k)
            if h > 0.5:
                G.over(img, SH.rect([0, 0, self.w, h], self.pal("panel") + (255,), 0), (0, int(i * rh + (rh - h) / 2)))
                G.over(img, SH.rect([0, 0, self.w, max(1, h * 0.04)], (0, 0, 0, 255), 0), (0, int(i * rh + rh / 2)))


@register("tr05_glitch_cut")
class GlitchCut(Gfx):
    def setup(self):
        self.rnd = random.Random(5)

    def draw(self, t, img):
        p = self.p
        g = E.progress(t, 0.0, p["glitch_dur"])
        if g >= 1:
            return
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        for _ in range(int(p["slices"])):
            y = self.rnd.uniform(0, self.h)
            h = self.rnd.uniform(self.h * 0.01, self.h * 0.08)
            col = [(255, 59, 92), (52, 211, 230), (255, 255, 255)][self.rnd.randint(0, 2)]
            dr.rectangle([self.rnd.uniform(-0.2, 0.4) * self.w, y, self.w * self.rnd.uniform(0.6, 1.2), y + h], fill=col + (int(160 * (1 - g)),))
        G.over(img, d)


@register("tr06_zoom_through")
class ZoomThrough(Gfx):
    def setup(self):
        rnd = random.Random(7)
        self.rays = [(rnd.uniform(0, 6.283), rnd.uniform(0.2, 0.5), rnd.uniform(0.6, 1.0)) for _ in range(36)]

    def draw(self, t, img):
        p = self.p
        k = E.in_out_quad(E.progress(t, 0.0, p["zoom_dur"]))
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        cx, cy = self.w / 2, self.h / 2
        for ang, r0, r1 in self.rays:
            r_in = E.mix(self.w * 0.08, self.w * 1.2 * r1, k)
            r_out = E.mix(self.w * 0.08, self.w * 1.2 * r1, k) + self.w * 0.35 * (1 - k) + 10
            a = int(200 * math.sin(k * math.pi) * r0)
            if a <= 2:
                continue
            dr.line([(cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in), (cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out)], fill=(255, 255, 255, a), width=max(2, int(self.w * 0.006)))
        G.over(img, d)
        G.over(img, SH.radial_glow(self.w, self.h, (cx, cy), self.w * 0.5, (255, 255, 255), 0.9 * math.sin(k * math.pi)))


@register("tr07_whip_pan")
class WhipPan(Gfx):
    def video_filters(self):
        return ["avgblur=sizeX=24:sizeY=0"]

    def draw(self, t, img):
        p = self.p
        k = math.sin(E.progress(t, 0.0, p["pan_dur"]) * math.pi)
        d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
        rnd = random.Random(int(t * 30))
        for _ in range(12):
            y = rnd.uniform(0, self.h)
            x = rnd.uniform(0, self.w)
            dr.line([(x, y), (x + self.w * rnd.uniform(0.2, 0.6), y)], fill=(255, 255, 255, int(90 * k)), width=max(1, int(self.h * 0.003)))
        G.over(img, d)


@register("tr08_light_streak")
class LightStreak(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.name = str(c.content.get("name", ""))
        fnt, self.size = self.fit_font(self.name, 0.07, 0.6 * self.w, 0.03, "Inter", "semibold")
        self.word = self.sprite(self.name, fnt, self.pal("text"))
        self.icon_r = self.px(p["icon_r"])

    def draw(self, t, img):
        p = self.p
        bg = G.rounded_box([0, 0, self.w - 1, self.h - 1], 0, fill=(0, 0, 0, int(255 * (1 - E.out_cubic(E.progress(t, 0.0, 0.4))))), ss=1)
        G.over(img, bg)
        cx, cy = self.w / 2, self.h / 2
        k = E.out_cubic(E.progress(t, 0.0, p["streak_dur"]))
        for sgn in (-1, 1):
            x0, y0 = cx + sgn * self.w * 0.6, cy + self.h * 0.35
            pts = []
            for i in range(31):
                u = i / 30 * k
                pts.append((E.mix(x0, cx, u), E.mix(y0, cy, u) - math.sin(u * math.pi) * self.h * 0.25))
            if k > 0:
                SH.line_at(img, pts, self.pal("streak") + (int(230 * (1 - E.progress(t, p["streak_dur"], p["streak_dur"] + 0.3))),), max(3, int(self.w * 0.006)))
        g = E.out_cubic(E.progress(t, p["glow_start"], p["glow_start"] + 0.4))
        if g > 0:
            G.over(img, SH.radial_glow(self.w, self.h, (cx - self.word.w / 2 - self.icon_r * 1.2, cy), self.icon_r * 3.5, self.pal("glow"), 0.9 * g))
            G.over(img, SH.circle(int(self.icon_r * 2), self.pal("icon") + (int(255 * g),), ss=3), (int(cx - self.word.w / 2 - self.icon_r * 2.2), int(cy - self.icon_r)))
            d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
            ax, ay, r = cx - self.word.w / 2 - self.icon_r * 1.2, cy, self.icon_r * 0.55
            for i in range(8):
                a = i / 8 * math.pi * 2
                dr.line([(ax, ay), (ax + math.cos(a) * r, ay + math.sin(a) * r)], fill=(255, 255, 255, int(255 * g)), width=max(3, int(self.icon_r * 0.3)))
            G.over(img, d)
        self.put(img, self.word, cx + self.icon_r * 0.4, cy, **S.anim(t, p["text_start"], "slide_r", 0.5, dist=self.w * 0.15))


class WhiteOverlay(Gfx):
    """Base for the kit's white overlays (screen blend = white with the video's luminance as alpha)."""

    DEFAULT = "flash-quick"
    KEY = "overlay"
    CHOICES = {}

    def setup(self):
        name = self.DEFAULT
        if self.CHOICES:
            want = str(self.c.content.get(self.KEY, self.DEFAULT)).lower()
            name = self.CHOICES.get(want, self.DEFAULT)
        self.frames = KIT.decode_overlay(name, self.w, self.h)
        self.strength = float(self.p.get("strength", 1.0))

    def draw(self, t, img):
        i = int(round(t * 30))
        if i >= len(self.frames):
            return
        white = self.frames[i].point(lambda v: min(255, int(v * self.strength)))
        G.over(img, Image.merge("RGBA", (white, white, white, white)))


@register("tr09_white_flash")
class WhiteFlash(WhiteOverlay):
    """The kit's white flash on a hard cut — quick (0.5 s) or soft (1 s)."""
    DEFAULT = "flash-quick"
    CHOICES = {"flash-quick": "flash-quick", "quick": "flash-quick", "flash-soft": "flash-soft", "soft": "flash-soft"}


@register("tr10_white_sheet")
class WhiteSheet(WhiteOverlay):
    """The kit's white sheet passing up / down / left / right across the cut."""
    DEFAULT = "up"
    KEY = "direction"
    CHOICES = {"up": "sheet-up", "down": "sheet-down", "left": "sheet-left", "right": "sheet-right"}


@register("tr11_white_dip")
class WhiteDip(WhiteOverlay):
    """The kit's held white moments: a 1.5 s white dip or the sheet rise + hold for full-screen graphics."""
    DEFAULT = "dip-hold"
    CHOICES = {"dip-hold": "dip-hold", "dip": "dip-hold", "rise-hold": "sheet-rise-hold", "rise": "sheet-rise-hold"}


@register("tr12_before_after_wipe")
class BeforeAfterWipe(Gfx):
    """The Edit Kit Construction before/after slider: an off-white panel with a safety-yellow
    handle and a hazard-stripe leading edge sweeps across the cut, BEFORE / AFTER labels riding
    on either side of the handle."""

    def setup(self):
        self.before = str(self.c.content.get("before", "BEFORE")).upper()[:12]
        self.after = str(self.c.content.get("after", "AFTER")).upper()[:12]
        self.f_before = self.sprite(self.before, self.font(self.px(0.022), "Anton", "regular"), self.pal("label_ink"))
        self.f_after = self.sprite(self.after, self.font(self.px(0.022), "Anton", "regular"), self.pal("label_ink"))

    def draw(self, t, img):
        p = self.p
        k = E.in_out_cubic(E.progress(t, 0, self.dur))
        if k >= 1:
            return
        pw = self.w * p["panel_w"]
        x0 = E.mix(-pw, self.w, k)            # panel left edge sweeps across the frame
        hx = x0 + pw                            # the handle rides the leading edge
        # panel
        G.over(img, SH.rect([0, 0, pw, self.h], self.pal("panel") + (int(255 * p["panel_alpha"]),), 0), (int(x0), 0))
        # hazard-stripe band on the leading edge (diagonal yellow stripes, drawn inside the band)
        band = pw * p["stripe_band"]
        dr = ImageDraw.Draw(img)
        step = self.h * p["stripe_step"]
        for y in range(-int(step), self.h + int(step), int(step)):
            dr.polygon([(hx - band, y), (hx, y + band), (hx, y + band + step * 0.55), (hx - band, y - step * 0.45)],
                       fill=self.pal("hazard") + (255,))
        # yellow handle bar + knob
        hw = self.w * p["handle_w"]
        G.over(img, SH.rect([0, 0, hw, self.h], self.pal("handle") + (255,), 0), (int(hx - hw), 0))
        r = self.h * p["knob_r"]
        G.over(img, SH.circle(int(r * 2), self.pal("knob") + (255,), ss=3), (int(hx - hw - r), int(self.h / 2 - r)))
        # labels: BEFORE on the covered side, AFTER ahead of the handle
        a = int(255 * min(1, E.progress(t, 0.02, 0.12) * 2))
        self.put(img, self.f_before, hx - hw * 0.5 - pw * 0.16, self.h * 0.5, alpha=a / 255.0)
        self.put(img, self.f_after, hx - hw * 0.5 + pw * 0.16, self.h * 0.5, alpha=a / 255.0)

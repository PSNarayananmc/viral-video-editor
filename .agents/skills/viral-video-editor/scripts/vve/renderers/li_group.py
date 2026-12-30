"""Long-form intros li-01 … li-06 — rebuilt from the owner's Alight Motion preset pack
(third-party/alight-motion-pack; specs in docs/research/amxml_measurements.json).

These are 1920x1080 / 60 fps intro patterns: cinematic bars, swinging words, split entry, elastic
spin, impact shake and per-character rise. The AM look language — gradient fills, double long
shadows at two angles, deep glow — is shared by `amlook` and reused by dc-11 (AM subtitles).
OFL stand-in fonts replace the pack's imported fonts (Burbank→Anton, comic faces→Poppins ExtraBold).
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageFilter

from .. import easing as E, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from .dc_group import _left
from . import amlook as AM


def _parts(c, p):
    """Words of the content with their fonts sized to the pack's proportions."""
    words = [w for w in str(c.content.get("text", "")).split("|") if w] or ["WELCOME"]
    return words


@register("li01_cinematic_bars")
class CinematicBars(Gfx):
    """Two translucent bars sweep in, a blue gradient headline slides in per character with white and
    navy long shadows and a warm glow; the text scales out and the bars leave (Cinematic Animation)."""

    def setup(self):
        c, p = self.c, self.p
        self.text = str(c.content.get("text", "CINEMATIC")).upper()
        fnt, self.size = self.fit_width(self.text, "Anton", "regular", p["text_w"] * self.w, 0.04)
        self.spr = AM.gradient_text(self, self.text, fnt, self.pal("grad_top", "#007FFF"), self.pal("grad_bottom", "#008DFF"))
        self.bar_h = p["bar_h"] * self.h

    def draw(self, t, img):
        p = self.p
        dur = self.dur
        # bars: in with a strong out-ease, out at the end
        ein = E.am_ease("cubicBezier 0.0 0.0 0.0 1.0")
        eout = E.am_ease("cubicBezier 0.77 0.46 0.39 0.82")
        k_in = ein(min(1.0, t / (dur * p["bar_in"])))
        k_out = 1 - eout(E.progress(t, dur * p["bar_out"], dur))
        bar = (0, 0, 0, int(255 * 0.5))
        G.over(img, G.rounded_box([0, -self.bar_h + (self.bar_h * 1.2) * k_in * k_out, self.w, self.bar_h], 0, fill=bar, ss=1))
        G.over(img, G.rounded_box([0, self.h - (self.bar_h * 1.2) * k_in * k_out, self.w, self.h], 0, fill=bar, ss=1))
        # headline: characters slide in from the right, then the block scales out
        slide = E.am_ease("cubicBezier 0.0 0.0 0.34244287 1.0")
        chars = AM.char_sprites(self, self.text, self.font(self.size, "Anton", "regular"))
        x0 = self.w / 2 - sum(sp.w for sp, _ in chars) / 2
        scale_out = E.mix(1.0, 0.0, eout(E.progress(t, dur * p["text_out"], dur * p["text_out"] + 0.3)))
        cx = self.w / 2
        for i, (sp, adv) in enumerate(chars):
            k = slide(E.progress(t, i * p["stagger"], i * p["stagger"] + p["slide_dur"]))
            dx = (1 - k) * self.w * p["slide_dist"]
            x = x0 + adv
            AM.draw(img, sp, x + dx, self.h * 0.5, glow=(self.pal("glow_rgb", "#FAE965"), p["glow"]),
                    shadows=((p["shadow_up"], (255, 255, 255), self.w * 0.005, 1.0),
                             (p["shadow_dn"], (0, 50, 67), self.w * 0.015, 1.0)),
                    scale=scale_out, alpha=min(1.0, k * 2))
        _ = cx


@register("li02_swing_words")
class SwingWords(Gfx):
    """Up to three words swing in one after another — rotation ~80° settling elastic, sliding in from
    below, the last word also scaling up; white long shadow at 223°, red glow (Intro Smooth)."""

    def setup(self):
        c, p = self.c, self.p
        self.words = str(c.content.get("text", "SO HEY|GUYS|WELCOME")).upper().split("|")
        self.words = [w for w in self.words if w] or ["WELCOME"]
        sizes = [0.16, 0.22, 0.30]  # pack: later words read larger
        self.spr = []
        for w, s in zip(self.words, sizes):
            fnt, size = self.fit_width(w, "Anton", "regular", min(s * self.w, self.w * 0.9), 0.05)
            self.spr.append(self.sprite(w, fnt, self.pal("text")))

    def draw(self, t, img):
        p = self.p
        n = len(self.spr)
        row_h = self.h * 0.2
        y0 = self.h * 0.32
        for i, sp in enumerate(self.spr):
            t0 = p["stagger"] * i
            k = E.am_ease("cubicBezier 0.0 0.0 0.0 1.0")(E.progress(t, t0, t0 + p["enter"]))
            if k <= 0:
                continue
            rot = E.mix(p["rot0"], 0, E.am_ease("elastic 0.5 1.0 0.0 0.24")(E.progress(t, t0, t0 + p["enter"] * 1.6)))
            y = y0 + i * row_h
            pop = 1.0 if i < n - 1 else E.am_ease("cubicBezier 0.64 0.54 0.34 0.75")(E.progress(t, t0, t0 + p["enter"]))
            AM.draw(img, sp, self.w / 2, y, dy=(1 - k) * self.h * 0.5, rot=rot,
                    alpha=min(1.0, k * 2), scale=0.2 + 0.8 * (pop if i == n - 1 else 1.0),
                    glow=(self.pal("glow_rgb", "#AA0000"), p["glow"]),
                    shadows=((223.0, (255, 255, 255), self.w * 0.008, 1.0),))


@register("li03_split_entry")
class SplitEntry(Gfx):
    """Line one drops from the top, line two rises from the bottom, both rocking into place, then they
    fly out sideways; gradient fill and a long white shadow (Intro Text Animation 1)."""

    def setup(self):
        c, p = self.c, self.p
        lines = str(c.content.get("text", "HELLO|Guys")).split("|")
        self.lines = [l for l in lines if l] or ["HELLO"]
        self.spr = []
        for l in self.lines[:2]:
            fnt, self.size = self.fit_width(l.upper(), "Poppins", "extrabold", p["text_w"] * self.w, 0.05)
            self.spr.append(AM.gradient_text(self, l.upper(), fnt, self.pal("grad_a", "#43FFFF"), self.pal("grad_b", "#00B7FF")))

    def draw(self, t, img):
        p = self.p
        ein = E.am_ease("cubicBezier 0.0 0.51 0.14 1.0")
        eout = E.am_ease("cubicBezier 0.42 0.0 0.58 1.0")
        for i, sp in enumerate(self.spr):
            t0 = i * p["stagger"]
            k = ein(E.progress(t, t0, t0 + p["enter"]))
            out = eout(E.progress(t, p["hold"], p["hold"] + p["exit"]))
            y = self.h * (0.42 + i * 0.18)
            if i == 0:  # from the top, exits left
                dy = (1 - k) * -self.h * 0.8
                dx = -out * self.w * 1.1
                rot = E.mix(-p["rot"], 0, k) * (1 - out)
            else:       # from the bottom, exits right
                dy = (1 - k) * self.h * 0.8
                dx = out * self.w * 1.1
                rot = E.mix(p["rot"], 0, k) * (1 - out)
            AM.draw(img, sp, self.w / 2 + dx, y, dy=dy, rot=rot, alpha=min(1.0, k * 2),
                    shadows=((p["shadow"], (255, 255, 255), self.w * 0.023, 1.0),))


@register("li04_elastic_spin")
class ElasticSpin(Gfx):
    """Two lines spin in from the sides — rotation ±106° and a slide, settling elastic — the second
    line delayed (Intro Text Animation 2)."""

    def setup(self):
        c, p = self.c, self.p
        lines = [l for l in str(c.content.get("text", "WELCOME|BACK")).split("|") if l] or ["WELCOME"]
        self.spr = []
        for l in lines[:2]:
            fnt, self.size = self.fit_width(l.upper(), "Anton", "regular", p["text_w"] * self.w, 0.05)
            self.spr.append(self.sprite(l.upper(), fnt, self.pal("text")))

    def draw(self, t, img):
        p = self.p
        spin = E.am_ease("elastic 0.46760255 1.0 0.0 0.29029405")
        slide = E.am_ease("elastic 0.5 1.0 0.0 0.27647054")
        for i, sp in enumerate(self.spr):
            t0 = i * p["stagger"]
            k = slide(E.progress(t, t0, t0 + p["enter"]))
            if k <= 0:
                continue
            rot = E.mix(p["rot"] * (-1 if i == 0 else 1), 0, spin(E.progress(t, t0, t0 + p["enter"] * 1.4)))
            dx = (1 - k) * (self.w * -0.6 if i == 0 else self.w * 0.6)
            AM.draw(img, sp, self.w / 2 + dx, self.h * (0.42 + i * 0.18), rot=rot, alpha=min(1.0, k * 1.5),
                    glow=(self.pal("glow_rgb", "#AA0000"), p["glow"] * (1.0 if i == 0 else 1.6)),
                    shadows=((225.0, (255, 255, 255), self.w * 0.006, 1.0),))


@register("li05_impact_shake")
class ImpactShake(Gfx):
    """Two lines slam in from left and right, then wobble on impact (shake + swing in the pack), a long
    white shadow and a red glow; the second line follows (Intro Text Animation 3)."""

    def setup(self):
        c, p = self.c, self.p
        lines = [l for l in str(c.content.get("text", "YOUR|TEXT")).split("|") if l] or ["YOUR", "TEXT"]
        self.spr = []
        for l in lines[:2]:
            fnt, self.size = self.fit_width(l.upper(), "Poppins", "extrabold", p["text_w"] * self.w, 0.05)
            self.spr.append(self.sprite(l.upper(), fnt, self.pal("text")))
        self.rnd = random.Random(3)

    def draw(self, t, img):
        p = self.p
        slam = E.am_ease("cubicBezier 0.106666654 0.48088235 0.17000002 0.8897059")
        wob = E.am_ease("cubicBezier 0.10666667 0.4213235 0.07666666 0.89411765")
        for i, sp in enumerate(self.spr):
            t0 = i * p["stagger"]
            k = slam(E.progress(t, t0, t0 + p["enter"]))
            if k <= 0:
                continue
            wobble_phase = E.progress(t, t0 + p["enter"], t0 + p["enter"] + p["shake_t"])
            wob_a = (1 - wobble_phase)
            jit = self.rnd.uniform(-1, 1) * p["shake"] * wob_a * (self.w / 1920)
            rot = E.mix(-p["rot"] * (-1 if i else 1), 0, wob(E.progress(t, t0, t0 + p["enter"] * 1.3)))
            rot += self.rnd.uniform(-1, 1) * p["shake"] * 0.5 * wob_a
            dx = (1 - k) * (self.w * 1.0 if i else -self.w * 1.0) + jit
            AM.draw(img, sp, self.w / 2 + dx, self.h * (0.42 + i * 0.18), rot=rot, alpha=min(1.0, k * 2),
                    glow=(self.pal("glow_rgb", "#AA0000"), p["glow"]),
                    shadows=((225.0, (255, 255, 255), self.w * 0.008, 1.0),))


@register("li06_char_rise")
class CharRise(Gfx):
    """Every character rises into place from below with a 60° tilt, a radial cyan gradient, double long
    shadows and a glow (Text Rise Animation)."""

    def setup(self):
        c, p = self.c, self.p
        self.text = str(c.content.get("text", "WHAT'S UP")).upper()
        fnt, self.size = self.fit_width(self.text, "Poppins", "extrabold", p["text_w"] * self.w, 0.05)
        self.spr = AM.gradient_text(self, self.text, fnt, self.pal("grad_a", "#43FFFF"), self.pal("grad_b", "#00B7FF"), radial=True)

    def draw(self, t, img):
        p = self.p
        chars = AM.char_sprites(self, self.text, self.font(self.size, "Poppins", "extrabold"))
        total = sum(sp.w for sp, _ in chars)
        x0 = self.w / 2 - total / 2
        for i, (sp, adv) in enumerate(chars):
            t0 = i * p["stagger"]
            k = E.out_cubic(E.progress(t, t0, t0 + p["enter"]))
            if k <= 0:
                continue
            AM.draw(img, sp, x0 + adv, self.h * 0.5, dy=(1 - k) * p["rise"] * self.h, rot=(1 - k) * p["rot"],
                    alpha=min(1.0, k * 1.6),
                    glow=(self.pal("glow_rgb", "#FAE965"), p["glow"]),
                    shadows=((p["shadow1"], (255, 255, 255), self.w * 0.007, 1.0),
                             (p["shadow2"], (0, 98, 142), self.w * 0.012, 1.0)))

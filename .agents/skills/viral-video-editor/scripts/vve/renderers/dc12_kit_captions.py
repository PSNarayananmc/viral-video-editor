"""dc-12 kit-captions — THE Creator Edit Kit caption look ("use this first").

Rebuilt from the kit's own recipe (kit/03 Fonts & Captions + kit/06 Code/captions):
lowercase Inter Display Black + ONE italic Instrument Serif accent word, tight lines
(line-height .83, letter-spacing −.025em), a per-character entry — slide in from the line's
direction + fade + blur 0.3 em → sharp, 28 frames to settle, 1.8 frames apart, gentle ease
(cubic-bezier .333 0 .35 1) — a soft black gradient under captions on footage, and a soft
blur-fade exit line by line. Word fill is the kit's 4-stop top-to-bottom shade
(#FFFFFF → #F3F3F1 → #DCDCD9 → #CFCFCC; dark variant #09090A → #45454C for light footage).
Text stays inside the kit's safe area x 136–920, y 226–1460 of 1080×1920 (scaled per aspect).

Accent word: `emphasis: true` on the word, `*stars*` around it in the transcript, or picked
automatically (one keyword per caption group). A chunk that starts with a number renders it as
the kit's big numeral (1.62 em). Latin script only — for Hindi use dc-01.
"""
from __future__ import annotations

import re

from PIL import Image, ImageFilter

from .. import captions as C, easing as E, graphics as G, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx

_STRIP = re.compile(r"^[*_]+|[*_]+$|[.,;:!?…]+$")
NUM_RE = re.compile(r"^\d[\d.,%+kKmM]*$")
DEVAN = re.compile(r"[\u0900-\u097F]")

# kit caption-studio motion patterns: per line (dx, dy) in em (dy > 0 = from below)
PAT = [
    [(0.0, 1.13), (-0.48, 0.0), (0.0, -0.46), (0.26, 0.0)],
    [(0.0, 1.23), (-0.61, 0.0), (0.0, 1.06), (0.0, 0.92)],
    [(-0.26, 0.0), (0.0, -0.69), (0.33, 0.0), (0.0, 0.30)],
    [(-0.44, 0.0), (0.0, -0.54), (0.0, -0.34), (0.0, -0.34)],
    [(-0.61, 0.0), (0.0, -0.25), (0.28, 0.0), (0.0, 0.26)],
    [(0.0, -0.74), (0.0, -0.67), (0.0, -0.66), (0.0, -0.66)],
    [(0.0, 0.57), (0.0, 0.71), (0.0, 1.04), (0.0, 0.79)],
]
STOPS = {  # pos -> (light, dark)  — the kit's --ts-shade gradients
    0.00: ((255, 255, 255), (0x09, 0x09, 0x0A)),
    0.30: ((255, 255, 255), (0x09, 0x09, 0x0A)),
    0.50: ((0xF3, 0xF3, 0xF1), (0x16, 0x16, 0x1A)),
    0.72: ((0xDC, 0xDC, 0xD9), (0x34, 0x34, 0x3A)),
    1.00: ((0xCF, 0xCF, 0xCC), (0x45, 0x45, 0x4C)),
}


def _gentle(x: float) -> float:
    """The kit's gentle ease: cubic-bezier(.333, 0, .35, 1)."""
    return E.bezier(x, 0.333, 0.0, 0.35, 1.0)


def _grad_spr(spr: S.Sprite, dark: bool) -> S.Sprite:
    """Fill the sprite's ink with the kit's 4-stop vertical shade, mapped over its own ink box
    (CSS: each character span carries background-clip:text)."""
    im = spr.img
    a = im.getchannel("A")
    bb = a.getbbox() or (0, 0, im.width, im.height)
    top, bot = bb[1], max(bb[3] - 1, bb[1] + 1)
    grad = Image.new("RGB", (1, im.height))
    px = grad.load()
    ks = sorted(STOPS)
    for y in range(im.height):
        f = min(1.0, max(0.0, (y - top) / (bot - top)))
        i = ks[0] if f <= ks[0] else max(k for k in ks if k <= f)
        j = ks[min(ks.index(i) + 1, len(ks) - 1)]
        u = 0.0 if j <= i else (f - i) / (j - i)
        c0, c1 = STOPS[i][1 if dark else 0], STOPS[j][1 if dark else 0]
        px[0, y] = tuple(int(a0 + (b0 - a0) * u) for a0, b0 in zip(c0, c1))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(grad.resize(im.size), (0, 0), a)
    return S.Sprite(out, (spr.ax, spr.ay))


@register("dc12_kit_captions")
class KitCaptions(Gfx):
    def setup(self):
        c, p = self.c, self.p
        words = self.source_words()
        if not words:
            raise ValueError("dc-12 needs timed 'words' in the content file")
        self.words = sorted(words, key=lambda w: float(w["start"]))
        for w in self.words:
            if DEVAN.search(w.get("w", w.get("text", ""))):
                raise ValueError("dc-12 is the kit's Latin caption look; use dc-01 for Hindi text")
        self.dark = str(c.content.get("variant", "light")).lower() == "dark"
        self.align = str(c.content.get("align", "left")).lower()
        self.pattern = PAT[max(0, min(len(PAT), int(c.content.get("pattern", 2))) - 1)]
        self.scrim_on = bool(c.content.get("scrim", not self.dark))
        # safe area (kit: x 136-920, y 226-1460 of 1080x1920) scaled to this frame
        self.sx0, self.sx1 = 136 / 1080 * self.w, 920 / 1080 * self.w
        self.sy0, self.sy1 = 226 / 1920 * self.h, 1460 / 1920 * self.h
        self.safe_w = self.sx1 - self.sx0
        # caption groups (ghost-editor rules) with one accent word each
        self.chunks = [ch for ch in C.paginate(self.words, int(p["chunk_words"]), int(p["chunk_chars"]),
                                              p["chunk_pause"], int(p["soft_break_min"])) if ch]
        for ch in self.chunks:
            for w in ch:
                raw = str(w.get("w", w.get("text", "")))
                w["accent"] = bool(w.get("emphasis")) or (raw.startswith("*") and raw.endswith("*") and len(raw) > 2)
                w["disp"] = _STRIP.sub("", raw).lower()
            if not any(w["accent"] for w in ch):
                k = C.pick_keyword([{"w": _STRIP.sub("", str(w.get("w", w.get("text", ""))))} for w in ch], p["kw_min"])
                if k is not None:
                    ch[k]["accent"] = True
        self._gc: dict = {}
        self._scrim = self._make_scrim()
        self.blocks = [self._layout(ch) for ch in self.chunks]

    def _make_scrim(self):
        """The kit's soft black gradient over footage: bottom 900 px of 1920, alpha 0 -> 0.55."""
        if not self.scrim_on:
            return None
        h = max(2, int(900 / 1920 * self.h))
        col = Image.new("L", (1, h))
        col.putdata([int(255 * self.p["scrim_a"] * (y / (h - 1))) for y in range(h)])
        im = Image.new("RGBA", (self.w, h), (0, 0, 0, 255))
        im.putalpha(col.resize((self.w, h)))
        return im

    def _char_spr(self, ch: str, fnt, role: str):
        """(gradient-filled char sprite, its drop-shadow sprite) — both cached."""
        key = (ch, fnt.size, role, self.dark)
        if key not in self._gc:
            spr = _grad_spr(self.sprite(ch, fnt, (255, 255, 255)), self.dark)
            sh = _tint(spr.img.filter(ImageFilter.GaussianBlur(max(1.0, self.p["shadow_blur_em"] * fnt.size))),
                       int(255 * self.p["shadow_a"])) if not self.dark else None
            self._gc[key] = (spr, S.Sprite(sh, (spr.ax, spr.ay)) if sh is not None else None)
        return self._gc[key]

    def _layout(self, chunk):
        """Lay one caption group out: shrink-and-wrap until the block fits the safe area."""
        p = self.p
        size = p["size_w"] * self.w
        lines = []
        for _ in range(24):
            lines = self._wrap(chunk, size)
            widest = max((ln["w"] for ln in lines), default=0.0)
            if (widest <= self.safe_w and len(lines) <= int(p["max_lines"])
                    and len(lines) * p["line_h"] * size <= self.sy1 - self.sy0):
                break
            size *= max(0.90, min(0.97, self.safe_w / widest if widest > self.safe_w else 0.9))
        return {"lines": lines, "size": size, "w": max((ln["w"] for ln in lines), default=0.0)}

    def _wrap(self, chunk, size):
        """Greedy wrap into lines of positioned characters (kit type scale: serif accent, big numerals)."""
        p = self.p
        track = p["tracking_em"] * size
        f_black = T.font("Inter Display", "black", size)
        space = T.width(f_black, " ") + track
        lines, cur, curw = [], [], 0.0
        for w in chunk:
            word = w["disp"]
            accent = bool(w.get("accent"))
            num = not cur and bool(NUM_RE.match(word))
            em = p["num_em"] if num else (p["serif_em"] if accent else 1.0)
            tr = (p["num_track_em"] if num else (0.0 if accent else p["tracking_em"])) * size
            fnt = T.font("Instrument Serif", "italic", em * size) if accent else f_black
            chars, adv = [], 0.0
            for idx, ch in enumerate(word):
                cw = T.width(fnt, ch) + tr
                spr, shadow = self._char_spr(ch, fnt, "a" if accent else ("n" if num else "w"))
                chars.append({"spr": spr, "shadow": shadow, "ch": ch, "adv": adv, "cw": cw,
                              "start": float(w["start"]), "idx": idx})
                adv += cw
            wdw = adv + (p["serif_mr_em"] * em * size if accent else 0.0)
            if cur and curw + space + wdw > self.safe_w:
                lines.append({"chars": cur, "w": curw})
                cur, curw = [], 0.0
            if cur:
                for cs in chars:
                    cs["adv"] += space
                curw += space
            cur.extend(chars)
            curw += wdw
        if cur:
            lines.append({"chars": cur, "w": curw})
        return lines

    def _anchor(self, block_h):
        a = self.c.content.get("anchor_y")
        if a is not None:  # face-aware: block centre on the anchor, clamped into the safe area
            cy = float(a) * self.h
            return min(max(cy - block_h / 2, self.sy0), self.sy1 - block_h)
        return (1460 - 40) / 1920 * self.h - block_h  # kit: block bottom 40 px above the safe bottom

    def draw(self, t, img):
        p = self.p
        if self._scrim is not None:
            G.over(img, self._scrim, (0, self.h - self._scrim.height))
        for ci, chunk in enumerate(self.chunks):
            block = self.blocks[ci]
            lines, size = block["lines"], block["size"]
            if not lines:
                continue
            t_first = float(chunk[0]["start"])
            t_end = float(chunk[-1]["end"]) + p["chunk_tail"]
            if ci + 1 < len(self.chunks):
                t_end = min(t_end, float(self.chunks[ci + 1][0]["start"]))
            if t < t_first - 0.02 or t > t_end + p["exit_s"] + len(lines) * p["exit_stag_s"]:
                continue
            lh = p["line_h"] * size
            top = self._anchor(len(lines) * lh)
            base = T.font("Inter Display", "black", size).getmetrics()[0] + top
            widest = block["w"]
            for li, ln in enumerate(lines):
                dx_em, dy_em = self.pattern[min(li, len(self.pattern) - 1)]
                x0 = {"left": self.sx0, "center": self.w / 2 - widest / 2, "right": self.sx1 - widest}[self.align]
                y_base = base + li * lh
                for cs in ln["chars"]:
                    self._char(img, cs, x0, y_base, t, t_end, li, dx_em, dy_em, size)

    def _char(self, img, cs, x0, y_base, t, t_end, li, dx_em, dy_em, size):
        p = self.p
        t0 = cs["start"] + cs["idx"] * p["stagger_s"]          # chars start 1.8 frames apart as the word is spoken
        e = _gentle(E.progress(t, t0, t0 + p["settle_s"]))     # 28 frames to settle
        if e <= 0.002:
            return
        ex = E.progress(t, t_end + li * p["exit_stag_s"], t_end + li * p["exit_stag_s"] + p["exit_s"])
        if ex >= 1:
            return
        out = 1.0 if ex <= 0 else 1 - _gentle(ex)              # soft blur-fade exit, line by line
        a = e * out
        if a <= 0.01:
            return
        blur = p["blur_em"] * size * ((1 - e) + (1 - out))
        spr = cs["spr"]
        im = spr.blurred(blur)
        if a < 0.999:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        px = int(round(x0 + cs["adv"] + cs["cw"] / 2 - spr.ax * im.width + (1 - e) * dx_em * size))
        py = int(round(y_base - spr.ay * im.height + (1 - e) * dy_em * size))
        if cs["shadow"] is not None:                          # drop-shadow(0 .03em .12em rgba(0,0,0,.32))
            sh = cs["shadow"].blurred(blur)                   # the parent filter shadows the blurred glyph too
            shim = sh if a >= 0.999 else sh.copy()
            if a < 0.999:
                shim.putalpha(shim.getchannel("A").point(lambda v: int(v * a)))
            G.over(img, shim, (px, int(round(py + p["shadow_dy_em"] * size))))
        G.over(img, im, (px, py))


def _tint(im: Image.Image, alpha255: int) -> Image.Image:
    """Black silhouette of im at a given alpha (for the drop shadow)."""
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: v * alpha255 // 255)
    out.putalpha(a)
    return out

"""Dynamic captions dc-02 … dc-10 (dc-01 is the ASS renderer in dc01_highlight_captions.py;
st-01 shares dc-05's marker list)."""
from __future__ import annotations

import math

from PIL import ImageDraw

from .. import easing as E, graphics as G, shapes as SH, sprites as S, textlayout as T
from .base import register
from .gfx import Gfx
from . import amlook as AM


def chunks(words: list[dict], n: int, pause: float = 0.6) -> list[list[dict]]:
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= n or w["start"] - cur[-1]["end"] > pause):
            out.append(cur); cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def block(rows: list[list], fnt, gap_w: float) -> tuple[float, list[float]]:
    """Widths of rows (list of (sprite, x)) given a word gap."""
    widths = []
    for row in rows:
        widths.append(sum(sp.w for sp, _ in row) + gap_w * (len(row) - 1))
    return max(widths), widths


def rows_of(text: str, fnt, color, max_w: float, sp_class, gap_w: float):
    lines = sp_class.wrapped(text, fnt, max_w)
    rows = [sp_class.word_sprites(l, fnt, color) for l in lines]
    return lines, rows


@register("dc02_boxed_keywords")
class BoxedKeywords(Gfx):
    """Word-timed uppercase caption block; `emphasis: box` words get a blue box (white text),
    `emphasis: accent` words a yellow underline (reference: Word Box Highlights)."""

    def setup(self):
        c, p = self.c, self.p
        self.flat = list(c.content["words"])
        text = " ".join(w["text"] for w in self.flat).upper()
        fam, wt = self.typo["family"], self.typo["weight"]
        fnt, self.size, self.lines = self.fit_block(text, fam, wt, p.get("block_w", 0.62) * self.w, int(p.get("max_lines", 4)))
        self.fnt = fnt
        self.gap = fnt.getlength(" ")
        self.rows = [self.word_sprites(l, fnt, self.pal("text")) for l in self.lines]
        self.white = []
        for l in self.lines:
            self.white.append([self.sprite(wd, fnt, (255, 255, 255)) for wd in l.split(" ")])
        self.line_h = self.size * p["line_gap"]
        self.maxw = max(T.width(fnt, l) for l in self.lines)

    def draw(self, t, img):
        p = self.p
        n = len(self.rows)
        top = self.ay(p.get("anchor_y", 0.5)) - (n - 1) * self.line_h / 2
        x0 = self.w / 2 - self.maxw / 2
        k = 0
        for li, row in enumerate(self.rows):
            y = top + li * self.line_h
            x = x0
            for sp, _ in row:
                w = self.flat[k] if k < len(self.flat) else {"start": 0}
                k += 1
                a = S.anim(t, w.get("start", 0), "pop", 0.25)
                vis = a.get("alpha", 1) > 0
                em = w.get("emphasis")
                if vis and em == "box":
                    G.over(img, SH.rect([0, 0, sp.w + self.size * 0.3, sp.h + self.size * 0.16], self.pal("box") + (255,), self.size * 0.1), (int(x - self.size * 0.12), int(y - sp.h * sp.ay - self.size * 0.1)))
                if vis:
                    S.place(img, _left(self.white[li][k - 1] if em == "box" else sp), x, y, **a)
                    if em == "accent":
                        SH.strikethrough(img, x, x + sp.w, y + self.size * 0.14, self.pal("underline"), max(3, int(self.size * 0.07)), 1.0)
                x += sp.w + self.gap

def _left(sp):
    from ..sprites import Sprite
    return Sprite(sp.img, (0, sp.ay))


@register("dc03_typed_highlight")
class TypedHighlight(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.text = str(c.content.get("text", ""))
        fnt, self.size = self.fit_width(self.text, "Inter", "regular", self.ref_w(0.86), 0.03)
        self.fnt = fnt
        self.lines = self.wrapped(self.text, fnt, 0.86 * self.w)
        self.flat = "".join(self.lines)
        self.last = self.text.split(" ")[-1]
        self.acc = self.sprite(self.last, fnt, (255, 255, 255))
        self.line_h = self.size * 1.4

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame((255, 255, 255)))
        if p.get("page_turn"):
            k = E.out_cubic(E.progress(t, 0.0, 0.6))
            d = G.canvas(self.w, self.h); dr = ImageDraw.Draw(d)
            s = self.px(0.06) * (1 - k) + 4
            dr.polygon([(self.w, 0), (self.w - s, 0), (self.w, s)], fill=(200, 200, 200, 255))
            G.over(img, d)
        n = min(len(self.flat), int(max(0, t - 0.2) * p["cps"]))
        shown = self.flat[:n]
        for li, line in enumerate(self.lines):
            part = shown[:len(line)]; shown = shown[len(line):]
            if not part:
                break
            y = self.h / 2 - (len(self.lines) - 1) * self.line_h / 2 + li * self.line_h + self.size * 0.3
            x = self.w / 2 - T.width(self.fnt, line) / 2
            sp = self.sprite(part, self.fnt, self.pal("text"))
            is_last = li == len(self.lines) - 1 and part.endswith(self.last) and len(part) >= len(line)
            if is_last:
                pre = line[: line.rfind(self.last)]
                lx = x + T.width(self.fnt, pre)
                G.over(img, SH.rect([0, 0, self.acc.w + self.size * 0.1, self.acc.h + self.size * 0.06], self.pal("box") + (255,), self.size * 0.04), (int(lx - self.size * 0.05), int(y - self.acc.h * self.acc.ay - self.size * 0.03)))
                S.place(img, _left(self.acc), lx, y)
                sp = self.sprite(pre, self.fnt, self.pal("text"))
                if pre:
                    S.place(img, _left(sp), x, y)
            else:
                S.place(img, _left(sp), x, y)
            if len(part) < len(line) and int(t * 3) % 2 == 0:
                cx = x + T.width(self.fnt, part)
                ImageDraw.Draw(img).rectangle([cx + 2, y - self.size * 0.7, cx + 4, y + self.size * 0.15], fill=(60, 60, 60, 255))


@register("dc04_word_pop")
class WordPop(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.words = c.content["words"]
        fnt, self.size = self.fit_font(max((w["text"] for w in self.words), key=len), p["font_start"], 0.86 * self.w, 0.04)
        self.spr = [(self.sprite(w["text"].upper(), fnt, self.pal("accent") if w.get("emphasis") == "accent" else self.pal("text")), w) for w in self.words]

    def draw(self, t, img):
        for sp, w in self.spr:
            a = S.merge(S.anim(t, w["start"], "elastic", self.p["pop_dur"]), S.exit_anim(t, w["end"], "zoom", 0.25, to_scale=1.6))
            self.put(img, sp, self.w / 2, self.h * 0.6, **a)


@register("dc05_marker_list")
class MarkerList(Gfx):
    """Centred serif list: each line gets a dark box, then a marker highlight, then dims
    when the next line starts (reference: Chapter List Highlight; st-01 shares this renderer)."""

    def setup(self):
        c, p = self.c, self.p
        self.items = [str(i["label"]) for i in c.content["items"]]
        self.author = str(c.content.get("subtitle", ""))
        fam, wt = self.typo["family"], self.typo["weight"]
        fnt, self.size, _ = self.fit_block(max(self.items, key=len), fam, wt, p.get("max_width", 0.6) * self.w, 1, minimum=0.02, start=p["font_start"])
        self.fnt = fnt
        self.spr = [self.sprite(s, fnt, self.pal("text")) for s in self.items]
        self.lh = self.size * p["line_gap"]
        self.auth = self.sprite(self.author, self.font(self.px(p["author_size"]), "Source Serif 4", "regular"), self.pal("dim")) if self.author else None

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        n = len(self.spr)
        top = self.h / 2 - (n - 1) * self.lh / 2 - self.size * 0.1
        starts = [0.4 + i * (p["type_dur"] + p["box_dur"] + 0.3) for i in range(n)]
        for i, sp in enumerate(self.spr):
            t0 = starts[i]
            t1 = starts[i + 1] if i + 1 < n else t0 + p["box_dur"] + 1.2
            y = top + i * self.lh
            bx = E.out_cubic(E.progress(t, t0, t0 + 0.3)) * (1 - E.in_quad(E.progress(t, t1, t1 + 0.3)))
            hl = E.out_cubic(E.progress(t, t0 + p["box_dur"], t0 + p["box_dur"] + 0.35)) * (1 - E.in_quad(E.progress(t, t1, t1 + 0.3)))
            if bx <= 0 and hl <= 0:
                self.put(img, sp, self.w / 2, y, alpha=0.3)
                continue
            if bx > 0:
                bw = (sp.w + self.size * 0.5) * bx
                G.over(img, SH.rect([0, 0, bw, sp.h + self.size * 0.2], self.pal("box") + (int(255 * min(1.0, 1.4 - hl)),), 2), (int(self.w / 2 - bw / 2), int(y - sp.h * sp.ay - self.size * 0.1)))
                self.put(img, self.sprite(self.items[i], self.fnt, (255, 255, 255)), self.w / 2, y, alpha=bx * (1 - hl))
            if hl > 0:
                G.over(img, SH.rect([0, 0, (sp.w + self.size * 0.4) * hl, sp.h * 0.95], self.pal("highlight") + (255,), 2), (int(self.w / 2 - (sp.w + self.size * 0.4) * hl / 2), int(y - sp.h * sp.ay + self.size * 0.02)))
                self.put(img, sp, self.w / 2, y, alpha=hl)
        if self.auth:
            self.put(img, self.auth, self.w * 0.86, top + n * self.lh + self.size * 0.4, **S.anim(t, 0.8, "fade", 0.6))

@register("dc06_circled_quote")
class CircledQuote(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.quote = str(c.content.get("quote", ""))
        self.highlights = [h for h in c.content.get("highlight", []) if h]
        self.author = str(c.content.get("author", ""))
        fnt, self.size = self.fit_font(self.quote[:30], p["font_start"], p.get("max_width", 0.78) * self.w, 0.02)
        self.fnt = fnt
        self.lines = self.wrapped(self.quote, fnt, 0.78 * self.w)
        self.flat = "".join(self.lines)
        self.lh = self.size * p["line_gap"]
        self.auth = self.sprite(self.author, self.font(self.px(p["author_size"]), "Source Serif 4", "regular"), self.pal("dim")) if self.author else None

    def _locate(self, phrase):
        out = []
        for li, line in enumerate(self.lines):
            start = 0
            while True:
                k = line.find(phrase, start)
                if k < 0:
                    break
                out.append((li, T.width(self.fnt, line[:k]), T.width(self.fnt, line[: k + len(phrase)])))
                start = k + 1
        return out

    def draw(self, t, img):
        p = self.p
        G.over(img, self.bg_frame(self.pal("background")))
        n = len(self.lines)
        top = self.h / 2 - (n - 1) * self.lh / 2 - self.size * 0.1
        total = len(self.flat)
        n_chars = int(min(total, max(0, t - 0.3) / p["type_dur"] * total))
        shown = self.flat[:n_chars]
        for li, line in enumerate(self.lines):
            part = shown[:len(line)]; shown = shown[len(line):]
            if not part:
                break
            y = top + li * self.lh
            S.place(img, _left(self.sprite(part, self.fnt, self.pal("text"))), self.w / 2 - T.width(self.fnt, line) / 2, y)
        for hi, phrase in enumerate(self.highlights):
            k = E.out_cubic(E.progress(t, 0.3 + p["type_dur"] + 0.2 + hi * 0.5, 0.3 + p["type_dur"] + 0.6 + hi * 0.5))
            for li, x0, x1 in self._locate(phrase)[:2]:
                x = self.w / 2 - T.width(self.fnt, self.lines[li]) / 2
                y = top + li * self.lh
                if hi % 2 == 0:
                    SH.hand_ellipse(img, x + (x0 + x1) / 2, y - self.size * 0.3, (x1 - x0) / 2 + self.size * 0.2, self.size * 0.55, self.pal("mark"), int(p["circle_width"]), k)
                else:
                    SH.strikethrough(img, x + x0, x + x1, y + self.size * 0.08, self.pal("mark"), max(3, int(self.size * 0.05)), k)
        if self.auth:
            self.put(img, self.auth, self.w * 0.84, top + n * self.lh + self.size * 0.5, **S.anim(t, 0.3 + p["type_dur"] + 0.5, "fade", 0.6))


@register("dc07_crossout_replace")
class CrossoutReplace(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.items = c.content["items"]
        self.replacement = str(c.content.get("subtitle", ""))
        fnt, self.size = self.fit_font(max((i["label"] for i in self.items), key=len), p["font_start"], 0.6 * self.w, 0.04)
        self.fnt = fnt
        self.spr = [self.sprite(i["label"], fnt, self.pal("text")) for i in self.items]
        self.repl = self.sprite(self.replacement, fnt, self.pal("mark")) if self.replacement else None
        self.lh = self.size * p["line_gap"]

    def draw(self, t, img):
        p = self.p
        n = len(self.spr)
        x0 = self.w * 0.2
        top = self.h * 0.62 - (n - 1) * self.lh / 2
        for i, (sp, it) in enumerate(zip(self.spr, self.items)):
            y = top + i * self.lh
            S.place(img, _left(sp), x0, y, **S.anim(t, 0.3 + i * 0.25, "pop", 0.3))
            if it.get("sub") == "cross":
                k = E.progress(t, 0.3 + n * 0.25 + 0.4, 0.3 + n * 0.25 + 0.4 + p["cross_dur"])
                SH.strikethrough(img, x0 - self.size * 0.05, x0 + sp.w + self.size * 0.05, y - self.size * 0.28, self.pal("mark"), max(4, int(self.size * 0.07)), k)
                if k >= 1:
                    SH.strikethrough(img, x0 - self.size * 0.05, x0 + sp.w + self.size * 0.05, y - self.size * 0.18, self.pal("mark"), max(3, int(self.size * 0.05)), 1.0)
        if self.repl:
            t1 = 0.3 + n * 0.25 + 0.4 + p["cross_dur"] + p["replace_delay"]
            a = S.anim(t, t1, "pop", 0.35)
            S.place(img, _left(self.repl), x0, top + (n - 1) * self.lh + self.lh * 0.95, **a)
            k = E.progress(t, t1 + 0.3, t1 + 0.8)
            SH.hand_ellipse(img, x0 + self.repl.w / 2, top + (n - 1) * self.lh + self.lh * 0.95 - self.size * 0.3, self.repl.w / 2 + self.size * 0.2, self.size * 0.6, self.pal("mark"), 4, k)


@register("dc08_caption_stack")
class CaptionStack(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.chunks = chunks(c.content["words"], int(c.content.get("max_per_chunk", 5)))
        fnt, self.size = self.fit_font(max((" ".join(w["text"] for w in ch) for ch in self.chunks), key=len), p["font_start"], 0.82 * self.w, 0.03)
        self.fnt = fnt
        self.rows = []
        for ch in self.chunks:
            text = " ".join(w["text"] for w in ch)
            words = [self.sprite(w["text"], fnt, self.pal("accent") if w.get("emphasis") == "accent" else self.pal("text")) for w in ch]
            self.rows.append((ch[0]["start"], words, fnt.getlength(" ")))
        self.lh = self.size * p["line_gap"]

    def draw(self, t, img):
        p = self.p
        visible = [r for r in self.rows if r[0] <= t]
        if not visible:
            return
        last = visible[-1]
        shift = E.out_expo(E.progress(t, last[0], last[0] + self.p["shift_dur"]))
        stack = visible[-3:]
        base = self.ay(0.72)
        for i, (start, words, gap) in enumerate(stack):
            is_new = i == len(stack) - 1
            y = base - (len(stack) - 1 - i) * self.lh - (self.lh * (1 - shift) if is_new and len(stack) > 1 else 0)
            a = S.anim(t, start, "rise", 0.3, dist=self.lh) if is_new else {}
            if is_new and len(stack) > 1:
                a = {"alpha": min(1.0, (t - start) / 0.2)}
            width = sum(s.w for s in words) + gap * (len(words) - 1)
            bx = self.w / 2 - width / 2 - self.size * 0.3
            G.over(img, SH.rect([0, 0, width + self.size * 0.6, self.size * p["line_gap"] * 1.1], (0, 0, 0, int(255 * p["bar_alpha"] * a.get("alpha", 1.0))), self.size * 0.12), (int(bx), int(y - self.size * 0.78)))
            x = self.w / 2 - width / 2
            for s in words:
                S.place(img, _left(s), x, y, **a)
                x += s.w + gap


@register("dc09_sentiment_colour")
class SentimentColour(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.chunks = chunks(c.content["words"], int(c.content.get("max_per_chunk", 3)))
        fnt, self.size = self.fit_font(max((" ".join(w["text"] for w in ch) for ch in self.chunks), key=len), p["font_start"], 0.82 * self.w, 0.03)
        self.fnt = fnt
        self.col = {"accent": self.pal("accent"), "strong": self.pal("negative"), "positive": self.pal("positive")}
        self.rows = [(ch[0]["start"], ch[-1]["end"], [self.sprite(w["text"], fnt, self.col.get(w.get("emphasis"), self.pal("text"))) for w in ch], fnt.getlength(" ")) for ch in self.chunks]

    def draw(self, t, img):
        for i, (s, e, words, gap) in enumerate(self.rows):
            nxt = self.rows[i + 1][0] if i + 1 < len(self.rows) else e + 1
            a = S.merge(S.anim(t, s, "pop", 0.3), S.exit_anim(t, min(e, nxt - 0.05), "zoom", 0.2, to_scale=1.4))
            width = sum(w.w for w in words) + gap * (len(words) - 1)
            x = self.w / 2 - width / 2
            for w in words:
                S.place(img, _left(w), x, self.ay(0.64), **a)
                x += w.w + gap


@register("dc10_bilingual")
class Bilingual(Gfx):
    def setup(self):
        c, p = self.c, self.p
        self.rows = c.content["lines"]
        fnt, self.size = self.fit_font(max((r["text"] for r in self.rows), key=len), p["font_start"], 0.84 * self.w, 0.03)
        self.fnt = fnt
        self.sf = self.font(self.size * 0.7, "Inter", "medium") if not any(T.has_devanagari(r["translation"]) for r in self.rows) else self.font(self.size * 0.7, "Noto Sans Devanagari", "semibold")
        self.items = []
        for r in self.rows:
            a = self.lines(r["text"], fnt, self.pal("text"), 0.84 * self.w)
            b = self.lines(r["translation"], self.sf, self.pal("second"), 0.84 * self.w)
            self.items.append((r["start"], r["end"], a, b))

    def draw(self, t, img):
        for s, e, a, b in self.items:
            if t < s or t > e:
                continue
            an = S.anim(t, s, "rise", 0.35)
            n = len(a) + len(b)
            lh = self.size * self.p["line_gap"]
            y = self.ay(0.66) - (n - 1) * lh / 2
            for li, sp in enumerate(a + b):
                is_b = li >= len(a)
                if is_b:
                    bw = max(x.w for x in b) + self.size * 0.4
                    G.over(img, SH.rect([0, 0, bw, self.size * 0.95], (0, 0, 0, int(255 * self.p["bar_alpha"])), self.size * 0.1), (int(self.w / 2 - bw / 2), int(y - self.size * 0.72)))
                self.put(img, sp, self.w / 2, y, **an)
                y += lh * (0.72 if is_b else 1.0)


@register("dc11_am_subtitles")
class AMSubtitles(Gfx):
    """Word-timed captions with the owner's Alight Motion subtitle presets, rebuilt in Pillow
    (spec source: third-party/alight-motion-pack, measured in docs/research/amxml_measurements.json).

    `style` in the content picks the preset:
      pop   — word pops up from its baseline with an elastic settle (Pop in Subtitles)
      open  — characters open vertically into place (Open Up Subtitles)
      slide — the line rises from below, holds, then drops out (Slide Up Subtitles)
      zoom  — the word rises while zooming up from below (Zoom In Subtitles)
      popup — enters from below with an overshoot, settles, drops off at the next word (Smooth PopUp)
      wave  — slides in fast and waves on its characters (Wave Sub-Text)
    """

    STYLES = {"pop": ("Poppins", "extrabold", 0.075), "open": ("Anton", "regular", 0.07),
              "slide": ("VT323", "regular", 0.085), "zoom": ("Poppins", "extrabold", 0.085),
              "popup": ("Poppins", "extrabold", 0.06), "wave": ("Poppins", "extrabold", 0.075)}

    def setup(self):
        c, p = self.c, self.p
        self.words = sorted(c.content["words"], key=lambda w: float(w["start"]))
        self.style = str(c.content.get("style", "pop")).lower()
        if self.style not in self.STYLES:
            raise ValueError(f"dc-11 style '{self.style}' not in {sorted(self.STYLES)}")
        fam, wt, base = self.STYLES[self.style]
        fnt, self.size = self.fit_width(max(w["w"] for w in self.words).upper(), fam, wt, p["max_w"] * self.w, 0.03)
        self.fnt = self.font(self.size, fam, wt)
        self.spr = {w["w"]: self.sprite(w["w"].upper(), self.fnt, self.pal("text")) for w in self.words}
        self.glow = (self.pal("glow_rgb"), p.get("glow", 0.28))
        self.shadow = ((p.get("shadow_angle", 225.0), (255, 255, 255), self.w * p.get("shadow_len", 0.006), 1.0),)
        self.elastic = E.am_ease("elastic 0.33247718 1.0 0.0 0.25352955")
        self.bezier_in = E.am_ease("cubicBezier 0.0 0.0 0.0 1.0")
        self.slide_out = E.am_ease("cubicBezier 1.0 0.0 1.0 1.0")

    def _next_start(self, i):
        return float(self.words[i + 1]["start"]) if i + 1 < len(self.words) else float(self.words[i]["end"]) + 0.8

    def draw(self, t, img):
        p = self.p
        anchor = float(self.c.content.get("anchor_y", p.get("anchor_y", 0.8))) * self.h
        for i, w in enumerate(self.words):
            t0, t1 = float(w["start"]), self._next_start(i)
            if t > t1 + 0.6 or t < t0:
                continue
            spr = self.spr[w["w"]]
            x, y = self.w / 2, anchor
            dur = p.get("anim_dur", 0.5)
            k = E.progress(t, t0, t0 + dur)
            exit_k = self.slide_out(E.progress(t, t1 - 0.25, t1))
            fade = 1.0 - E.in_quad(E.progress(t, t1 - 0.22, t1))  # the pack shows one word at a time
            if self.style == "pop":
                s = self.elastic(k) if k > 0 else 0.0
                AM.draw(img, spr, x, y, scale=max(0.01, s * 0.96), alpha=min(1.0, k * 3) * fade, glow=self.glow, shadows=self.shadow)
            elif self.style == "open":
                chars = AM.char_sprites(self, w["w"].upper(), self.fnt)
                total = sum(sp.w for sp, _ in chars)
                x0 = x - total / 2
                for j, (sp, adv) in enumerate(chars):
                    ck = E.out_cubic(E.progress(t, t0 + j * 0.02, t0 + j * 0.02 + dur * 0.8))
                    AM.draw(img, sp, x0 + adv, y, sy=max(0.02, ck), alpha=min(1.0, ck * 3) * fade, glow=self.glow)
            elif self.style == "slide":
                k_in = self.bezier_in(k)
                yy = y + (1 - k_in) * self.h * 0.2 + exit_k * self.h * 0.16
                AM.draw(img, spr, x, yy, alpha=min(1.0, k_in * 2.5) * fade, glow=self.glow, shadows=self.shadow)
            elif self.style == "zoom":
                s = E.am_ease("cubicBezier 0.39916664 0.105932206 0.03601849 0.9194915")(k)
                yy = y + (1 - s) * self.h * 0.24
                AM.draw(img, spr, x, yy, scale=max(0.02, s), alpha=min(1.0, k * 2) * fade, glow=self.glow, shadows=self.shadow)
            elif self.style == "popup":
                k2 = E.progress(t, t0, t0 + p.get("hold", 1.2))
                if k2 < 0.35:
                    m = E.out_cubic(k2 / 0.35)
                    yy = y + (1 - m) * self.h * 0.2 - m * self.h * 0.04
                else:
                    m = E.out_elastic((k2 - 0.35) / 0.65)
                    yy = y - self.h * 0.04 * m
                drop = self.slide_out(E.progress(t, t1 - 0.3, t1))
                AM.draw(img, spr, x, yy + drop * self.h * 0.3, alpha=min(1.0, k2 * 4) * (1 - drop) * fade, glow=self.glow, shadows=self.shadow)
            elif self.style == "wave":
                k_in = E.am_ease("cubicBezier 0.0 0.72548985 0.03225279 1.0")(k)
                chars = AM.char_sprites(self, w["w"].upper(), self.fnt)
                total = sum(sp.w for sp, _ in chars)
                x0 = x - total / 2 + (1 - k_in) * self.w * 0.6
                for j, (sp, adv) in enumerate(chars):
                    ph = (t * p.get("wave_speed", 7.0) - j * 0.7)
                    dy = math.sin(ph) * self.h * p.get("wave_amp", 0.012)
                    AM.draw(img, sp, x0 + adv, y, dy=dy, alpha=min(1.0, k_in * 3) * fade,
                            shadows=((269.5, (255, 255, 255), self.w * 0.008, 1.0),), glow=self.glow)



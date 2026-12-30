"""dc-01 highlight-captions — dynamic captions.

Reference: MotionVid "Word by Word Captions" (vertical; 2-4 word chunks; every word enters on
its own timestamp, scaled up with blur; the current word sits in a dark rounded box with a light
outline and turns yellow; emphasis words are green) and "Word Box Highlights" (solid accent box
behind key words). Rendered entirely as ASS so libass/HarfBuzz does the shaping.

Caption groups come from `captions.paginate` (sentence / clause / pause aware, never a short tail
word alone) and, when no emphasis is marked, one keyword per group is picked automatically.

`caption_style` in the content selects the look (designs adapted from ghost-editor, MIT, see
vve/captions.py; own ASS implementation):
  box (default, MotionVid) · karaoke (colour fill sweeps each word as spoken) ·
  highlighter (marker swipe behind the one keyword, ink letters on top) ·
  neo-minimal (small letter-spaced lowercase, blur-free fade-up, hairline keyword underline) ·
  line-focus (lyrics roll: current line white, next line dimmed, slide up on every new line)
"""
from __future__ import annotations

import re

from .. import asswriter as A, captions as C, easing as E, textlayout as T
from .base import Renderer, register

_STRIP = re.compile(r"[.,;:!?…]+$")


@register("dc01_highlight_captions")
class HighlightCaptions(Renderer):
    has_ass = True

    def prepare(self):
        c, d = self.ctx, self.ctx.design
        self.p = {k: float(v) for k, v in d["animation"].items()}
        words = self.source_words()
        if not words:
            raise ValueError("dc-01 needs timed 'words' in the content file")
        self.words = sorted(words, key=lambda w: float(w["start"]))
        self.family = d["typography"]["family"]
        self.weight = d["typography"]["weight"]
        self.ass_name = d["typography"].get("ass_name", self.family)
        self.ass_dev = d["typography"].get("devanagari_ass_name", "Noto Sans Devanagari")
        self.style = str(c.content.get("caption_style", "box")).lower()
        if self.p.get("paginate", 0) > 0:
            self.chunks = C.paginate(self.words, int(self.p["chunk_words"]), int(self.p.get("chunk_chars", 18)),
                                     self.p["chunk_pause"], int(self.p.get("soft_break_min", 6)))
        else:
            self.chunks = self._chunk(self.words, int(self.p["chunk_words"]), self.p["chunk_pause"])
        self.chunks = [ch for ch in self.chunks if ch]
        if self.p.get("auto_keyword", 0) > 0:
            for ch in self.chunks:
                if not any(w.get("emphasis") for w in ch):
                    k = C.pick_keyword(ch, self.p.get("kw_min", 6.5))
                    if k is not None:
                        ch[k]["emphasis"] = "kw"
        self.anchor = float(c.content.get("anchor_y", self.p["anchor_y"])) * c.h
        self.max_lines = 1 if self.style in ("neo-minimal", "line-focus") else int(self.p["max_lines"])
        self.maxw = self.p["max_width"] * c.w
        self.plain = c.pal("text_color", "#FFFFFF")
        self.accent = c.pal("accent_color", "#F2D64B")
        self.emph = c.pal("emphasis_color", "#65EFAC")
        self.box = c.pal("box_color", "#1B2024")
        self.box_border = c.pal("box_border", "#B8AE96")
        from .. import calib
        self.cal = calib.calibration()
        self.cal = {k: v if isinstance(v, dict) else {"scale": v, "dx": 0, "dy": 0} for k, v in self.cal.items()}
        self.layout = []

    @staticmethod
    def _chunk(words, n, pause):
        chunks, cur = [], []
        for w in words:
            if cur and (len(cur) >= n or float(w["start"]) - float(cur[-1]["end"]) > pause):
                chunks.append(cur)
                cur = []
            cur.append(w)
        if cur:
            chunks.append(cur)
        return chunks

    def _font(self, size, dev):
        return T.font("Noto Sans Devanagari", self.weight, size) if dev else T.font(self.family, self.weight, size)

    def _layout_chunk(self, chunk):
        disp = {id(w): _STRIP.sub("", w["w"]).lower() if self.style == "neo-minimal" else w["w"] for w in chunk}
        text = " ".join(disp[id(w)] for w in chunk)
        dev = any(T.has_devanagari(w["w"]) for w in chunk)
        start = self.p["font_size"] * (0.72 if self.style == "neo-minimal" else 1.0) * self.ctx.w
        size, lines = T.fit_size(text, "Noto Sans Devanagari" if dev else self.family, self.weight, self.maxw,
                                 self.max_lines, start, self.p["font_min"] * self.ctx.w, step=0.04)
        if self.style == "line-focus":
            lines = [text]
        fnt = self._font(size, dev)
        sp = size * (0.075 if self.style == "neo-minimal" else 0.0)
        lh = T.line_height(fnt) * self.p["line_height"]
        block_h = lh * len(lines)
        self._block_w = max(T.width(fnt, ln, sp / size) for ln in lines)
        self._block_x = (self.ctx.w - self._block_w) / 2
        y = self.anchor - block_h / 2
        out = []
        wi = 0
        for li, line in enumerate(lines):
            n = len(line.split())
            line_words = chunk[wi:wi + n]
            wi += n
            widths = [T.width(fnt, disp[id(w)], sp / size) for w in line_words]
            space = T.width(fnt, " ") + sp
            total = sum(widths) + space * (n - 1)
            x = self._block_x + (self._block_w - total) / 2 * self.p["line_align"]  # 0 = left, 1 = centred
            for w, wd in zip(line_words, widths):
                bb = fnt.getbbox(disp[id(w)])  # glyph box relative to the text origin (left, ascender line)
                out.append({"word": w, "disp": disp[id(w)], "x": x, "y": y + li * lh, "w": wd, "lh": lh, "size": size, "dev": dev, "bb": bb, "sp": sp,
                            "line_w": total, "line_x": x - (self._block_x) * 0 + (self._block_w - total) / 2 * self.p["line_align"]})
                x += wd + space
        return out

    def _end(self, ci, last_end):
        """When a group leaves: `chunk_tail` after its last word, but never later than the next group's first word."""
        t = last_end + self.p["chunk_tail"]
        if ci + 1 < len(self.chunks):
            t = min(t, float(self.chunks[ci + 1][0]["start"]))
        return max(last_end, t)

    def _pos(self, it):
        cal = self.cal.get(self.ass_dev if it["dev"] else self.ass_name, {"scale": 1.0, "dx": 0, "dy": 0})
        fs = it["size"] * cal["scale"]
        return f"\\an7\\pos({it['x'] - cal['dx'] * it['size'] / 100:.1f},{it['y'] - cal['dy'] * it['size'] / 100:.1f})\\fs{fs:.1f}"

    def ass(self, doc):
        p, c = self.p, self.ctx
        doc.style("Cap", self.ass_name, 1, outline=0, alignment=7)  # sizes are set inline per chunk
        doc.style("CapDev", self.ass_dev, 1, outline=0, alignment=7)
        getattr(self, "_ass_" + self.style.replace("-", "_"), self._ass_box)(doc)

    # ---- default: MotionVid word-by-word box ----
    def _ass_box(self, doc):
        p = self.p
        for ci, chunk in enumerate(self.chunks):
            laid = self._layout_chunk(chunk)
            self.layout.append(laid)
            t_last_end = float(chunk[-1]["end"])
            t_end = self._end(ci, t_last_end)
            size = laid[0]["size"] if laid else 100
            for i, it in enumerate(laid):
                w = it["word"]
                t0, t1 = float(w["start"]), t_end
                emph = bool(w.get("emphasis"))
                base = self.emph if emph else self.plain
                cur_end = float(laid[i + 1]["word"]["start"]) if i + 1 < len(laid) else t1
                style = "CapDev" if it["dev"] else "Cap"
                enter = p["enter_ms"]
                o = (self._pos(it) + f"\\fad({int(p['fade_ms'])},0)"
                     f"\\fscx{int(p['enter_scale'] * 100)}\\fscy{int(p['enter_scale'] * 100)}\\blur{p['enter_blur']:.0f}\\alpha&H50&"
                     f"\\t(0,{enter},\\fscx100\\fscy100\\blur0\\alpha&H00&)"
                     f"\\1c{A.color(self.accent)}\\t({int(max(0, (cur_end - t0) * 1000))},{int(max(1, (cur_end - t0) * 1000 + p['color_return_ms']))},\\1c{A.color(base)})")
                doc.event(t0, t1, it["disp"], style, layer=1, override=o)
                if p["box"] > 0:
                    self._box(doc, it, t0, cur_end, self.box, border_rgb=self.box_border, fill_alpha=0.10)

    def _box(self, doc, it, t0, t1, rgb, border_rgb=None, fill_alpha=0.0, grow_ms=None, rot=0.0):
        size = it["size"]
        pad_x, pad_y = size * self.p["box_pad_x"], size * self.p["box_pad_y"]
        bx0, by0, bx1, by1 = it["bb"]
        x0, x1 = it["x"] + bx0 - pad_x, it["x"] + bx1 + pad_x
        y0, y1 = it["y"] + by0 - pad_y, it["y"] + by1 + pad_y
        path = A.rounded_rect_path(x0, y0, x1, y1, (y1 - y0) * 0.45)
        grow = int(grow_ms if grow_ms is not None else self.p["box_grow_ms"])
        o2 = f"\\an7\\pos(0,0)\\p1\\bord{max(2.0, size * 0.018):.1f}\\shad0\\1c{A.color(rgb, fill_alpha)}"
        if border_rgb is not None:
            o2 += f"\\3c&H30{border_rgb[2]:02X}{border_rgb[1]:02X}{border_rgb[0]:02X}&"
        else:
            o2 += "\\bord0"
        if rot:
            o2 += f"\\frz{rot:.1f}"
        o2 += f"\\fscx0\\fscy{int(self.p['box_scale_y'] * 100)}\\t(0,{grow},\\fscx100\\fscy100)"
        doc.event(t0, t1, path, "Cap", layer=0, override=o2)

    # ---- karaoke fill: phrase stays on screen, a colour sweeps through each word as it is spoken ----
    def _ass_karaoke(self, doc):
        for ci, chunk in enumerate(self.chunks):
            laid = self._layout_chunk(chunk)
            self.layout.append(laid)
            t_first, t_end = float(chunk[0]["start"]), self._end(ci, float(chunk[-1]["end"]))
            for it in laid:
                style = "CapDev" if it["dev"] else "Cap"
                doc.event(t_first, t_end, it["disp"], style, layer=1, override=self._pos(it) + f"\\fad({int(self.p['fade_ms'])},0)\\1c{A.color(self.plain)}\\bord{it['size'] * 0.1:.1f}\\3c&H101010&")  # dark stroke
                t0, t1 = float(it["word"]["start"]), min(t_end, float(it["word"]["end"]) + 0.05)
                cs = int(max(0.12, t1 - t0) * 100)
                doc.event(t0, t_end, it["disp"], style, layer=2, override=self._pos(it) + f"\\kf{cs}\\1c{A.color(self.accent)}\\2c&HFFFFFF&\\bord{it['size'] * 0.1:.1f}\\3c&H101010&")

    # ---- highlighter: words fade up as spoken; one keyword gets a marker swipe with ink letters ----
    def _ass_highlighter(self, doc):
        ink = self.ctx.pal("ink_color", "#141414")
        for ci, chunk in enumerate(self.chunks):
            laid = self._layout_chunk(chunk)
            self.layout.append(laid)
            t_end = self._end(ci, float(chunk[-1]["end"]))
            for it in laid:
                style = "CapDev" if it["dev"] else "Cap"
                t0, t1 = float(it["word"]["start"]), t_end
                kw = bool(it["word"].get("emphasis"))
                if kw:
                    sw = int(min(300, max(180, (float(it["word"]["end"]) - t0) * 700)))
                    self._box(doc, it, t0, t1, self.accent, border_rgb=None, fill_alpha=0.0, grow_ms=sw, rot=-1.6)
                    doc.event(t0, t1, it["disp"], style, layer=1, override=self._pos(it) + f"\\fad({int(self.p['fade_ms'])},0)\\1c{A.color(ink)}")
                else:
                    doc.event(t0, t1, it["disp"], style, layer=1, override=self._pos(it) + f"\\fad({int(self.p['fade_ms'])},0)\\1c{A.color(self.plain)}\\move({it['x']:.1f},{it['y'] + it['size'] * 0.18:.1f},{it['x']:.1f},{it['y']:.1f})")

    # ---- neo-minimal: small lowercase letter-spaced words fade up; keyword bold with a hairline underline ----
    def _ass_neo_minimal(self, doc):
        for ci, chunk in enumerate(self.chunks):
            laid = self._layout_chunk(chunk)
            self.layout.append(laid)
            t_first, t_end = float(chunk[0]["start"]), self._end(ci, float(chunk[-1]["end"]))
            for i, it in enumerate(laid):
                style = "CapDev" if it["dev"] else "Cap"
                t0 = min(t_first, float(it["word"]["start"])) if i == 0 else float(it["word"]["start"])
                emph = bool(it["word"].get("emphasis"))
                o = (self._pos(it) + f"\\fsp{it['sp']:.1f}\\fad(180,0)\\1c{A.color(self.plain, 0.0 if emph else 0.07)}"
                     f"\\move({it['x']:.1f},{it['y'] + it['size'] * 0.3:.1f},{it['x']:.1f},{it['y']:.1f})" + ("\\b1" if emph else ""))
                doc.event(t0, t_end, it["disp"], style, layer=1, override=o)
                if emph:
                    y = it["y"] + it["bb"][3] + it["size"] * 0.08
                    x0, x1 = it["x"] + it["bb"][0], it["x"] + it["bb"][2]
                    grow = int(400)
                    doc.event(t0 + 0.18, t_end, A.rounded_rect_path(x0, y, x1, y + 3, 1.5), "Cap", layer=0,
                              override=f"\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c{A.color(self.accent)}\\fscx0\\fscy100\\t(0,{grow},\\fscx100\\fscy100)")

    # ---- line-focus: lyrics roll, current line white, next line dimmed below it, slide up on every new line ----
    def _ass_line_focus(self, doc):
        roll = self.p["line_height"] * 1.15
        for i, chunk in enumerate(self.chunks):
            laid = self._layout_chunk(chunk)
            self.layout.append(laid)
            if not laid:
                continue
            it = laid[0]
            size, lh = it["size"], it["lh"] * roll
            t0, t_next = float(chunk[0]["start"]), (float(self.chunks[i + 1][0]["start"]) if i + 1 < len(self.chunks) else float(chunk[-1]["end"]) + self.p["chunk_tail"])
            t_prev_next = float(self.chunks[i - 1][0]["start"]) if i else 0.0
            prev_end = float(self.chunks[i - 1][0]["start"]) if i else None
            style = "CapDev" if it["dev"] else "Cap"
            cx = self.ctx.w / 2
            cy = self.anchor + size * 0.35  # baseline of the current line
            common = f"\\an2\\fs{size:.1f}\\bord{size * 0.06:.1f}\\3c&H50&"
            # waiting phase: dimmed one line below, visible from the previous line's start
            if i > 0:
                doc.event(t_prev_next, t0, it["disp"], style, layer=1, override=common + f"\\pos({cx:.1f},{cy + lh:.1f})\\1c{A.color(self.plain)}\\alpha&HA6&")
            # current phase: slides up into place and turns white
            slide = int(self.p.get("slide_ms", 220))
            doc.event(t0, t_next, it["disp"], style, layer=2,
                      override=common + f"\\move({cx:.1f},{cy + lh:.1f},{cx:.1f},{cy:.1f})\\1c{A.color(self.plain)}\\alpha&HA6&\\t(0,{slide},\\alpha&H00&)\\blur6\\t(0,{slide},\\blur0)")

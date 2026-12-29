"""dc-01 highlight-captions — dynamic captions.

Reference: MotionVid "Word by Word Captions" (vertical; 2-4 word chunks; every word enters on
its own timestamp, scaled up with blur; the current word sits in a dark rounded box with a light
outline and turns yellow; emphasis words are green) and "Word Box Highlights" (solid accent box
behind key words). Rendered entirely as ASS so libass/HarfBuzz does the shaping.
"""
from __future__ import annotations

from .. import asswriter as A, easing as E, textlayout as T
from .base import Renderer, register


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
        self.chunks = self._chunk(self.words, int(self.p["chunk_words"]), self.p["chunk_pause"])
        self.anchor = self.p["anchor_y"] * c.h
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
        text = " ".join(w["w"] for w in chunk)
        dev = any(T.has_devanagari(w["w"]) for w in chunk)
        start = self.p["font_size"] * self.ctx.w
        size, lines = T.fit_size(text, "Noto Sans Devanagari" if dev else self.family, self.weight, self.maxw,
                                 int(self.p["max_lines"]), start, self.p["font_min"] * self.ctx.w, step=0.04)
        fnt = self._font(size, dev)
        lh = T.line_height(fnt) * self.p["line_height"]
        block_h = lh * len(lines)
        self._block_w = max(T.width(fnt, ln) for ln in lines)
        self._block_x = (self.ctx.w - self._block_w) / 2
        y = self.anchor - block_h / 2
        out = []
        wi = 0
        for li, line in enumerate(lines):
            n = len(line.split())
            line_words = chunk[wi:wi + n]
            wi += n
            widths = [T.width(fnt, w["w"]) for w in line_words]
            space = T.width(fnt, " ")
            total = sum(widths) + space * (n - 1)
            x = self._block_x + (self._block_w - total) / 2 * self.p["line_align"]  # 0 = left, 1 = centred
            for w, wd in zip(line_words, widths):
                bb = fnt.getbbox(w["w"])  # glyph box relative to the text origin (left, ascender line)
                out.append({"word": w, "x": x, "y": y + li * lh, "w": wd, "lh": lh, "size": size, "dev": dev, "bb": bb})
                x += wd + space
        return out

    def ass(self, doc):
        p, c = self.p, self.ctx
        doc.style("Cap", self.ass_name, 1, outline=0, alignment=7)  # sizes are set inline per chunk
        doc.style("CapDev", self.ass_dev, 1, outline=0, alignment=7)
        for chunk in self.chunks:
            laid = self._layout_chunk(chunk)
            self.layout.append(laid)
            t_first = float(chunk[0]["start"])
            t_last_end = float(chunk[-1]["end"])
            t_end = t_last_end + p["chunk_tail"]
            size = laid[0]["size"] if laid else 100
            for i, it in enumerate(laid):
                w = it["word"]
                t0, t1 = float(w["start"]), t_end
                emph = bool(w.get("emphasis"))
                base = self.emph if emph else self.plain
                cur_end = float(laid[i + 1]["word"]["start"]) if i + 1 < len(laid) else t1
                style = "CapDev" if it["dev"] else "Cap"
                # text: enters scaled with blur on its own timestamp; yellow while current
                enter = p["enter_ms"]
                cal = self.cal.get(self.ass_dev if it["dev"] else self.ass_name, {"scale": 1.0, "dx": 0, "dy": 0})
                fs = size * cal["scale"]
                tx, ty = it["x"] - cal["dx"] * size / 100, it["y"] - cal["dy"] * size / 100  # so ink lands where Pillow predicts
                o = (f"\\an7\\pos({tx:.1f},{ty:.1f})\\fs{fs:.1f}\\fad({int(p['fade_ms'])},0)"
                     f"\\fscx{int(p['enter_scale'] * 100)}\\fscy{int(p['enter_scale'] * 100)}\\blur{p['enter_blur']:.0f}\\alpha&H50&"
                     f"\\t(0,{enter},\\fscx100\\fscy100\\blur0\\alpha&H00&)"
                     f"\\1c{A.color(self.accent)}\\t({int(max(0, (cur_end - t0) * 1000))},{int(max(1, (cur_end - t0) * 1000 + p['color_return_ms']))},\\1c{A.color(base)})")
                doc.event(t0, t1, w["w"], style, layer=1, override=o)
                # current-word box behind the text
                if p["box"] > 0:
                    pad_x, pad_y = size * p["box_pad_x"], size * p["box_pad_y"]
                    bx0, by0, bx1, by1 = it["bb"]
                    x0, x1 = it["x"] + bx0 - pad_x, it["x"] + bx1 + pad_x
                    y0, y1 = it["y"] + by0 - pad_y, it["y"] + by1 + pad_y
                    r = (y1 - y0) * 0.45
                    path = A.rounded_rect_path(x0, y0, x1, y1, r)
                    grow = int(p["box_grow_ms"])
                    br = self.box_border
                    o2 = (f"\\an7\\pos(0,0)\\p1\\bord{max(2.0, size * 0.018):.1f}\\shad0\\1c{A.color(self.box, 0.10)}"
                          f"\\3c&H30{br[2]:02X}{br[1]:02X}{br[0]:02X}&"
                          f"\\fscx0\\fscy{int(p['box_scale_y'] * 100)}\\t(0,{grow},\\fscx100\\fscy100)")
                    doc.event(t0, cur_end, path, style, layer=0, override=o2)

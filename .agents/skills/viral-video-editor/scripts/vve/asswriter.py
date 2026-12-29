"""Minimal ASS (Advanced SubStation Alpha) writer rendered by libass inside FFmpeg."""
from __future__ import annotations


def ts(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def color(rgb: tuple[int, int, int], alpha: float = 0.0) -> str:
    """ASS primary colour. alpha 0 = opaque, 1 = transparent."""
    r, g, b = rgb
    a = int(round(max(0.0, min(1.0, alpha)) * 255))
    return f"&H{a:02X}{b:02X}{g:02X}{r:02X}"


class AssDoc:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.styles: list[str] = []
        self.events: list[tuple[int, float, float, str, str]] = []
        self.style("Default", "Inter", 48)

    def style(self, name: str, family: str, size: float, weight: int = 400, color_rgb=(255, 255, 255),
              outline: float = 0.0, shadow: float = 0.0, alignment: int = 2, bold: bool = False):
        bold_flag = -1 if bold else 0
        self.styles.append(
            f"Style: {name},{family},{int(round(size))},{color(color_rgb)},&H000000FF,&H00000000,&H64000000,"
            f"{bold_flag},0,0,0,100,100,0,0,1,{outline},{shadow},{alignment},0,0,0,1")

    def event(self, start: float, end: float, text: str, style: str = "Default", layer: int = 0, override: str = ""):
        text = text.replace("{", "(").replace("}", ")").replace("\n", "\\N")
        line = f"Dialogue: {layer},{ts(start)},{ts(end)},{style},,0,0,0,," + (f"{{{override}}}" if override else "") + text
        self.events.append((layer, start, end, line))

    def render(self) -> str:
        head = [f"[Script Info]", "ScriptType: v4.00+", f"PlayResX: {self.w}", f"PlayResY: {self.h}",
                "WrapStyle: 2", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"]
        body = ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
        ev = [e[3] for e in sorted(self.events, key=lambda e: (e[0], e[1]))]
        return "\n".join(head + self.styles + body + ev) + "\n"


def rounded_rect_path(x0: float, y0: float, x1: float, y1: float, r: float) -> str:
    """ASS vector drawing (`\\p1`) of a rounded rectangle."""
    k = 0.5523 * r
    return (f"m {x0 + r:.1f} {y0:.1f} l {x1 - r:.1f} {y0:.1f} b {x1 - r + k:.1f} {y0:.1f} {x1:.1f} {y0 + r - k:.1f} {x1:.1f} {y0 + r:.1f} "
            f"l {x1:.1f} {y1 - r:.1f} b {x1:.1f} {y1 - r + k:.1f} {x1 - r + k:.1f} {y1:.1f} {x1 - r:.1f} {y1:.1f} "
            f"l {x0 + r:.1f} {y1:.1f} b {x0 + r - k:.1f} {y1:.1f} {x0:.1f} {y1 - r + k:.1f} {x0:.1f} {y1 - r:.1f} "
            f"l {x0:.1f} {y0 + r:.1f} b {x0:.1f} {y0 + r - k:.1f} {x0 + r - k:.1f} {y0:.1f} {x0 + r:.1f} {y0:.1f}")

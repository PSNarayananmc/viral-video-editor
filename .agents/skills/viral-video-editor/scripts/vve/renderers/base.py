"""Renderer base class and per-render context."""
from __future__ import annotations

from dataclasses import dataclass, field

from PIL import Image

from .. import env

REGISTRY: dict[str, type] = {}


def register(name: str):
    """Class decorator: make a renderer available to templates by `rendering.renderer`."""
    def deco(cls):
        REGISTRY[name] = cls
        return cls
    return deco



@dataclass
class Ctx:
    """Everything a renderer needs for one render."""
    w: int
    h: int
    fps: float
    start: float                 # source time (s) where the clip starts
    end: float                   # source time (s) where the clip ends
    design: dict
    content: dict
    settings: dict = field(default_factory=dict)

    @property
    def duration(self) -> float:
        return self.end - self.start

    def pal(self, key: str, fallback: str) -> tuple[int, int, int]:
        return env.parse_hex(self.content.get("colors", {}).get(key) or self.design["palette"].get(key, fallback))


class Renderer:
    """A template implementation. Subclasses provide graphics (G), ass (A) and/or video (V) layers."""

    has_graphics = False
    has_ass = False

    def __init__(self, ctx: Ctx):
        self.ctx = ctx
        self.prepare()

    def prepare(self) -> None:
        """Pre-compute layout (called once)."""

    def graphics(self, t: float, frame: int) -> Image.Image | None:
        """Transparent RGBA frame for local time t, or None for no overlay this frame."""
        return None

    def ass(self, doc) -> None:
        """Add styles/events to the ASS document."""

    def video_filters(self) -> list[str]:
        """FFmpeg filters applied to the base video before overlays."""
        return []

    def source_words(self) -> list[dict]:
        return list(self.ctx.content.get("words") or [])

"""Easing curves and time helpers (all take/return floats in 0..1)."""
from __future__ import annotations

import math


def clamp01(x: float) -> float:
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def progress(t: float, t0: float, t1: float) -> float:
    """0 before t0, 1 after t1, linear in between."""
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp01((t - t0) / (t1 - t0))


def linear(x: float) -> float:
    return x


def out_quad(x: float) -> float:
    return 1 - (1 - x) * (1 - x)


def in_out_quad(x: float) -> float:
    return 2 * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 2 / 2


def in_quad(x: float) -> float:
    return x * x


def out_bounce(x: float) -> float:
    n, d = 7.5625, 2.75
    if x < 1 / d:
        return n * x * x
    if x < 2 / d:
        x -= 1.5 / d
        return n * x * x + 0.75
    if x < 2.5 / d:
        x -= 2.25 / d
        return n * x * x + 0.9375
    x -= 2.625 / d
    return n * x * x + 0.984375


def out_cubic(x: float) -> float:
    return 1 - (1 - x) ** 3


def in_out_cubic(x: float) -> float:
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def out_expo(x: float) -> float:
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)


def out_back(x: float, s: float = 1.70158) -> float:
    c3 = s + 1
    return 1 + c3 * (x - 1) ** 3 + s * (x - 1) ** 2


def out_elastic(x: float) -> float:
    if x <= 0 or x >= 1:
        return clamp01(x)
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi / 3)) + 1


def mix(a: float, b: float, x: float) -> float:
    return a + (b - a) * x


def mix_color(c1, c2, x: float) -> tuple[int, int, int]:
    return tuple(int(round(mix(a, b, x))) for a, b in zip(c1, c2))


EASINGS = {"linear": linear, "out_quad": out_quad, "in_out_quad": in_out_quad, "out_cubic": out_cubic,
           "in_out_cubic": in_out_cubic, "out_expo": out_expo, "out_back": out_back, "out_elastic": out_elastic}


def ease(name: str, x: float) -> float:
    fn = EASINGS.get(name)
    if not fn:
        raise ValueError(f"unknown easing '{name}' (available: {', '.join(EASINGS)})")
    return fn(clamp01(x))


def bezier(x: float, x1: float, y1: float, x2: float, y2: float) -> float:
    """CSS-style cubic-bezier easing (the format Alight Motion exports)."""
    x = clamp01(x)
    lo, hi = 0.0, 1.0
    for _ in range(24):
        mid = (lo + hi) / 2
        t = mid
        cx = 3 * t * (1 - t) ** 2 * x1 + 3 * t * t * (1 - t) * x2 + t ** 3
        if cx < x:
            lo = mid
        else:
            hi = mid
    t = (lo + hi) / 2
    return 3 * t * (1 - t) ** 2 * y1 + 3 * t * t * (1 - t) * y2 + t ** 3


def am_ease(spec: str | None):
    """Alight Motion easing string -> callable p->value, or None (linear/hard cut)."""
    if not spec:
        return None
    parts = spec.split()
    if parts[0] == "cubicBezier" and len(parts) == 5:
        x1, y1, x2, y2 = (float(v) for v in parts[1:])
        return lambda p: bezier(p, x1, y1, x2, y2)
    if parts[0] == "elastic":
        amp = float(parts[1]) if len(parts) > 1 else 0.5
        return lambda p: mix(p, out_elastic(p), min(1.0, amp * 2))  # elastic settle, amplitude-scaled
    return None

"""Country outlines for st-03 map-spotlight: Natural Earth 1:110m (public domain), equirectangular.
Downloaded by install.sh into $VVE_HOME/data/countries.geojson; a rounded blob is used if absent."""
from __future__ import annotations

import json
import math

from . import env

_cache = None


def load():
    global _cache
    if _cache is None:
        p = env.home() / "data" / "countries.geojson"
        _cache = json.load(open(p, encoding="utf-8")) if p.is_file() else {"features": []}
    return _cache


def find(name: str):
    name = (name or "").strip().lower()
    best, score = None, 0
    for f in load()["features"]:
        props = f.get("properties", {})
        for key in ("NAME", "ADMIN", "name", "admin"):
            v = str(props.get(key, "")).lower()
            if v and (v == name or name in v or v in name):
                s = 3 if v == name else (2 if name in v else 1)
                if s > score:
                    best, score = f, s
    return best


def rings(feature) -> list[list[tuple[float, float]]]:
    g = feature["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return [ring for poly in polys for ring in poly]


def project(rings, w, h, pad=0.12):
    """Project lon/lat rings to pixel polygons fitted to the frame (equirectangular, aspect kept)."""
    xs = [p[0] for r in rings for p in r]
    ys = [p[1] for r in rings for p in r]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sx = w * (1 - 2 * pad) / max(1e-6, (x1 - x0) * math.cos(math.radians((y0 + y1) / 2)))
    sy = h * (1 - 2 * pad) / max(1e-6, y1 - y0)
    s = min(sx, sy)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    out = []
    for r in rings:
        out.append([(w / 2 + (p[0] - cx) * math.cos(math.radians(cy)) * s, h / 2 - (p[1] - cy) * s) for p in r])
    return out

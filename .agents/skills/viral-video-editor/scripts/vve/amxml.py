"""Read Alight Motion XML exports (owner-supplied preset pack) into a compact design spec.

Alight Motion exports scenes as XML (1920x1080, keyframed transforms, per-character text effects,
long shadows, deep glow). This module is a **reader**: it never renders, it extracts the numbers the
`li-*` (long-form intro) and `dc-11` templates were built from. Downloaded XML files are untrusted
data: they are only parsed (xml.etree), never executed.

Timing note: AM keyframe `t` values are seconds inside the layer, and presets are typically ~1 s
patterns stretched over a longer scene. `norm_kfs()` re-maps each animated property onto a 0..1
window (first kf -> 0, last kf -> 1) so a template can re-time the pattern to any duration.

Usage:  python -m vve.amxml <file.xml>...        (prints JSON specs)
        from . import amxml; amxml.parse(path)
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET

FX_KEEP = {"offset", "angle", "start", "end", "phase", "overlap", "scale", "stretch", "alpha",
           "posx", "posy", "size", "strength", "color", "solidity", "fill", "shape", "seed", "tune"}


def _colour(v: str | None):
    """#AARRGGBB -> (r, g, b) + alpha fraction."""
    if not v or not v.startswith("#") or len(v) != 9:
        return None
    a, r, g, b = int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), int(v[7:9], 16)
    return {"rgb": [r, g, b], "alpha": round(a / 255, 3)}


def _kfs(node):
    out = []
    for kf in node.findall("kf"):
        out.append({"t": float(kf.get("t", 0)), "v": kf.get("v"), "e": kf.get("e") or None})
    return out


def _layer(el) -> dict:
    d = {"kind": el.tag, "label": el.get("label") or "", "start": float(el.get("startTime", 0) or 0),
         "end": float(el.get("endTime", 0) or 0)}
    tr = el.find("transform")
    if tr is not None:
        for node in tr:
            k = _kfs(node)
            if k:
                d[node.tag] = k
            elif node.get("value"):
                d[node.tag] = node.get("value")
    txt = el.find("content")
    if txt is not None and txt.text:
        d["text"] = txt.text
    for k in ("size", "font", "align", "wrapWidth", "fillType", "s"):
        if el.get(k):
            d[k] = el.get(k)
    for c in ("fillColor", "gradient"):
        node = el.find(c)
        if node is not None:
            if c == "fillColor" and node.get("value"):
                d["fill"] = _colour(node.get("value"))
                for kf in node.findall("kf"):
                    d.setdefault("fill_kfs", []).append({"t": float(kf.get("t", 0)), "v": _colour(kf.get("v"))})
            if c == "gradient":
                d["gradient"] = {"type": node.get("type"), "start": _colour(node.get("startColor")),
                                 "end": _colour(node.get("endColor")),
                                 "start_xy": [float(x) for x in (node.get("start") or "0,0").split(",")],
                                 "end_xy": [float(x) for x in (node.get("end") or "0,1").split(",")]}
    fx = []
    for eff in el.findall("effect"):
        e = {"id": eff.get("id", "").rsplit(".", 1)[-1], "props": {}}
        for p in eff.findall("property"):
            kfs = _kfs(p)
            if kfs:
                e["props"][p.get("name")] = kfs
            elif p.get("name") in FX_KEEP:
                v = p.get("value")
                if p.get("type") == "color":
                    e["props"][p.get("name")] = _colour(v)
                else:
                    try:
                        e["props"][p.get("name")] = float(v)
                    except (TypeError, ValueError):
                        e["props"][p.get("name")] = v
        if e["props"]:
            fx.append(e)
    if fx:
        d["effects"] = fx
    return d


def _walk(el, depth=0):
    """Flatten nested embedScenes into a layer list (groups become layers with children)."""
    out = []
    if el.tag in ("text", "shape") or (el.tag == "embedScene" and (el.find("transform") is not None or el.find(".//text") is not None)):
        out.append(_layer(el))
    for c in el:
        if c.tag in ("effect", "property", "transform", "fillColor", "gradient", "content", "shadow", "path-stroke", "bookmark"):
            continue
        out.extend(_walk(c, depth + 1))
    return out


def norm_kfs(kfs: list) -> list:
    """Re-map keyframe times onto 0..1 (first->0, last->1) so a ~1 s AM pattern can be re-timed."""
    if not kfs:
        return []
    ts = sorted(k["t"] for k in kfs)
    t0, t1 = ts[0], ts[-1]
    span = max(1e-6, t1 - t0)
    return [{"t": round((k["t"] - t0) / span, 4), "v": k["v"], "e": k["e"]} for k in kfs]


def parse(path: str) -> dict:
    root = ET.parse(path).getroot()  # parse only — AM XML is data, never executed
    scene = {"file": path.rsplit("/", 1)[-1], "title": root.get("title"), "width": int(root.get("width", 1920)),
             "height": int(root.get("height", 1080)), "fps": float(root.get("fps", 60)),
             "frames": float(root.get("totalTime", 0) or 0), "duration_s": round(float(root.get("totalTime", 0) or 0) / float(root.get("fps", 60)), 2)}
    layers = []
    for el in root:
        if el.tag in ("effect", "property", "transform", "fillColor", "gradient", "content", "shadow", "path-stroke", "bookmark"):
            continue
        for lyr in _walk(el):
            layers.append(lyr)
    # note: AM writes "text copy" layers (the stroke/shadow duplicate); they are kept — a copy with
    # effects carries the look, its plain twin is the fill layer.
    scene["layers"] = layers
    texts = [l for l in layers if l.get("text")]
    shapes = [l for l in layers if l["kind"] == "shape"]
    scene["summary"] = {"texts": [{"text": t["text"], "size": float(t.get("size", 0) or 0), "font": t.get("font", ""),
                                   "fill": t.get("fill"), "gradient": t.get("gradient"),
                                   "long_shadows": [e for e in t.get("effects", []) if e["id"] == "longshadow2"],
                                   "glow": next((e for e in t.get("effects", []) if "glow" in e["id"]), None),
                                   "char_anim": next((e for e in t.get("effects", []) if e["id"] == "texttransform"), None)} for t in texts],
                       "shapes": [{"label": s["label"], "fill": s.get("fill"), "scale": s.get("scale")} for s in shapes]}
    return scene


def main(argv):
    out = [parse(p) for p in argv[1:]]
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv)

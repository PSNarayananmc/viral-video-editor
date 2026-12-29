"""Validate a video brief and emit the three artefacts: designer-style prompt, MotionVid-shaped
request JSON, and viral-video-editor edit-plan selections.

brief.json = {
  "title": "Inboxa launch", "purpose": "launch-ad", "length_s": 20, "aspect": "9:16",
  "language": "en", "narration": true, "voice_tone": "friendly", "music": true, "sfx": false,
  "ai_video": "auto", "brand": {"name": "Inboxa", "description": "AI support inbox for SaaS",
             "primary_color": "#4A4AFF", "accent_color": "#F2D64B", "heading_font": "Inter", "body_font": "Inter",
             "visual_style": "clean SaaS, soft gradients"},
  "assets": [{"role": "import", "name": "logo.png", "url": "[placeholder]"}],
  "must_say": ["AI support inbox for SaaS teams"],
  "cta": "Start free", "words_per_second": 2.5,
  "scenes": [{"seconds": 3, "visual": "support inbox overflowing", "on_screen_text": "Inbox zero, every morning",
              "narration": "Your support inbox does not have to be a nightmare.", "motion": "kinetic headline",
              "template": "kt-01", "content": {"line1": "INBOX ZERO.", "line2": "EVERY MORNING."}}]
}
Usage: brief.py check|render <brief.json> <out-dir>   (plain Python 3.11+, no dependencies)
"""
from __future__ import annotations

import json
import sys

ASPECTS = ("16:9", "9:16", "1:1", "4:5")
PURPOSES = ("launch-ad", "explainer", "documentary-scene", "short-hook", "data-video", "brand-logo", "footage-edit")


def check(b: dict) -> list[str]:
    errs = []
    if not b.get("length_s") or b["length_s"] <= 0:
        errs.append("length_s (seconds) is required and must be > 0")
    if b.get("aspect") not in ASPECTS:
        errs.append(f"aspect must be one of {ASPECTS}")
    if b.get("purpose") not in PURPOSES:
        errs.append(f"purpose must be one of {PURPOSES}")
    scenes = b.get("scenes") or []
    if not scenes:
        errs.append("at least one scene is required")
    total = sum(float(s.get("seconds", 0)) for s in scenes)
    if scenes and abs(total - float(b.get("length_s", 0))) > 0.5:
        errs.append(f"scenes add up to {total:g}s but length_s is {b.get('length_s')}s")
    wps = float(b.get("words_per_second", 2.5))
    for i, s in enumerate(scenes):
        n = len((s.get("narration") or "").split())
        if b.get("narration", True) and n > float(s.get("seconds", 0)) * wps + 2:
            errs.append(f"scene {i + 1}: {n} narration words exceed the {float(s.get('seconds', 0)) * wps:.0f}-word budget for {s.get('seconds')}s")
        if len((s.get("on_screen_text") or "").split()) > 8:
            errs.append(f"scene {i + 1}: on-screen text longer than 8 words")
    if b.get("narration") and not any(s.get("narration") for s in scenes):
        errs.append("narration is on but no scene has a narration line")
    return errs


def designer_prompt(b: dict) -> str:
    b2 = dict(b); b2.pop("scenes", None)
    brand = b.get("brand", {})
    orient = {"9:16": " vertical", "4:5": " vertical", "16:9": " widescreen", "1:1": " square"}.get(b.get("aspect", ""), "")
    kind = b.get("purpose", "video").replace("-", " ")
    preposition = " for " if kind.endswith("ad") or kind.endswith("logo") else (" of " if b.get("purpose") == "explainer" and b.get("title") else " about ")
    lines = [f"Make a {b.get('length_s')} second{orient} {kind}{(preposition + b['title']) if b.get('title') else ''}"]
    lines[0] += "."
    lines.append("")
    if brand.get("visual_style"):
        lines.append(f"Style direction: {brand['visual_style']}.")
    if b.get("must_say"):
        lines.append("Must appear exactly as written: " + "; ".join(f"'{m}'" for m in b["must_say"]) + ".")
    lines += ["", "| # | Time | Visual | On-screen text | Narration | Motion | Template |", "|---|---|---|---|---|---|---|"]
    t = 0.0
    for i, s in enumerate(b.get("scenes", [])):
        d = float(s.get("seconds", 0))
        lines.append(f"| {i + 1} | {t:g}–{t + d:g}s | {s.get('visual', '')} | {s.get('on_screen_text', '')} | {s.get('narration', '')} | {s.get('motion', '')} | {s.get('template', '')} |")
        t += d
    lines += ["", "Show the preview before rendering; revisions in plain words."]
    return "\n".join(lines) + "\n"


def request_json(b: dict) -> dict:
    brand = b.get("brand", {})
    req = {"prompt": designer_prompt(b).split("\n")[0], "model": b.get("model", "miltos-6"), "enhance_prompt": bool(b.get("enhance_prompt", False)),
           "duration": int(b.get("length_s", 0)), "aspect_ratio": b.get("aspect"), "narration": bool(b.get("narration", True)),
           "narration_language": b.get("language", "en"), "music": bool(b.get("music", True)), "sfx": bool(b.get("sfx", False)),
           "ai_video": b.get("ai_video", "auto"), "storyboard": bool(b.get("storyboard", True)), "on_screen_text": bool(b.get("on_screen_text", True)),
           "plan": True, "self_review": True, "render": False}
    if brand:
        req["brand_settings"] = {k: brand[k] for k in ("primary_color", "secondary_color", "accent_color", "heading_font", "body_font", "visual_style", "brand_name", "brand_description") if brand.get(k)}
    if b.get("assets"):
        req["images"] = [{"url": a.get("url"), "role": a.get("role", "import"), "name": a.get("name")} for a in b["assets"] if a.get("url")]
    return req


def selections(b: dict) -> list[dict]:
    out, t = [], 0.0
    for s in b.get("scenes", []):
        d = float(s.get("seconds", 0))
        if s.get("template"):
            out.append({"template": s["template"], "start": round(t, 2), "end": round(t + d, 2), "content": s.get("content", {}), "reason": s.get("motion", "")})
        t += d
    return out


def main(argv=None) -> int:
    a = argv or sys.argv[1:]
    if len(a) != 3 or a[0] not in ("check", "render"):
        print(__doc__)
        return 2
    b = json.load(open(a[1], encoding="utf-8"))
    errs = check(b)
    for e in errs:
        print("ERROR:", e)
    if errs:
        return 1
    print(f"brief ok: {b['length_s']}s {b['aspect']} {b['purpose']}, {len(b['scenes'])} scenes")
    if a[0] == "render":
        import os
        os.makedirs(a[2], exist_ok=True)
        open(os.path.join(a[2], "prompt.md"), "w", encoding="utf-8").write(designer_prompt(b))
        json.dump(request_json(b), open(os.path.join(a[2], "motionvid-request.json"), "w"), indent=1)
        json.dump(selections(b), open(os.path.join(a[2], "edit-plan-selections.json"), "w"), indent=1)
        print(f"wrote prompt.md, motionvid-request.json, edit-plan-selections.json → {a[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

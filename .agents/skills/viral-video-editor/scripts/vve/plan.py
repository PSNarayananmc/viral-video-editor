"""Edit plans: the storyboard the user approves before any final render.

plan = { "version": 1, "source": <video>, "aspect": "9:16", "fps": 30,
         "scenes": [ { "id": "s1", "template": "dc-01", "start": 0.0, "end": 4.2, "content": {...}, "reason": "..." } ],
         "approval": { "approved": false, "hash": "<sha256 of scenes>" } }
Final renders through a plan are refused (exit 4) until `plan --approve` records approval and the
scenes have not changed since. Direct single-template renders remain available for previews."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import audio, env, faces, templates, verify

SCHEMA_DOC = "references/edit-plan-schema.md"


def _all_templates() -> dict:
    out = {}
    for p in sorted(templates.skill_templates_dir().rglob("*.json")):
        if p.name in ("schema.json", "index.json") or ".content." in p.name:
            continue
        d = templates.load_design(p)
        out[d["id"]] = (p, d)
    return out


def styles() -> dict:
    """The Edit Kit style presets (config/styles.json) — see docs/EDIT_KIT.md."""
    from . import env as _env
    return json.load(open(_env.skill_dir() / "config" / "styles.json", encoding="utf-8"))


def load_brand(brand: str) -> dict:
    """A client brand kit: ~/.local/share/viral-video-editor/brands/<name>/brand.json
    (template: references/brand-template.json), or a direct path to brand.json."""
    from . import env as _env
    p = Path(brand)
    if not p.is_file():
        p = _env.home() / "brands" / brand / "brand.json"
    if not p.is_file():
        raise ValueError(f"no brand kit '{brand}' (looked in {_env.home() / 'brands'}); "
                         "copy references/brand-template.json and fill it in")
    b = json.load(open(p, encoding="utf-8"))
    b["_path"] = str(p)
    return b


# design palette key -> semantic colour in a style / brand palette
_SEMANTIC = {"text": "text", "text_color": "text", "ink": "text", "ink_color": "text",
             "accent": "accent", "accent_color": "accent", "highlight": "accent", "glow_rgb": "accent",
             "background": "bg", "bg": "bg", "panel": "bg"}


def _apply_palette(content: dict, design: dict, palette: dict, log=print) -> None:
    """Override a scene's template colours with the style/brand palette (never dc-12's kit ink,
    never keys the user already set; only keys the design itself defines)."""
    if design["id"] == "dc-12" or "colors" in content:
        return
    over = {}
    for key in design.get("palette", {}):
        sem = _SEMANTIC.get(key)
        if sem and sem in palette:
            over[key] = palette[sem]
    if over:
        content.setdefault("colors", {}).update(over)


def recommend(niche: str = "", log=print) -> list[dict]:
    log("  PRIORITY — pick an Edit Kit style first (plan --action build --style <id>);\n"
        "  colours come from --brand <client> or scripts/theme (footage). The style sets palette,\n"
        "  grade, zoom, cut and SFX policy on top of the Creator Kit treatment:\n")
    for sid, st in styles().items():
        log(f"    {st['name']:22s} --style {sid:20s} {st['use']}")
    log("\n  captions default to dc-12 (Creator Kit Captions); `--no-kit` drops the kit treatment.\n"
        "  Templates for everything the styles don't cover (pick by looking at the previews):\n")
    kws = [k for k in niche.lower().replace("-", " ").split() if k]
    rows = []
    for tid, (p, d) in sorted(_all_templates().items()):
        tags = " ".join(d.get("niches", []) + [d["category"], d["name"]]).lower()
        score = sum(1 for k in kws if k in tags)
        if not kws or score:
            rows.append({"id": tid, "name": d["name"], "category": d["category"], "score": score, "reference": (d.get("reference", {}).get("urls") or [""])[0], "description": d.get("description", "")[:110]})
    rows.sort(key=lambda r: (-r["score"], r["id"]))
    for r in rows[:40]:
        log(f"  {r['id']:6s} {r['name']:26s} [{r['category']}] {r['reference']}\n         {r['description']}")
    return rows


def _auto_content(design: dict, words: list[dict], provided: dict, t0: float, t1: float, keywords: list[str]) -> dict:
    """Fill the content schema from the transcript; explicit `provided` keys win. Never invents text."""
    schema = design.get("content_schema", {})
    req = schema.get("required", [])
    props = schema.get("properties", {})
    content = dict(provided or {})
    in_range = [dict(w, start=round(w["start"] - t0, 3), end=round(w["end"] - t0, 3)) for w in words if t0 <= w["start"] < t1]
    text = " ".join(w["text"] for w in in_range).strip()
    sents = [s.strip() for s in __import__("re").split(r"(?<=[.!?।])\s+", text) if s.strip()]
    kw = {k.lower() for k in keywords}
    for key in req:
        if key in content and content[key] not in (None, "", []):
            continue
        if key == "words":
            for w in in_range:
                if w["text"].lower().strip(".,!?") in kw:
                    w.setdefault("emphasis", "accent")
            item_props = props.get("words", {}).get("items", {}).get("properties", {})
            if "w" in item_props:  # prototype-style schema: {w, start, end, emphasis: bool}
                content["words"] = [{"w": w["text"], "start": w["start"], "end": w["end"], **({"emphasis": True} if w.get("emphasis") else {})} for w in in_range]
            else:
                content["words"] = in_range
        elif key in ("text", "quote", "headline", "comment", "question", "label"):
            content[key] = text
        elif key in ("lines",):
            content[key] = sents or [text]
        elif key == "title" and "items" in req:
            content["title"] = sents[0] if sents else ""
        elif key == "items":
            content["items"] = [{"label": s} for s in (sents[1:] or sents)]
        elif key == "steps":
            content["steps"] = [{"label": s} for s in sents]
        elif key in ("name", "word", "place", "left", "right", "day", "value", "options", "points", "events", "a", "b"):
            if key not in content:
                raise ValueError(f"template {design['id']} needs '{key}' in the content; it cannot be derived from speech — provide it in the selection")
    if "author" in req and "author" not in content:
        content["author"] = ""
    templates._validate(content, design["content_schema"], "content for template " + design["id"])
    return content


def build(source: str, transcript_path: str, selections: list[dict], out: str, aspect: str = "9:16", fps: float = 30,
          faces_path: str | None = None, platform: str = "all", kit: bool = True, style: str | None = None,
          brand: str | None = None, theme_path: str | None = None, log=print) -> dict:
    tr = json.load(open(transcript_path, encoding="utf-8"))
    words = tr.get("words", [])
    from . import analyze
    an = analyze.analyze(tr)
    keywords = [k["word"] for k in an["keywords"][:6]]
    fc = json.load(open(faces_path, encoding="utf-8")) if faces_path else {"boxes": []}
    tpl = _all_templates()
    scenes = []
    for i, sel in enumerate(selections):
        tid = sel["template"]
        if tid not in tpl:
            raise ValueError(f"unknown template '{tid}' (not in templates/)")
        design = tpl[tid][1]
        t0, t1 = float(sel["start"]), float(sel["end"])
        content = _auto_content(design, words, sel.get("content", {}), t0, t1, keywords)
        anchor = faces.caption_anchor(fc, t0, t1, platform)
        if fc.get("boxes") and "anchor_y" in design.get("content_schema", {}).get("properties", {}) and "anchor_y" not in content:
            content["anchor_y"] = anchor["anchor_y"]  # face-aware caption height for caption templates
        scenes.append({"id": f"s{i + 1}", "template": tid, "template_name": design["name"], "start": t0, "end": t1,
                       "content": content, "reason": sel.get("reason", ""), "caption_anchor": anchor})
    plan = {"version": 1, "source": str(source), "aspect": aspect, "fps": fps, "scenes": scenes,
            "approval": {"approved": False, "hash": _hash(scenes)}}
    # Edit Kit first: a style policy always applies (its own default when none was chosen)
    if kit and not style and not theme_path and not brand:
        style = "talking-head"
        log("[plan] no --style given — using the Edit Kit default 'talking-head' "
            "(pick one: `plan --action recommend` lists all 11)")
    st = styles().get(style) if style else None
    if style and not st:
        raise ValueError(f"unknown style '{style}' (see config/styles.json: {', '.join(styles())})")
    bd = load_brand(brand) if brand else None
    th = json.load(open(theme_path, encoding="utf-8")) if theme_path else None
    palette = dict((st or {}).get("palette", {}))
    if th:  # theme from the footage (scripts/theme) overrides the preset colours…
        palette.update({k: v for k, v in (("text", th.get("theme", {}).get("text")),
                                          ("accent", th.get("theme", {}).get("accent")),
                                          ("negative", th.get("theme", {}).get("negative"))) if v})
    if bd:  # …and the client's brand overrides every preset colour (one video = one brand)
        palette.update({k: v for k, v in (bd.get("colors") or {}).items() if v})
    if st or bd or th:
        name = (st or {}).get("name") or (bd or {}).get("name") or (th or {}).get("style") or brand or "from the footage"
        plan["style"] = {"id": style, "name": name, "brand": (bd or {}).get("name"), "theme": bool(th)}
    if kit:  # the Creator Edit Kit treatment — use this first; style/brand and selections override any part
        grade_default = (st or {}).get("grade") or "clean-natural"
        transition_default = (st or {}).get("transition", "flash-quick")  # None style -> no flash (smooth zooms instead)
        zoom_amount = float((st or {}).get("zoom", {}).get("amount", 0.08))
        sfx_policy = (st or {}).get("sfx", "sparse")
        for i, s in enumerate(scenes):
            s["grade"] = selections[i].get("grade") or grade_default
            if palette:
                _apply_palette(s["content"], tpl[s["template"]][1], palette, log=log)
            if selections[i].get("zoom"):
                s["zoom"] = selections[i]["zoom"]
            elif i == 0:  # kit zoom punch on the hook, centred on the face when we know one
                in0 = [b for b in fc.get("boxes", []) if s["start"] <= b["t"] <= min(s["end"], s["start"] + 2.5)]
                cx = sum((b["x0"] + b["x1"]) / 2 for b in in0) / len(in0) if in0 else 0.5
                cy = sum((b["y0"] + b["y1"]) / 2 for b in in0) / len(in0) if in0 else 0.42
                s["zoom"] = {"t0": 0.0, "amount": zoom_amount, "cx": round(cx, 3), "cy": round(cy, 3)}
            if i > 0:
                s["transition"] = selections[i].get("transition") or transition_default
        music_gain = 0.35  # Edit Kit doctrine: the bed sits far under the voice; the duck takes the rest
        sfx = [{"at": 0.0, "name": "whoosh fast", "gain": 0.8}]
        if sfx_policy == "dense":  # vertical looks: a whoosh on every cut, at the cut frame
            t_out = 0.0
            for s in scenes[:-1]:
                t_out += s["end"] - s["start"]
                sfx.append({"at": round(t_out, 2), "name": "whoosh fast", "gain": 0.7})
        plan["audio"] = {"music": {"track": "late-night-build", "gain": music_gain, "duck_to": 0.18}, "sfx": sfx}
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(plan, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    _markdown(plan, out[:-5] + ".md")
    log(f"[plan] {len(scenes)} scene(s) written to {out} — show the storyboard to the user and wait for approval")
    return plan


def _hash(scenes) -> str:
    return hashlib.sha256(json.dumps(scenes, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def _markdown(plan: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Storyboard — {os.path.basename(plan['source'])} ({plan['aspect']})\n\n")
        if plan.get("style"):
            s = plan["style"]
            bits = [f"**Style: {s['name']}**"]
            if s.get("brand"):
                bits.append(f"brand: **{s['brand']}**")
            if s.get("theme"):
                bits.append("theme: from the footage")
            f.write(" · ".join(bits) + "\n\n")
        f.write("| # | Time | Template | Layout | Kit treatment | Content | Why |\n|---|---|---|---|---|---|---|\n")
        for s in plan["scenes"]:
            c = s["content"]
            shown = " ".join(w.get("text", w.get("w", "")) for w in c.get("words", []))[:80] if "words" in c else " / ".join(str(v) for v in list(c.values())[:2])[:80]
            kit_bits = [f"grade {s.get('grade')}"]
            if s.get("zoom"):
                kit_bits.append(f"zoom punch {int(s['zoom'].get('amount', 0.08) * 100)}% at face")
            if s.get("transition"):
                kit_bits.append(f"{s['transition']} on the cut")
            f.write(f"| {s['id']} | {s['start']:.1f}–{s['end']:.1f}s | {s['template']} {s['template_name']} | captions at {s['caption_anchor']['anchor_y']:.2f} of height ({s['caption_anchor']['reason']}) | {', '.join(kit_bits)} | {shown} | {s['reason']} |\n")
        if plan.get("audio"):
            m = plan["audio"].get("music", {})
            f.write(f"\nKit sound: music bed **{m.get('track')}** (gain {m.get('gain')}, ducked under the voice)"
                    f" + {len(plan['audio'].get('sfx', []))} SFX cue(s).\n")
        f.write("\nApproval: **not approved** — run `plan --approve <edit-plan.json>` only after the user agrees.\n")


def approve(path: str, log=print) -> dict:
    plan = json.load(open(path, encoding="utf-8"))
    plan["approval"] = {"approved": True, "hash": _hash(plan["scenes"]), "approved_at": __import__("datetime").datetime.now().isoformat(timespec="seconds")}
    json.dump(plan, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    log(f"[plan] approved: {path}")
    return plan


def is_approved(plan: dict) -> tuple[bool, str]:
    ap = plan.get("approval", {})
    if not ap.get("approved"):
        return False, "plan not approved"
    if ap.get("hash") != _hash(plan["scenes"]):
        return False, "scenes changed after approval — approve again"
    return True, "approved"


def render_plan(path: str, output: str, preview: bool = False, stats_path: str | None = None, log=print) -> dict:
    from . import render as R
    import argparse
    plan = json.load(open(path, encoding="utf-8"))
    ok, why = is_approved(plan)
    if not ok and not preview:
        raise env.NotApproved(why)
    log(f"[plan] rendering {len(plan['scenes'])} scene(s) ({'preview' if preview else 'final'}) — {why}")
    tpl = _all_templates()
    clips = []
    with tempfile.TemporaryDirectory(prefix="vve-plan-") as td:
        for s in plan["scenes"]:
            design_path, design = tpl[s["template"]]
            cpath = os.path.join(td, f"{s['id']}.content.json")
            json.dump(s["content"], open(cpath, "w", encoding="utf-8"), ensure_ascii=False)
            out = os.path.join(td, f"{s['id']}.mp4")
            ns = argparse.Namespace(template=str(design_path), content=cpath, input=plan["source"], output=out, preview=preview,
                                    aspect=plan["aspect"], fps=plan["fps"], start=s["start"], end=s["end"], stats=None, skip_audio=True,
                                    grade=s.get("grade"), zoom=s.get("zoom"), transition=s.get("transition"))
            R.render(ns)
            clips.append(out)
        lst = os.path.join(td, "list.txt")
        with open(lst, "w") as f:
            for c in clips:
                f.write(f"file '{c}'\n")
        os.makedirs(os.path.dirname(os.path.abspath(output)) or ".", exist_ok=True)
        r = subprocess.run([env.ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", output],
                           capture_output=True, text=True, env=env.subprocess_env())
        if r.returncode != 0:
            raise RuntimeError(f"concat failed: {r.stderr[-400:]}")
    result = {"output": output, "scenes": len(clips), "preview": preview}
    if not preview:
        if plan.get("audio"):
            from . import sound
            sound.mix(output, plan["audio"], log=log)  # kit music bed + SFX cues, then re-normalise
        result["audio"] = audio.normalize(output, log=log)
    result["verify"] = verify.verify(output, log=log)
    if stats_path:
        json.dump(result, open(stats_path, "w"), indent=1)
    return result


def deliver(plan_path: str, final: str, out_dir: str, log=print) -> dict:
    plan = json.load(open(plan_path, encoding="utf-8"))
    ok, why = is_approved(plan)
    if not ok:
        raise env.NotApproved(why)
    from . import analyze
    name = Path(plan["source"]).stem
    out = os.path.join(out_dir, name)
    os.makedirs(out, exist_ok=True)
    target = os.path.join(out, f"{name}.mp4")
    shutil.copyfile(final, target)
    cover = os.path.join(out, "cover.jpg")
    hook = plan["scenes"][0]
    subprocess.run([env.ffmpeg(), "-v", "error", "-y", "-ss", str(min(2.0, (hook["end"] - hook["start"]) / 2)), "-i", target, "-frames:v", "1", "-q:v", "2", cover], env=env.subprocess_env())
    shutil.copyfile(plan_path, os.path.join(out, "edit-plan.json"))
    tr = json.load(open(plan_path, encoding="utf-8"))
    words = [w.get("text", w.get("w", "")) for s in plan["scenes"] for w in s["content"].get("words", [])]
    an = analyze.analyze({"words": [{"text": w, "start": 0, "end": 0} for w in words] or {"words": []}})
    tags = [k["word"] for k in an["keywords"][:5]]
    with open(os.path.join(out, "suggestions.md"), "w", encoding="utf-8") as f:
        f.write(f"# {name}\n\nTemplates: {', '.join(sorted({s['template'] for s in plan['scenes']}))}\n\n")
        f.write("Title, caption and hashtags are **suggestions for the agent to write** from the transcript — they are not generated automatically.\n\n")
        f.write("Keywords seen in the plan: " + ", ".join(f"#{t}" for t in tags) + "\n")
    log(f"[deliver] {out}/ ({name}.mp4, cover.jpg, edit-plan.json, suggestions.md)")
    return {"dir": out, "file": target}

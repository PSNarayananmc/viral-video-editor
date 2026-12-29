"""Writes the 77 remaining template design files + example content from compact specs.

Each design file is the real, validated template (templates/schema.json); renderers read the
`animation` map by name. Re-run after editing a spec:  python scripts/dev/build_designs.py
"""
import json
import re
import sys
from pathlib import Path

SK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SK / "scripts"))
CAT = {t["title"].strip().lower(): t for t in json.load(open(SK / "docs/research/motionvid_catalog.json"))["templates"]}
ROWS = {}
for line in open(SK / "docs/TEMPLATE_MAP.md"):
    m = re.match(r"\| (kt|dc|ci|tr|st|gm|pc|ed|sm|in|mi|ex)-(\d\d) \| ([a-z0-9-]+) \| (.*?) \| (.*?) \| [ETX] \|", line)
    if m:
        ROWS[f"{m[1]}-{m[2]}"] = {"name": m[3], "desc": m[4], "refs": [r.strip() for r in m[5].split(";") if r.strip() and not r.strip().lower().startswith("independent")], "cls": re.search(r"\| ([ETX]) \|", line).group(1)}
DIRS = {"kt": "kinetic-typography", "dc": "dynamic-captions", "ci": "cinematic", "tr": "transitions", "st": "documentary-storytelling", "gm": "gaming-esports",
        "pc": "podcast", "ed": "educational", "sm": "social-media", "in": "infographics", "mi": "minimalist", "ex": "experimental"}
MEAS = json.load(open(SK / "docs/research/preview_measurements.json"))


def ref_urls(titles):
    urls, found = [], []
    for ttl in titles:
        t = CAT.get(ttl.lower()) or next((c for k, c in CAT.items() if ttl.lower() in k), None)
        if t:
            urls.append(t["url"]); found.append(t["title"])
    return found, urls


# ---- content schema builders ----
def S(**props):
    req = props.pop("_req", [next(iter(props))])
    return {"type": "object", "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"}, "colors": {"type": "object", "additionalProperties": {"type": "string", "pattern": "^#[0-9A-Fa-f]{6}$"}}, **props},
            "required": [k for k in req if k in props]}


TEXT = S(text={"type": "string", "minLength": 1}, subtitle={"type": "string"})
LINES = S(lines={"type": "array", "items": {"type": "string"}, "minItems": 1}, title={"type": "string"}, subtitle={"type": "string"})
WORDS = S(words={"type": "array", "items": {"type": "object", "required": ["text", "start", "end"], "properties": {"text": {"type": "string"}, "start": {"type": "number"}, "end": {"type": "number"}, "emphasis": {"type": "string", "enum": ["accent", "strong", "box", "cross", "replace"]}}}}, minItems={"type": "integer"}, max_per_chunk={"type": "integer"})
STAT = S(value={"type": "number"}, start_value={"type": "number"}, prefix={"type": "string"}, suffix={"type": "string"}, decimals={"type": "integer"}, label={"type": "string"}, sublabel={"type": "string"}, note={"type": "string"})
NAME = S(name={"type": "string"}, role={"type": "string"}, tag={"type": "string"})
QUOTE = S(quote={"type": "string"}, author={"type": "string"}, role={"type": "string"}, highlight={"type": "array", "items": {"type": "string"}}, accent_words={"type": "array", "items": {"type": "string"}})
ITEMS = S(title={"type": "string"}, subtitle={"type": "string"}, items={"type": "array", "items": {"type": "object", "properties": {"label": {"type": "string"}, "value": {"type": "number"}, "sub": {"type": "string"}, "note": {"type": "string"}}, "required": ["label"]}}, unit={"type": "string"}, left={"type": "string"}, right={"type": "string"})
STEPS = S(title={"type": "string"}, steps={"type": "array", "items": {"type": "object", "properties": {"label": {"type": "string"}, "sub": {"type": "string"}}, "required": ["label"]}}, subtitle={"type": "string"}, footer={"type": "string"})


def spec(id_, renderer, family, weight, palette, anim, content, example, duration=4.0, aspects=("9:16", "16:9", "1:1"), case=None, obs="", story=None, ease=None, layers=None, sound=None, desc=None, extra_typo=None, niches=None):
    r = ROWS[id_]
    found, urls = ref_urls(r["refs"])
    meas = [MEAS[CAT[t.lower()]["id"]] for t in found if t.lower() in CAT and CAT[t.lower()]["id"] in MEAS]
    obs = obs or (f"Measured 2026-12-29 from the public preview(s) {found}: " + "; ".join(f"{m['title']} {m['duration']:.1f} s, border colour {tuple(m['bg_mid'])}, {'light' if m['light'] else 'dark'}" for m in meas) if meas else "Independent design (no MotionVid template); derived from the studied patterns.")
    d = {
        "schema_version": 1, "id": id_, "name": r["name"].replace("-", " ").title(), "category": DIRS[id_[:2]], "version": "1.0.0",
        "description": r["desc"] + (". " + desc if desc else ""),
        "reference": {"site": "MotionVid" if urls else "independent", "titles": found, "urls": urls, "observations": obs},
        "research": {"classification": r["cls"], "date": "2026-12-29"},
        "niches": niches or ["all short-form"],
        "aspects": list(aspects), "duration": {"min": round(duration * 0.6, 1), "default": duration, "max": round(duration * 3, 1)},
        "typography": {"family": family, "weight": weight, "case": case or "asis", **(extra_typo or {})},
        "palette": palette, "animation": anim, "timing": {"fps": 30, "default_duration": duration},
        "easing": ease or {"default": "out_expo"}, "transition": {"in": "cut", "out": "cut"},
        "layers": layers or {"graphics": "Pillow RGBA layer", "ass": None, "video": "none"},
        "sound_effects": sound or [],
        "rendering": {"renderer": renderer},
        "customization": [{"slot": "text fields", "type": "see content_schema", "description": "words and numbers"}, {"slot": "colors.*", "type": "colour", "description": "override any palette key"}],
        "storyboard": story or [{"t": 0.0, "beat": "background"}, {"t": 0.3, "beat": "elements enter"}, {"t": duration - 1.0, "beat": "hold"}],
        "preview": {"reference_preview": urls[0] if urls else None},
        "content_schema": content,
    }
    return d, example


SPECS = {}
P = lambda **k: k  # palette shorthand

# ---------------- kinetic typography ----------------
SPECS["kt-02"] = spec("kt-02", "kt02_blur_wheel", "Inter", "semibold", P(text="#FFFFFF", background="#0B0B0F", dim="#6E6E78"),
    {"portrait_scale": 1.3, "font_start": 0.075, "blur_prev": 7, "blur_next": 10, "row_gap": 1.55, "hold": 1.1, "arrow_gap": 0.5, "enter": 0.45}, LINES,
    {"lines": ["Clarity", "Focus", "Design", "Content", "Launch", "Scale"], "topic": "creative process"}, 4.0, obs="Stack of three words; off-focus rows blurred and dim, active word sharp with an arrow; wheel advances ~every 1.1 s.")
SPECS["kt-03"] = spec("kt-03", "kt03_marquee_rows", "Anton", "regular", P(text="#FFFFFF", background="#0A0A0A", accent="#C9F227", dim="#3A3A3A"),
    {"portrait_scale": 1.0, "rows": 6, "row_h": 0.09, "speed": 0.22, "word_gap": 0.25, "final_start": 2.3, "final_size": 0.26}, TEXT,
    {"text": "LAUNCH", "topic": "product launch"}, 4.0, case="upper", obs="Six rows of repeated words in mixed weights/colours scroll in alternating directions, then condense into one giant lime word.")
SPECS["kt-04"] = spec("kt-04", "kt04_gradient_reveal", "Inter", "medium", P(text="#5A5A66", background="#050508", gradient_a="#E8388A", gradient_b="#7A4DE8"),
    {"portrait_scale": 1.7, "font_start": 0.052, "reveal_start": 0.5, "reveal_end": 3.0, "max_width": 0.8}, TEXT,
    {"text": "The boundaries between physical and digital continue to blur.", "topic": "technology"}, 4.0, obs="Small grey sentence turns pink-to-purple left to right behind a moving gradient over ~2.5 s.")
SPECS["kt-05"] = spec("kt-05", "kt05_magnifier", "Inter", "bold", P(text="#1B1B1F", background="#F1EFEA", dim="#B9B6AE"),
    {"portrait_scale": 1.3, "font_start": 0.17, "blur": 9, "lens_r": 0.09, "travel": 2.6, "sub_size": 0.028}, TEXT,
    {"text": "FOCUS", "subtitle": "See what everyone else misses", "topic": "focus"}, 4.0, case="upper", obs="Off-white card; big blurred grey word; a magnifier sweeps left to right leaving sharp black text inside the lens.")
SPECS["kt-06"] = spec("kt-06", "kt06_stretch_type", "Anton", "regular", P(text="#FFFFFF", background="#0B0B0B", accent="#B9F227"),
    {"portrait_scale": 1.25, "font_start": 0.2, "line_gap": 0.92, "accent_index": 1, "stretch_dur": 0.5, "stagger": 0.12}, LINES,
    {"lines": ["BEND", "THE", "RULES"], "topic": "mindset"}, 3.5, case="upper", obs="Three stacked condensed words; letters stretch vertically and snap back with elastic motion; middle word lime.")
SPECS["kt-07"] = spec("kt-07", "kt07_gravity_quote", "Source Serif 4", "regular", P(text="#F2EADF", background="#171311", accent="#E0913A", quote_mark="#D9B36B"),
    {"portrait_scale": 1.6, "font_start": 0.058, "line_gap": 1.35, "max_width": 0.8, "drop_word": 1, "drop_start": 1.6, "attribution_size": 0.022}, QUOTE,
    {"quote": "Every great story begins with one curious mind and a blank page.", "author": "Nadia Brooks", "accent_words": ["curious"], "topic": "storytelling"}, 4.0, obs="Dark paper; serif quote centred; one word falls in with gravity and turns orange; gold quote mark and small attribution.")
SPECS["kt-08"] = spec("kt-08", "kt08_scattered_letters", "Inter", "bold", P(text="#111111", background="#F3F0E6", accent="#E03B2F", blue="#3C5BE0", red="#D93A3A"),
    {"portrait_scale": 1.5, "font_start": 0.085, "scatter_dur": 1.1, "accent_index": -1, "max_width": 0.82}, TEXT,
    {"text": "Every piece falls into place", "topic": "teamwork"}, 4.0, obs="Off-white card; bold black sentence; letters fly in rotated and coloured from random positions, then settle; last word red underlined.")
SPECS["kt-09"] = spec("kt-09", "kt09_split_flap", "JetBrains Mono", "medium", P(text="#E8E8E8", background="#0F1114", panel="#15181D", ok="#4BD37A", warn="#F0B431", bad="#E2504A", header="#8A9099"),
    {"portrait_scale": 1.5, "rows": 4, "row_h": 0.085, "font_start": 0.045, "flip_dur": 0.5, "stagger": 0.25}, ITEMS,
    {"title": "DEPARTURES", "items": [{"label": "09:40  TOKYO", "sub": "ON TIME", "value": 1}, {"label": "10:15  LISBON", "sub": "BOARDING", "value": 2}, {"label": "10:55  NEW YORK", "sub": "ON TIME", "value": 1}, {"label": "11:20  SEOUL", "sub": "DELAYED", "value": 3}]}, 4.0, obs="Dark board titled DEPARTURES; four rows of monospace flights; status blocks flip in green/amber/red.")
SPECS["kt-10"] = spec("kt-10", "kt10_pixel_type", "VT323", "regular", P(text="#FF8DC6", background="#1A0E26", glow="#FF4FA8", sub="#9B7BB8"),
    {"portrait_scale": 1.3, "font_start": 0.24, "line_gap": 0.98, "glitch_dur": 0.9, "sub_size": 0.035, "stars": 40}, LINES,
    {"lines": ["HELLO", "2026"], "subtitle": "PRESS START", "topic": "new year"}, 4.0, case="upper", obs="Dark purple card with stars; pixel font in pink glow with RGB-split glitch; tiny 'PRESS START' line.")

# ---------------- dynamic captions ----------------
SPECS["dc-02"] = spec("dc-02", "dc02_boxed_keywords", "Poppins", "bold", P(text="#FFFFFF", background="#000000", box="#3B45D6", underline="#F2D64B", bar="#000000"),
    {"portrait_scale": 1.9, "font_start": 0.042, "line_gap": 1.22, "max_width": 0.8, "bar_alpha": 0.55, "bar_pad": 0.05}, WORDS,
    {"words": [{"text": "SMALL", "start": 0.3, "end": 0.6, "emphasis": "box"}, {"text": "TEAMS", "start": 0.6, "end": 0.9, "emphasis": "box"}, {"text": "SHIP", "start": 0.9, "end": 1.2}, {"text": "FASTER", "start": 1.5, "end": 1.8}, {"text": "WHEN", "start": 1.8, "end": 2.0}, {"text": "THEY", "start": 2.0, "end": 2.3}, {"text": "FOCUS", "start": 2.6, "end": 2.9}, {"text": "ON", "start": 2.9, "end": 3.0}, {"text": "ONE", "start": 3.0, "end": 3.3, "emphasis": "accent"}, {"text": "PROBLEM", "start": 3.6, "end": 3.95}, {"text": "AT", "start": 3.95, "end": 4.1}, {"text": "A", "start": 4.1, "end": 4.2}, {"text": "TIME.", "start": 4.2, "end": 4.6, "emphasis": "accent"}], "max_per_chunk": 14}, 5.0, aspects=("9:16", "16:9"), case="upper", obs="Uppercase bold white caption block on a translucent black rounded bar; keywords in a blue box, others underlined yellow.")
SPECS["dc-03"] = spec("dc-03", "dc03_typed_highlight", "Inter", "regular", P(text="#111111", background="#FFFFFF", box="#2F6BFF", corner="#D0D0D0"),
    {"portrait_scale": 1.8, "font_start": 0.075, "cps": 12, "highlight_last": 1, "page_turn": 1}, TEXT,
    {"text": "Let's choose a style", "topic": "styles"}, 4.0, obs="White page; sentence types on in regular sans; the final word gets a blue box with white text; page corner lifts.")
SPECS["dc-04"] = spec("dc-04", "dc04_word_pop", "Poppins", "extrabold", P(text="#FFFFFF", background="#000000", accent="#F2D64B"),
    {"portrait_scale": 1.7, "font_start": 0.11, "pop_dur": 0.28, "hold_scale": 1.0}, WORDS,
    {"words": [{"text": "STOP", "start": 0.3, "end": 0.8, "emphasis": "accent"}, {"text": "SCROLLING", "start": 0.9, "end": 1.6}, {"text": "START", "start": 1.9, "end": 2.3, "emphasis": "accent"}, {"text": "CREATING", "start": 2.4, "end": 3.2}], "max_per_chunk": 1}, 3.6, aspects=("9:16",), case="upper", obs="Independent variation of Word by Word Captions: one word per beat pops to full centre and exits by zoom.")
SPECS["dc-05"] = spec("dc-05", "dc05_marker_list", "Source Serif 4", "semibold", P(text="#2B2B2B", background="#F4EFE5", dim="#9A948A", box="#111111", highlight="#F5E04A"),
    {"portrait_scale": 1.9, "font_start": 0.055, "line_gap": 1.7, "type_dur": 0.9, "box_dur": 0.8, "author_size": 0.022}, ITEMS,
    {"title": "", "items": [{"label": "The first moan"}, {"label": "The breath"}, {"label": "The comeback"}, {"label": "What happens next"}], "subtitle": "Maya Chen"}, 5.0, obs="Aged paper; faint serif list; each line becomes active: black box with white text, then yellow highlight.")
SPECS["dc-06"] = spec("dc-06", "dc06_circled_quote", "Source Serif 4", "semibold", P(text="#2A2A2A", background="#F4EFE5", dim="#B9B3A8", mark="#D23B2F"),
    {"portrait_scale": 1.9, "font_start": 0.045, "line_gap": 1.5, "type_dur": 2.4, "author_size": 0.02, "circle_width": 4}, QUOTE,
    {"quote": "The teams that win are not the ones with the biggest budget; they are the ones that move very, very fast. Listen to what people actually do.", "author": "Maya Chen", "highlight": ["biggest budget", "very, very fast"], "topic": "speed"}, 5.0, obs="Aged paper; serif paragraph typed on; phrases get a hand-drawn red circle / underline; small attribution.")
SPECS["dc-07"] = spec("dc-07", "dc07_crossout_replace", "Poppins", "bold", P(text="#FFFFFF", background="#000000", mark="#FF4B3A"),
    {"portrait_scale": 1.8, "font_start": 0.09, "line_gap": 1.15, "cross_dur": 0.4, "replace_delay": 0.5}, ITEMS,
    {"title": "", "items": [{"label": "Post", "sub": ""}, {"label": "every", "sub": "cross"}, {"label": "day", "sub": ""}], "subtitle": "once a day"}, 4.0, aspects=("9:16",), obs="Footage; stacked bold white words at centre-left; one word gets a red strike and scribble, then a circled replacement.")
SPECS["dc-08"] = spec("dc-08", "dc08_caption_stack", "Inter", "semibold", P(text="#FFFFFF", background="#000000", bar="#000000", accent="#65EFAC"),
    {"portrait_scale": 2.1, "font_start": 0.052, "line_gap": 1.3, "max_lines": 3, "bar_alpha": 0.5, "shift_dur": 0.3}, WORDS,
    {"words": [{"text": "Three", "start": 0.3, "end": 0.6}, {"text": "lines", "start": 0.6, "end": 0.9}, {"text": "stay", "start": 0.9, "end": 1.2}, {"text": "on", "start": 1.2, "end": 1.35}, {"text": "screen", "start": 1.35, "end": 1.8}, {"text": "while", "start": 2.1, "end": 2.4}, {"text": "new", "start": 2.4, "end": 2.6, "emphasis": "accent"}, {"text": "ones", "start": 2.6, "end": 2.9}, {"text": "push", "start": 2.9, "end": 3.1}, {"text": "up", "start": 3.1, "end": 3.3, "emphasis": "accent"}], "max_per_chunk": 5}, 4.0, obs="Independent variation: a three-line stack of captions on translucent bars; new lines push old ones up.")
SPECS["dc-09"] = spec("dc-09", "dc09_sentiment_colour", "Poppins", "semibold", P(text="#FFFFFF", background="#000000", accent="#F2D64B", positive="#65EFAC", negative="#FF6B6B"),
    {"portrait_scale": 2.2, "font_start": 0.1, "line_gap": 1.2, "max_per_chunk": 3}, WORDS,
    {"words": [{"text": "This", "start": 0.3, "end": 0.5}, {"text": "works", "start": 0.5, "end": 0.8, "emphasis": "accent"}, {"text": "but", "start": 1.1, "end": 1.3}, {"text": "that", "start": 1.3, "end": 1.5}, {"text": "fails", "start": 1.5, "end": 1.9, "emphasis": "strong"}], "max_per_chunk": 2}, 3.0, obs="Independent variation of Word by Word Captions: word colour follows sentiment (green positive, red negative, yellow key).")
SPECS["dc-10"] = spec("dc-10", "dc10_bilingual", "Inter", "semibold", P(text="#FFFFFF", background="#000000", bar="#000000", second="#C9C9C9"),
    {"portrait_scale": 2.0, "font_start": 0.05, "line_gap": 1.35, "bar_alpha": 0.45, "gap_em": 0.5}, S(lines={"type": "array", "items": {"type": "object", "required": ["text", "translation", "start", "end"], "properties": {"text": {"type": "string"}, "translation": {"type": "string"}, "start": {"type": "number"}, "end": {"type": "number"}}}}),
    {"lines": [{"text": "Skill beats luck every time.", "translation": "हर बार हुनर किस्मत से आगे निकलता है।", "start": 0.3, "end": 1.8}, {"text": "Keep showing up.", "translation": "लगातार आते रहो।", "start": 2.1, "end": 3.4}]}, 4.0, obs="Independent: two-line bilingual captions (original above, translation below on a translucent bar).")

# ---------------- cinematic ----------------
SPECS["ci-01"] = spec("ci-01", "ci01_cinematic_intro", "Source Serif 4", "regular", P(text="#E8E8E4", background="#06110F", accent="#9FB4C7"),
    {"portrait_scale": 1.3, "font_start": 0.045, "tracking": 0.5, "letter_stagger": 0.08, "line_w": 0.3, "line_dur": 0.6, "lower_start": 2.4}, NAME,
    {"name": "GENESIS", "role": "AN AURA FILM", "topic": "film intro"}, 4.5, case="upper", obs="Dark teal footage; letter-spaced serif title appears letter by letter; a navy lower-third tag follows.")
SPECS["ci-03"] = spec("ci-03", "ci03_lower_third", "Source Serif 4", "semibold", P(text="#FFFFFF", background="#000000", card="#1C1A16", gold="#C9A24C", sub="#CFC6B4"),
    {"portrait_scale": 1.3, "font_start": 0.07, "sub_size": 0.03, "card_pad": 0.05, "slide": 0.45, "y": 0.72}, NAME,
    {"name": "Alex Morgan", "role": "CO-FOUNDER, NORTHWIND", "topic": "interview"}, 4.0, case="title", obs="Black card with thin gold border; serif name and small letter-spaced role; slides in from the left.")
SPECS["ci-04"] = spec("ci-04", "ci04_documentary_quote", "Courier Prime", "regular", P(text="#1C1B19", background="#0E0E0E", paper="#F3EEE2", mark="#2B2A27"),
    {"portrait_scale": 1.35, "font_start": 0.042, "cps": 14, "line_gap": 1.55, "card_w": 0.78, "author_size": 0.02}, QUOTE,
    {"quote": "I went to the woods because I wished to live deliberately.", "author": "Henry David Thoreau", "topic": "documentary"}, 5.0, obs="Slightly rotated paper card on black; typewriter quote; large quote mark; attribution.")
SPECS["ci-05"] = spec("ci-05", "ci05_headline_reveal", "Source Serif 4", "bold", P(text="#111111", background="#D9C9A3", highlight="#F2D64B"),
    {"portrait_scale": 1.4, "font_start": 0.075, "strip_h": 1.75, "wipe_dur": 0.5, "line2_size": 0.045, "zoom": 0.06}, LINES,
    {"lines": ["Your Text Here", "A second line in smaller type"], "topic": "announcement"}, 4.0, obs="Sepia newspaper page zooming slowly; black text on yellow strips wipes in; second line smaller.")
SPECS["ci-06"] = spec("ci-06", "ci06_paper_strip_title", "Inter", "bold", P(text="#111111", background="#000000", strip="#F7F5EF", highlight="#F5D93A", mark="#E24A3B"),
    {"portrait_scale": 2.2, "font_start": 0.075, "line_gap": 1.2, "strip_pad": 0.2, "wipe_dur": 0.45, "blur": 14, "x": 0.08}, LINES,
    {"lines": ["The founder behind Northwind", "The full story"], "topic": "founder story"}, 4.0, layers={"graphics": "paper strips", "ass": None, "video": "gblur on footage"}, obs="Dark blurred footage; torn-paper strips carry bold text; the second strip is highlighted yellow; small red marks.")
SPECS["ci-07"] = spec("ci-07", "ci07_glitch_card", "Anton", "regular", P(text="#F2F2F2", background="#0A0C10", cyan="#34D3E6", red="#FF3B5C", sub="#5ED6E8"),
    {"portrait_scale": 1.35, "font_start": 0.16, "glitch_dur": 1.1, "sub_size": 0.028, "swap_at": 2.0, "block_h": 0.12}, LINES,
    {"lines": ["SIGNAL LOST", "BACK ONLINE"], "subtitle": "ERR 0x77 · reconnecting…|Link restored · 568 ▮", "topic": "glitch"}, 4.0, case="upper", obs="Heavy condensed headline with RGB-split glitch blocks; mono cyan status line; swaps to a second headline.")
SPECS["ci-08"] = spec("ci-08", "ci08_day_counter", "Anton", "regular", P(text="#F4F4F4", background="#141210", accent="#E08A2E", script="#FFFFFF", top="#1E1B18", bottom="#221F1B", bar="#E08A2E"),
    {"portrait_scale": 1.2, "font_start": 0.2, "script_size": 0.06, "timecode_size": 0.025, "perforation": 0.035, "day_pad": 2}, S(day={"type": "integer"}, label={"type": "string"}, total={"type": "integer"}, seconds={"type": "number"}),
    {"day": 5, "label": "moving to Lisbon", "total": 30, "seconds": 5, "topic": "vlog"}, 4.0, case="upper", obs="Film-strip perforations top and bottom; huge 'DAY 05'; handwritten label; dotted progress and timecode.")

# ---------------- transitions (independent unless noted) ----------------
SPECS["tr-01"] = spec("tr-01", "tr01_accent_wipe", "Inter", "bold", P(background="#F2D64B", accent="#111111"), {"wipe_dur": 0.45, "band_w": 0.35, "slide": 0.08}, TEXT, {"text": "NEXT", "topic": "section"}, 1.2, layers={"graphics": "accent band", "ass": None, "video": "xflow slide (optional)"}, ease={"wipe": "in_out_cubic"}, obs="Accent-coloured band wipes across; outgoing and incoming shots slide with it. Apply at a cut (clip 0.6 s either side).")
SPECS["tr-02"] = spec("tr-02", "tr02_split_slide", "Inter", "bold", P(background="#FFFFFF", accent="#111111"), {"split_dur": 0.5, "gap": 0.04}, S(topic={"type": "string"}), {"topic": "section"}, 1.2, obs="Two panels split from the centre revealing the next shot.")
SPECS["tr-03"] = spec("tr-03", "tr03_paper_tear", "Inter", "bold", P(background="#F3EEE2", accent="#111111"), {"tear_dur": 0.5, "jag": 0.03}, S(topic={"type": "string"}), {"topic": "section"}, 1.2, obs="Paper sheet tears along a jagged edge and slides away.")
SPECS["tr-04"] = spec("tr-04", "tr04_flap_flip", "JetBrains Mono", "medium", P(background="#0F1114", panel="#1A1D22", text="#F2F2F2"), {"rows": 6, "row_h": 0.11, "flip_dur": 0.6}, S(topic={"type": "string"}), {"topic": "section"}, 1.4, obs="Split-flap rows flip over to reveal the next shot between the panels.")
SPECS["tr-05"] = spec("tr-05", "tr05_glitch_cut", "Anton", "regular", P(background="#000000", text="#FFFFFF"), {"glitch_dur": 0.4, "slices": 12}, S(topic={"type": "string"}), {"topic": "section"}, 0.9, obs="RGB-split glitch with horizontal slice offsets for 0.4 s across a cut.")
SPECS["tr-06"] = spec("tr-06", "tr06_zoom_through", "Inter", "bold", P(background="#000000"), {"zoom_dur": 0.5, "scale": 3.0}, S(topic={"type": "string"}), {"topic": "section"}, 1.2, obs="Rapid zoom through a bright opening into the next shot.")
SPECS["tr-07"] = spec("tr-07", "tr07_whip_pan", "Inter", "bold", P(background="#000000"), {"pan_dur": 0.35, "blur": 20}, S(topic={"type": "string"}), {"topic": "section"}, 1.0, layers={"graphics": "motion streaks", "ass": None, "video": "horizontal motion blur"}, obs="Fast horizontal whip with motion blur between shots.")
SPECS["tr-08"] = spec("tr-08", "tr08_light_streak", "Inter", "semibold", P(background="#000000", streak="#F2C8A0", glow="#FFFFFF", icon="#6D4BD6", text="#FFFFFF"),
    {"portrait_scale": 1.2, "streak_dur": 0.6, "glow_start": 0.5, "text_start": 1.0, "icon_r": 0.05}, NAME,
    {"name": "Motionvid", "role": "", "topic": "logo"}, 2.5, obs="Light streaks draw toward the centre; glowing circle; icon and wordmark appear.")

# ---------------- documentary storytelling ----------------
SPECS["st-01"] = spec("st-01", "dc05_marker_list", "Source Serif 4", "semibold", P(text="#2B2B2B", background="#F4EFE5", dim="#9A948A", box="#111111", highlight="#F5E04A"),
    {"portrait_scale": 1.9, "font_start": 0.06, "line_gap": 1.7, "type_dur": 0.9, "box_dur": 0.8, "author_size": 0.022}, ITEMS,
    {"title": "", "items": [{"label": "The first moan"}, {"label": "The breath"}, {"label": "The comeback"}, {"label": "What happens next"}], "subtitle": "Maya Chen"}, 5.0, obs="Chapter list on aged paper; the active chapter is boxed black then highlighted yellow (shared renderer with dc-05).")
SPECS["st-02"] = spec("st-02", "st02_year_gauge", "Inter", "medium", P(text="#E8ECF5", background="#10162E", needle="#B7F23A", number="#FFFFFF"),
    {"portrait_scale": 1.3, "font_start": 0.05, "number_size": 0.22, "gauge_w": 0.6, "gauge_start": 0.5, "gauge_dur": 1.4, "count_dur": 1.2}, STAT,
    {"value": 2026, "label": "of viewers decide in", "decimals": 0, "topic": "statistics"}, 4.0, obs="Dark navy; a sentence at the top; lime speedometer arc sweeps; the number counts up.")
SPECS["st-03"] = spec("st-03", "st03_map_spotlight", "Inter", "semibold", P(text="#FFFFFF", background="#0B1A2A", land="#2E4A3A", glow="#F2B24C", sea="#0E2A3C"),
    {"portrait_scale": 1.2, "font_start": 0.04, "glow_dur": 1.6, "pin_drop": 0.5, "label": 1}, S(place={"type": "string"}, label={"type": "string"}, value={"type": "number"}, unit={"type": "string"}),
    {"place": "Italy", "label": "WELCOME TO ITALY", "topic": "map"}, 4.0, obs="Satellite map; golden glow traces and fills the country; a pin drops with a label. Needs a boundary outline (Natural Earth) for real countries.")
SPECS["st-04"] = spec("st-04", "st04_timeline_marker", "Inter", "semibold", P(text="#FFFFFF", background="#3B2E5A", chevron="#FFFFFF", label="#FFFFFF"),
    {"portrait_scale": 1.3, "font_start": 0.035, "chevron_h": 0.07, "stagger": 0.55, "slide": 0.4}, STEPS,
    {"title": "", "steps": [{"label": "Research", "sub": "01"}, {"label": "Strategy", "sub": "02"}, {"label": "Execution", "sub": "03"}, {"label": "Launch", "sub": "04"}]}, 4.0, obs="Purple-tinted footage; numbered chevrons slide in one by one with labels underneath.")
SPECS["st-05"] = spec("st-05", "st05_source_card", "Inter", "medium", P(text="#111111", background="#000000", panel="#FFFFFF", sub="#555555"),
    {"portrait_scale": 1.5, "font_start": 0.055, "panel_w": 0.3, "panel_x": 0.68, "panel_y": 0.08, "panel_h": 0.55, "item_size": 0.028, "stagger": 0.4}, ITEMS,
    {"title": "TO FIX", "items": [{"label": "Slide the melody"}, {"label": "Change the hook"}, {"label": "Re-record the vocals"}, {"label": "Fix the bass"}, {"label": "Add two layers"}, {"label": "Master it"}]}, 4.0, layers={"graphics": "frosted panel", "ass": None, "video": "gblur on footage"}, case="upper", obs="Blurred footage; frosted-glass side panel titled TO FIX with a bullet list that reveals line by line.")
SPECS["st-06"] = spec("st-06", "st06_reveal_list", "Anton", "regular", P(text="#111111", background="#F3EEE2", bar="#111111"),
    {"portrait_scale": 1.45, "font_start": 0.065, "title_size": 0.07, "line_gap": 1.6, "reveal_dur": 0.5, "stagger": 0.45}, ITEMS,
    {"title": "WHO GETS RICH OFF THE POOR", "items": [{"label": "TAX CREDIT SCAMMERS"}, {"label": "HOUSING"}, {"label": "CORPORATE MIDDLEMEN"}, {"label": "MERGED DENTISTS"}, {"label": "MEDICAID DENTISTS"}, {"label": "DIALYSIS CLINICS"}]}, 5.0, case="upper", obs="Off-white paper; heavy condensed title; numbered list where black bars uncover each line progressively.")
SPECS["st-07"] = spec("st-07", "st07_clipping_scan", "Source Serif 4", "bold", P(text="#111111", background="#E9E2D0", mark="#D23B2F", paper="#F3EEE2"),
    {"portrait_scale": 1.4, "font_start": 0.05, "zoom": 0.12, "circle_start": 1.4, "circle_dur": 0.8, "arrow_start": 0.6}, S(headline={"type": "string"}, body={"type": "string"}, highlight={"type": "string"}),
    {"headline": "$3 BILLION UTILITIES PROGRAM WILL SPEED WORK IN 1968, EXECUTIVES TELL MAYOR", "body": "Mayor Lindsay announced the program yesterday. The work will begin next month and continue through the year, officials said.", "highlight": "The work will begin next month", "topic": "newspaper"}, 4.5, obs="Sepia newspaper clipping zooming; red arrow and a hand-drawn circle annotate a paragraph.")
SPECS["st-08"] = spec("st-08", "st08_contrast_arrow", "Inter", "semibold", P(text="#FFFFFF", background="#000000", accent="#F2C14E", arrow="#FFFFFF"),
    {"portrait_scale": 1.4, "font_start": 0.065, "arrow_start": 0.8, "arrow_dur": 0.9, "right_start": 1.9}, S(left={"type": "string"}, right={"type": "string"}),
    {"left": "Busy work", "right": "Deep work", "topic": "productivity"}, 4.0, layers={"graphics": "labels + arrow", "ass": None, "video": "gblur on footage"}, obs="Blurred footage; 'Busy work' left, 'Deep work' right in colour; a hand-drawn white arrow arcs between them.")

# ---------------- gaming / esports ----------------
SPECS["gm-01"] = spec("gm-01", "gm01_kill_feed", "JetBrains Mono", "bold", P(text="#FFFFFF", background="#000000", panel="#1A1A1A", accent="#F2D64B", red="#FF5A5A"),
    {"portrait_scale": 1.9, "font_start": 0.032, "row_h": 0.07, "stagger": 0.6, "life": 3.0, "slide": 0.3, "x": 0.62}, S(events={"type": "array", "items": {"type": "object", "required": ["text"], "properties": {"text": {"type": "string"}, "tag": {"type": "string"}}}}),
    {"events": [{"text": "PLAYER_ONE", "tag": "ELIMINATED"}, {"text": "NOVA_7", "tag": "ELIMINATED"}, {"text": "HEADSHOT", "tag": "TRIPLE"}]}, 4.5, obs="HUD-style entries slide in from the right, stack, and fade after a few seconds (independent HUD design).")
SPECS["gm-02"] = spec("gm-02", "gm02_scoreboard_bar", "JetBrains Mono", "medium", P(text="#F2F2F2", background="#0D1524", card="#111A2C", accent="#F2C14E", dim="#7E8AA0", ok="#4BD37A"),
    {"portrait_scale": 1.0, "font_start": 0.06, "card_w": 0.84, "card_h": 0.42, "arc_dur": 1.6, "tag_size": 0.026}, S(a={"type": "string"}, b={"type": "string"}, status={"type": "string"}, ta={"type": "string"}, tb={"type": "string"}),
    {"a": "BCN", "b": "CPH", "status": "oversold", "ta": "09:40", "tb": "12:20", "topic": "flight"}, 4.0, obs="Dark travel card: city codes either side, an arc draws between them, status tag, timecodes.")
SPECS["gm-03"] = spec("gm-03", "in01_count_up_stat", "Inter", "bold", P(text="#FFFFFF", background="#0B0B0C", card="#1A1A1C", accent="#7CF27C", label="#B9B9B9"),
    {"font_start": 0.14, "card_w": 0.8, "card_h": 0.42, "count_dur": 1.6, "delta_size": 0.035}, STAT,
    {"value": 24000, "start_value": 1839, "prefix": "$", "label": "Portfolio Earnings", "sublabel": "+45%", "topic": "earnings"}, 4.0, obs="Dark card; dollar figure counts up; green +45% underneath; small label (shared renderer with in-01).")
SPECS["gm-04"] = spec("gm-04", "gm04_moment_zoom", "Inter", "bold", P(text="#FFFFFF", background="#000000"), {"font_start": 0.26, "pop_dur": 0.35, "punch": 1.0}, STAT,
    {"portrait_scale": 1.3, "value": 90, "suffix": "%", "decimals": 0, "topic": "stat"}, 3.0, obs="Footage; one huge white statistic pops to centre (Stat Pop).")
SPECS["gm-05"] = spec("gm-05", "gm05_round_timer", "Inter", "bold", P(text="#FFFFFF", background="#1A1630", ring_a="#F2C14E", ring_b="#4CD6A8", track="#2A2548"),
    {"portrait_scale": 1.3, "font_start": 0.055, "ring_r": 0.09, "count_from": 3, "beat": 0.8}, S(question={"type": "string"}, count_from={"type": "integer"}),
    {"question": "Which planet has the most moons?", "count_from": 3, "topic": "quiz"}, 4.0, obs="Dark purple card; question in bold; a ring counts down 3-2-1-0 changing colour.")
SPECS["gm-06"] = spec("gm-06", "gm06_upload_progress", "Inter", "medium", P(text="#222222", background="#E9EBF2", card="#FFFFFF", bar="#7B5CF0", track="#E3E6F0", dim="#8A8FA3", check="#4C7CF5"),
    {"portrait_scale": 1.5, "font_start": 0.032, "card_w": 0.74, "card_h": 0.2, "load_dur": 2.6, "bar_h": 0.012}, S(label={"type": "string"}, value={"type": "number"}, done={"type": "string"}),
    {"label": "Exporting your video", "value": 100, "done": "Ready!", "topic": "upload"}, 4.0, obs="White card; label and percentage; purple progress bar fills; 'Ready!' with a blue check.")
SPECS["gm-07"] = spec("gm-07", "kt10_pixel_type", "VT323", "regular", P(text="#FF8DC6", background="#1A0E26", glow="#FF4FA8", sub="#9B7BB8"),
    {"font_start": 0.2, "line_gap": 0.98, "glitch_dur": 0.9, "sub_size": 0.03, "stars": 40}, LINES,
    {"lines": ["SCORE", "999999"], "subtitle": "HIGH SCORE", "topic": "score"}, 4.0, case="upper", obs="Pixel-font score card with glitch (shared renderer with kt-10).")
SPECS["gm-08"] = spec("gm-08", "ed04_versus_lists", "Inter", "bold", P(text="#111111", background="#000000", strip="#F7F5EF", no="#E24A3B", yes="#3CB95D", red="#E24A3B", green="#3CB95D"),
    {"font_start": 0.038, "strip_h": 0.06, "stagger": 0.5, "left_x": 0.28, "right_x": 0.72, "y": 0.16}, S(left={"type": "string"}, right={"type": "string"}, left_items={"type": "array", "items": {"type": "string"}}, right_items={"type": "array", "items": {"type": "string"}}),
    {"left": "Wasters", "right": "Savers", "left_items": ["Status meetings", "Email ping-pong"], "right_items": ["Calm creators", "Maker mornings"]}, 4.5, obs="Two sticker strips ('Wasters 🚫' / 'Savers ✅') over footage; items stack under each side.")

# ---------------- podcast ----------------
SPECS["pc-01"] = spec("pc-01", "pc01_speaker_pill", "Inter", "semibold", P(text="#111111", background="#000000", pill="#FFFFFF", sub="#5A5A5A", avatar="#D8A27A"),
    {"portrait_scale": 1.8, "font_start": 0.04, "sub_size": 0.024, "slide": 0.45, "x": 0.05, "y": 0.78}, NAME,
    {"name": "Alex Morgan", "role": "Co-founder, Northwind", "topic": "podcast"}, 4.0, obs="Black; white pill with an avatar circle, name and small role; slides in from the left.")
SPECS["pc-02"] = spec("pc-02", "pc02_handle_pill", "Inter", "semibold", P(text="#FFFFFF", background="#000000", glass="#FFFFFF", icon="#E1306C", button="#FFFFFF", button_text="#111111"),
    {"portrait_scale": 1.4, "font_start": 0.045, "pill_h": 0.095, "expand_dur": 0.6, "icon_r": 0.03, "button_w": 0.14}, S(handle={"type": "string"}, name={"type": "string"}, sub={"type": "string"}, button={"type": "string"}),
    {"handle": "@noralane", "name": "Nora Lane", "sub": "Designer & creator", "button": "Follow", "topic": "instagram"}, 4.0, obs="Footage; glass pill starts as an icon and expands to handle + name + Follow button.")
SPECS["pc-03"] = spec("pc-03", "pc03_audiogram", "Inter", "semibold", P(text="#FFFFFF", background="#0C0A14", bar_a="#7B5CF0", bar_b="#F06AA7", sub="#B8B3CC", track="#3A3550"),
    {"portrait_scale": 1.3, "font_start": 0.05, "sub_size": 0.025, "bars": 64, "bar_w": 0.004, "amp": 0.12, "time_size": 0.02}, S(title={"type": "string"}, subtitle={"type": "string"}, total={"type": "number"}),
    {"title": "Midnight Drive", "subtitle": "Episode 12 · with guest Nora Lane", "total": 8, "topic": "podcast clip"}, 6.0, obs="Dark gradient; purple-to-pink waveform bars; title and subtitle; thin progress bar with timecodes.")
SPECS["pc-04"] = spec("pc-04", "pc04_quote_card", "Inter", "semibold", P(text="#111111", background="#5A3FD1", bg_b="#A34BC9", card="#FFFFFF", mark="#2F6BFF", sub="#6A6A6A", star="#F2B01E", avatar="#D8A27A"),
    {"portrait_scale": 1.2, "font_start": 0.048, "card_w": 0.8, "cps": 18, "card_pad": 0.07}, QUOTE,
    {"quote": "The future of AI in medicine is here and now.", "author": "Alex Morgan", "role": "Healthcare investor", "topic": "quote"}, 4.5, obs="Purple gradient; white rounded card; blue quote mark; sentence types on; avatar, name, role, stars.")
SPECS["pc-05"] = spec("pc-05", "pc05_punch_in_caption", "Poppins", "bold", P(text="#FFFFFF", background="#000000", accent="#F2D64B"), {"font_start": 0.09, "max_width": 0.82, "pop_dur": 0.25}, WORDS,
    {"portrait_scale": 2.0, "words": [{"text": "Nobody", "start": 0.3, "end": 0.6}, {"text": "cares", "start": 0.6, "end": 0.9}, {"text": "about", "start": 1.2, "end": 1.5}, {"text": "your", "start": 1.5, "end": 1.7}, {"text": "gear", "start": 1.7, "end": 2.1, "emphasis": "accent"}], "max_per_chunk": 2}, 3.0, obs="Independent: punchy two-word caption groups pop in time with speech.")
SPECS["pc-06"] = spec("pc-06", "pc06_progress_bar", "Inter", "medium", P(text="#FFFFFF", background="#000000", bar="#F2D64B", track="#333333"), {"font_start": 0.025, "bar_h": 0.006, "label_size": 0.02}, S(label={"type": "string"}, progress={"type": "number"}),
    {"portrait_scale": 1.4, "label": "Chapter 2 of 6", "progress": 0.33, "topic": "podcast"}, 4.0, obs="Independent: thin progress bar with chapter label at the bottom of the frame.")

# ---------------- educational ----------------
SPECS["ed-01"] = spec("ed-01", "ed01_numbered_steps", "Source Serif 4", "semibold", P(text="#111111", background="#F6F4EE", line="#8A8A8A", accent="#E08A2E", label="#444444"),
    {"portrait_scale": 1.7, "font_start": 0.06, "title_size": 0.055, "dot_r": 0.028, "label_size": 0.026, "stagger": 0.5, "line_dur": 0.5}, STEPS,
    {"title": "How it works", "steps": [{"label": "Concept"}, {"label": "Strategy"}, {"label": "Execution"}, {"label": "Launch"}]}, 4.5, obs="Off-white card; serif title; numbered circles connect left to right with labels appearing in sequence.")
SPECS["ed-02"] = spec("ed-02", "ed02_definition_card", "Inter", "semibold", P(text="#111111", background="#F7F6F2", grid="#D9D6CC", block="#BFCBD8", tag="#6F7F8C", highlight="#F5E04A"),
    {"portrait_scale": 1.4, "font_start": 0.16, "cps": 28, "tag_size": 0.025, "def_size": 0.032, "grid_step": 0.05}, S(word={"type": "string"}, kind={"type": "string"}, definition={"type": "string"}, highlight={"type": "string"}),
    {"word": "churn", "kind": "NOUN", "definition": "the share of paying customers who cancel in a given period, usually measured as a monthly rate.", "highlight": "monthly rate", "topic": "business"}, 4.5, obs="Off-white grid paper with a blue-grey block; lowercase word; NOUN tag; definition types on; a phrase gets yellow highlight.")
SPECS["ed-03"] = spec("ed-03", "ed03_checklist_card", "Inter", "medium", P(text="#222222", background="#EDEEF2", card="#FFFFFF", title="#111111", check="#111111", box="#BBBBBB", strike="#E24A3B", later="#E24A3B"),
    {"portrait_scale": 1.5, "font_start": 0.034, "card_w": 0.62, "card_h": 0.5, "title_size": 0.05, "stagger": 0.45, "later_size": 0.03}, S(title={"type": "string"}, items={"type": "array", "items": {"type": "object", "properties": {"label": {"type": "string"}, "state": {"type": "string", "enum": ["done", "todo", "later"]}}, "required": ["label"]}}),
    {"title": "Launch prep", "items": [{"label": "Draft the announcement", "state": "done"}, {"label": "Record the demo video", "state": "done"}, {"label": "Schedule social posts", "state": "done"}, {"label": "Ship it", "state": "later"}]}, 4.5, obs="White card; title; checkbox items tick one by one; the last is struck through with a red 'Later' tag.")
SPECS["ed-04"] = spec("ed-04", "ed04_versus_lists", "Inter", "bold", P(text="#111111", background="#000000", strip="#F7F5EF", no="#E24A3B", yes="#3CB95D"),
    {"portrait_scale": 1.4, "font_start": 0.038, "strip_h": 0.06, "stagger": 0.5, "left_x": 0.28, "right_x": 0.72, "y": 0.16}, S(left={"type": "string"}, right={"type": "string"}, left_items={"type": "array", "items": {"type": "string"}}, right_items={"type": "array", "items": {"type": "string"}}),
    {"left": "Wasters", "right": "Savers", "left_items": ["Status meetings", "Email ping-pong"], "right_items": ["Calm creators", "Maker mornings"]}, 4.5, obs="Versus sticker lists over footage (shared renderer with gm-08).")
SPECS["ed-05"] = spec("ed-05", "ed05_sticky_notes", "Caveat", "bold", P(text="#111111", background="#F3E9D6", note_a="#FFE66D", note_b="#F7A7C3", note_c="#9ED9F0", centre="#FFE033"),
    {"portrait_scale": 1.3, "font_start": 0.05, "centre_size": 0.1, "notes": 14, "pin_r": 0.006, "drop_dur": 0.4}, S(centre={"type": "string"}, notes={"type": "array", "items": {"type": "string"}}),
    {"centre": "BRAINSTORM", "notes": ["Story", "Angles", "Hook", "Demo", "B-roll", "Script", "Thumbs", "Title", "Music", "Captions", "Upload", "Promo"], "topic": "planning"}, 4.0, case="upper", obs="Cork board; pastel sticky notes drop in around a big yellow centre note with handwritten text.")
SPECS["ed-06"] = spec("ed-06", "ed06_top_list", "Inter", "semibold", P(text="#111111", background="#F7F6F2", row="#FFFFFF", top="#F0663A", top_text="#FFFFFF", num="#F0663A", dim="#666666"),
    {"portrait_scale": 1.4, "font_start": 0.036, "title_size": 0.055, "row_h": 0.075, "stagger": 0.35, "slide": 0.3}, ITEMS,
    {"title": "Top 5 places to visit", "items": [{"label": "Kyoto, Japan", "sub": "1"}, {"label": "Lisbon, Portugal", "sub": "2"}, {"label": "Cape Town, South Africa", "sub": "3"}, {"label": "Banff, Canada", "sub": "4"}, {"label": "Amalfi Coast, Italy", "sub": "5"}]}, 4.0, obs="Off-white; title left; ranked rows slide in one by one; the first row turns orange with a pin icon.")

# ---------------- social media ----------------
SPECS["sm-01"] = spec("sm-01", "sm01_hook_title", "Inter", "bold", P(text="#FFFFFF", background="#0A0A0A", bar="#E03B2F", knob="#FFFFFF", track="#2A2A2A"),
    {"portrait_scale": 1.4, "font_start": 0.11, "line_gap": 1.1, "bar_y": 0.06, "bar_h": 0.006, "slide": 0.5, "max_width": 0.88}, LINES,
    {"lines": ["You're", "editing", "wrong."], "topic": "hook"}, 4.0, obs="Black; thin red progress bar at the top; big bold lines slide up through the bottom edge.")
SPECS["sm-02"] = spec("sm-02", "sm02_subscribe_cta", "Inter", "semibold", P(text="#FFFFFF", background="#000000", pill="#FFFFFF", pill_text="#111111", bar="#E03B2F", icon="#111111"),
    {"portrait_scale": 1.3, "font_start": 0.038, "pill_h": 0.08, "pill_w": 0.5, "bar_h": 0.05, "y": 0.74, "click_at": 1.8}, S(button={"type": "string"}, sub={"type": "string"}),
    {"button": "Subscribe", "sub": "NEXT", "topic": "cta"}, 4.0, obs="Footage; white pill '👍 Subscribe 🔔'; red bar slides in beneath; cursor click; pill turns red.")
SPECS["sm-03"] = spec("sm-03", "sm03_comment_reply", "Inter", "semibold", P(text="#111111", background="#000000", bubble="#FFFFFF", avatar="#D8A27A", dim="#8A8A8A", heart="#E03B2F", reply="#2F6BFF"),
    {"portrait_scale": 2.2, "font_start": 0.036, "bubble_w": 0.72, "avatar_r": 0.03, "pop_dur": 0.35, "reply_at": 2.2}, S(comment={"type": "string"}, user={"type": "string"}, likes={"type": "integer"}, reply={"type": "string"}),
    {"comment": "How do you get your captions to move like that??", "user": "riley.makes.captions", "likes": 1398, "reply": "Templated. Every word lands on the beat.", "topic": "comment"}, 4.0, obs="Black; white chat bubble with avatar, bold key words, like count and a tail; pops in; reply appears.")
SPECS["sm-04"] = spec("sm-04", "sm04_poll_sticker", "Inter", "semibold", P(text="#FFFFFF", background="#000000", pill="#7B5CF0", option="#FFFFFF"),
    {"portrait_scale": 1.8, "font_start": 0.045, "pill_h": 0.1, "pill_w": 0.8, "y": 0.78, "pop_dur": 0.35}, S(question={"type": "string"}, options={"type": "array", "items": {"type": "string"}}),
    {"question": "Which edit hits harder?", "options": ["Option 1", "Option 2"], "topic": "poll"}, 4.0, obs="Purple poll sticker pops in at the bottom; two option pills follow.")
SPECS["sm-05"] = spec("sm-05", "sm05_milestone_counter", "Inter", "bold", P(text="#FFFFFF", background="#0B0714", card="#1A1430", glow="#7B5CF0", gold="#F2C14E", sub="#B8B3CC"),
    {"portrait_scale": 1.0, "font_start": 0.12, "card_w": 0.7, "card_h": 0.52, "count_dur": 2.6, "tilt": 6, "name_size": 0.03}, S(name={"type": "string"}, value={"type": "integer"}, start_value={"type": "integer"}, unit={"type": "string"}),
    {"name": "Creator Name", "value": 1000000, "start_value": 900000, "unit": "subscribers", "topic": "milestone"}, 4.5, obs="Dark card with purple glow; subscriber count climbs to a gold 1,000,000.")
SPECS["sm-06"] = spec("sm-06", "sm06_panel_reveal", "Inter", "semibold", P(text="#FFFFFF", background="#000000", header="#FFFFFF", dim="#B8B3CC"),
    {"portrait_scale": 1.2, "font_start": 0.04, "panel_w": 0.42, "panel_h": 0.6, "slide": 0.6, "stagger": 0.5}, S(title={"type": "string"}, subtitle={"type": "string"}, captions={"type": "array", "items": {"type": "string"}}),
    {"title": "A week in the studio", "subtitle": "Sophie makes", "captions": ["Day 1 — writing", "Day 3 — recording", "Day 5 — mixing", "Day 7 — done"], "topic": "reel"}, 5.0, obs="Footage; header 'Sophie makes' + 'A week in the studio'; stacked photo panels slide in with small captions.")

# ---------------- infographics ----------------
SPECS["in-01"] = spec("in-01", "in01_count_up_stat", "Inter", "bold", P(text="#FFFFFF", background="#0B0B0C", card="#1A1A1C", accent="#7CF27C", label="#B9B9B9"),
    {"portrait_scale": 1.0, "font_start": 0.14, "card_w": 0.8, "card_h": 0.42, "count_dur": 1.6, "delta_size": 0.035}, STAT,
    {"value": 24000, "start_value": 1839, "prefix": "$", "label": "Portfolio Earnings", "sublabel": "+45%", "topic": "earnings"}, 4.0, obs="Count-up stat card (shared renderer with gm-03).")
SPECS["in-02"] = spec("in-02", "in02_bar_chart", "Source Serif 4", "semibold", P(text="#111111", background="#F7F3EA", bar_a="#C9712B", bar_b="#8A4A22", dim="#777777", mark="#D23B2F"),
    {"portrait_scale": 1.8, "font_start": 0.05, "sub_size": 0.026, "label_size": 0.03, "row_h": 0.085, "bar_dur": 0.8, "stagger": 0.25, "chart_w": 0.55, "note_start": 3.0}, ITEMS,
    {"title": "Where our customers find us", "subtitle": "Share of new customers by first touch · 2025", "items": [{"label": "SEARCH", "value": 64, "note": "Most paid"}, {"label": "REFERRALS", "value": 39}, {"label": "SOCIAL", "value": 26}, {"label": "NEWSLETTERS", "value": 14}]}, 4.5, obs="Paper; serif title and subtitle; horizontal brown bars grow with % labels; the top one circled with a note.")
SPECS["in-03"] = spec("in-03", "in03_ring_progress", "Inter", "semibold", P(text="#FFFFFF", background="#050505", track="#2A2A2A", ring="#FFFFFF", dim="#B0B0B0", tag="#FFFFFF", tag_text="#111111"),
    {"portrait_scale": 1.2, "font_start": 0.045, "title_size": 0.055, "ring_r": 0.13, "ring_w": 0.012, "count_dur": 1.4, "tag_start": 2.4}, S(title={"type": "string"}, options={"type": "array", "items": {"type": "object", "properties": {"label": {"type": "string"}, "value": {"type": "number"}}, "required": ["label", "value"]}}, tag={"type": "string"}),
    {"title": "Which one do people pick?", "options": [{"label": "OPTION A", "value": 56}, {"label": "B", "value": 23}], "tag": "A leads round", "topic": "poll"}, 4.0, obs="Black; title; two rings fill white with counts; a 'leads' tag under the winner.")
SPECS["in-04"] = spec("in-04", "in04_line_chart", "Source Serif 4", "semibold", P(text="#111111", background="#F7F3EA", line="#C9712B", fill="#E8B58A", dim="#777777", tag="#111111", tag_text="#FFFFFF", axis="#BBBBBB", grid="#E3DCCB"),
    {"portrait_scale": 1.8, "font_start": 0.045, "sub_size": 0.024, "chart_h": 0.5, "draw_dur": 2.0, "tag_size": 0.024}, S(title={"type": "string"}, subtitle={"type": "string"}, points={"type": "array", "items": {"type": "number"}}, years={"type": "array", "items": {"type": "string"}}, tag={"type": "string"}, source={"type": "string"}),
    {"title": "Unemployment in the United States during the Great Depression", "subtitle": "Share of the civilian labor force without a job, 1929–1941", "points": [3.2, 8.7, 15.9, 23.6, 24.9, 21.7, 20.1, 16.9, 14.3, 9.9, 9.0, 9.9, 1.9], "years": ["1929", "", "1931", "", "1933", "", "1935", "", "1937", "", "1939", "", "1941"], "tag": "Peak 24.9%", "source": "Source: Historical Statistics of the United States", "topic": "history"}, 5.0, obs="Paper; serif title and subtitle; a line chart draws with an area fill; a black 'Peak' tag; source line.")

# ---------------- minimalist ----------------
SPECS["mi-01"] = spec("mi-01", "mi01_centered_type", "Source Serif 4", "regular", P(text="#F2F2F2", background="#050505", line="#FFFFFF", sub="#B8B8B8"),
    {"portrait_scale": 1.4, "font_start": 0.065, "sub_size": 0.022, "line_w": 0.14, "line_dur": 0.6, "tracking": 0.3}, NAME,
    {"name": "Alex Morgan", "role": "Founder of Northwind", "topic": "title"}, 4.0, case="title", obs="Black; serif name centred; thin rule under it; tiny letter-spaced role; slow fade.")
SPECS["mi-02"] = spec("mi-02", "mi02_line_lower_third", "Inter", "semibold", P(text="#FFFFFF", background="#050505", line="#F2D64B", sub="#B8B8B8"),
    {"portrait_scale": 1.4, "font_start": 0.055, "sub_size": 0.024, "x": 0.06, "y": 0.74, "line_h": 0.09, "slide": 0.45}, NAME,
    {"name": "Alex Morgan", "role": "Founder & CEO", "topic": "lower third"}, 4.0, obs="Black; vertical accent line; bold sans name and small role; slides in from the left.")
SPECS["mi-03"] = spec("mi-03", "mi03_paper_quote", "Source Serif 4", "regular", P(text="#2B1A14", background="#C97A62", accent="#2B1A14", italic="#2B1A14"),
    {"portrait_scale": 1.5, "font_start": 0.06, "line_gap": 1.35, "max_width": 0.8, "type_dur": 1.8, "circle_start": 2.6, "circle_dur": 0.7}, QUOTE,
    {"quote": "Great ideas start with one simple question", "accent_words": ["simple"], "topic": "ideas"}, 4.5, obs="Terracotta card; serif sentence; the key word in italic with a hand-drawn ellipse.")

# ---------------- experimental ----------------
SPECS["ex-01"] = spec("ex-01", "ex01_neon_sign", "Inter", "bold", P(text="#FF7AB6", background="#0E0E12", glow="#FF4FA8", cyan="#4EE6F0", frame="#FF7AB6", brick="#141418"),
    {"portrait_scale": 1.3, "font_start": 0.16, "frame_pad": 0.08, "frame_r": 0.02, "flicker_dur": 1.2, "script_size": 0.045, "glow": 18}, TEXT,
    {"text": "LATE SHOW", "subtitle": "welcome to the", "topic": "show"}, 4.0, case="upper", obs="Dark brick wall; cyan script 'welcome to the'; pink neon tube letters inside a rounded frame flicker on with glow.")
SPECS["ex-02"] = spec("ex-02", "ex02_blob_title", "Inter", "bold", P(text="#FFFFFF", background="#0A0A0F", blob_a="#F0825A", blob_b="#6A5AF0", blob_c="#F2A65A"),
    {"portrait_scale": 1.3, "font_start": 0.09, "blob_scale": 0.5, "swap_at": 2.0, "blur": 30}, LINES,
    {"lines": ["Big ideas", "Take shape"], "topic": "ideas"}, 4.0, obs="Dark; orange and purple blurred blobs morph; bold white title swaps once.")
SPECS["ex-03"] = spec("ex-03", "ex03_text_cylinder", "Inter", "bold", P(text="#FFFFFF", background="#4A4AFF", sub="#D9D9FF"),
    {"portrait_scale": 1.3, "font_start": 0.1, "spin_dur": 2.4, "sub_size": 0.026, "radius": 0.9}, TEXT,
    {"text": "MAKE IT MOVE", "subtitle": "Motion design for bold brands", "topic": "motion"}, 4.0, case="upper", obs="Blue card; the text repeats on a rotating cylinder that settles into one flat line with a subtitle.")

# ---------------- write ----------------
if __name__ == "__main__":
    import jsonschema
    schema = json.load(open(SK / "templates/schema.json"))
    counters, written = {}, 0
    for id_, (d, ex) in SPECS.items():
        path = SK / "templates" / d["category"] / f"{id_[3:5]}-{ROWS[id_]['name']}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        jsonschema.validate(d, schema)
        jsonschema.validate(ex, d["content_schema"])
        path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        (SK / "templates/examples" / f"{id_}.content.json").write_text(json.dumps(ex, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        written += 1
    print("wrote", written, "designs")

"""Generate the design + example files for the Alight Motion pack templates (li-01…li-06, dc-11).
The numbers come from the AM XML measurements in docs/research/amxml_measurements.json. Run once:
    python3 dev/build_am_designs.py   (from scripts/)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
TPL = HERE / "templates"
PACK = "third-party/alight-motion-pack"  # relative to the repository root
V = 1


def base(i, name, renderer, description, niches, ref, typography, palette, animation, duration, content_schema, customization):
    return {
        "schema_version": V, "id": f"li-{i:02d}", "name": name, "category": "long-form-intros", "version": 1,
        "description": description,
        "reference": {"site": "Alight Motion pack (owner-provided)", "titles": [ref], "urls": [],
                      "observations": "Rebuilt from the preset's exported XML (keyframes, gradients, long-shadow angles, glow). OFL stand-in fonts replace the pack's imported fonts."},
        "research": {"classification": "E", "date": "2026-12-30", "source": f"{PACK}/{ref}.xml"},
        "niches": niches,
        "aspects": ["16:9", "9:16", "1:1"],
        "typography": typography,
        "palette": palette,
        "animation": animation,
        "timing": {"fps": 30, "default_duration": duration},
        "easing": {"from_pack": "Alight Motion cubic-bezier / elastic strings, evaluated by vve.easing.am_ease"},
        "transition": {"in": "cut", "out": "cut"},
        "layers": {"graphics": "AM-styled text: gradient fill, long shadows, deep glow (Pillow)", "ass": None, "video": "none (over footage)"},
        "sound_effects": ["whoosh on entry (name suggestion only)"],
        "rendering": {"renderer": renderer},
        "customization": customization,
        "storyboard": [{"t": 0.0, "beat": "entry from the preset"}, {"t": 0.5, "beat": "settle"}, {"t": 0.85, "beat": "exit"}],
        "preview": {"reference_preview": None},
        "content_schema": content_schema,
    }


designs = []
designs.append(base(1, "Cinematic Bars Intro", "li01_cinematic_bars",
    "Two translucent bars sweep in; a blue gradient headline slides in character by character with white and navy long shadows and a warm glow, then scales out as the bars leave. Long-form YouTube intro.",
    ["long-form intros", "YouTube", "podcast openers"], "Cinematic Animation",
    {"family": "Anton", "weight": "regular", "case": "upper", "tracking_em": 0.0},
    {"text": "#F4F6FA", "background": "#000000", "grad_top": "#007FFF", "grad_bottom": "#008DFF", "glow_rgb": "#FAE965"},
    {"text_w": 0.72, "bar_h": 0.185, "bar_in": 0.35, "bar_out": 0.7, "stagger": 0.07, "slide_dur": 0.45, "slide_dist": 0.42,
     "text_out": 0.78, "glow": 0.5, "shadow_up": 270.0, "shadow_dn": 90.0, "portrait_scale": 1.0},
    4.0,
    {"type": "object", "required": ["text"], "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"}, "text": {"type": "string", "minLength": 1, "description": "intro headline"}},
     "additionalProperties": False},
    [{"slot": "text", "type": "string", "description": "intro headline (one line)"}]))
designs.append(base(2, "Swing Words Intro", "li02_swing_words",
    "Up to three words swing in one after another — big rotation settling elastic from below — the last word also scaling up; white long shadow, warm glow.",
    ["long-form intros", "vlogs", "gaming"], "Intro Smooth Animation",
    {"family": "Anton", "weight": "regular", "case": "upper"},
    {"text": "#F4F6FA", "glow_rgb": "#AA0000"},
    {"stagger": 0.6, "enter": 0.45, "rot0": 80.0, "glow": 0.5, "portrait_scale": 1.0},
    4.0,
    {"type": "object", "required": ["text"], "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"},
     "text": {"type": "string", "minLength": 1, "description": "words separated by |"}}, "additionalProperties": False},
    [{"slot": "text", "type": "string", "description": "up to three words separated by | (SO HEY|GUYS|WELCOME)"}]))
designs.append(base(3, "Split Entry Intro", "li03_split_entry",
    "Line one drops from the top, line two rises from the bottom, both rocking into place and flying out sideways; gradient fill and a long white shadow.",
    ["long-form intros", "channel trailers"], "Intro Text Animation 1",
    {"family": "Poppins", "weight": "extrabold", "case": "upper"},
    {"text": "#F4F6FA", "grad_a": "#43FFFF", "grad_b": "#00B7FF"},
    {"text_w": 0.5, "stagger": 0.15, "enter": 0.5, "hold": 2.2, "exit": 0.6, "rot": 28.0, "shadow": 248.5, "portrait_scale": 1.0},
    4.0,
    {"type": "object", "required": ["text"], "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"},
     "text": {"type": "string", "minLength": 1, "description": "two lines separated by |"}}, "additionalProperties": False},
    [{"slot": "text", "type": "string", "description": "two lines separated by | (HELLO|Guys)"}]))
designs.append(base(4, "Elastic Spin Intro", "li04_elastic_spin",
    "Two lines spin in from the sides — rotation ±106° settling elastic — the second line delayed.",
    ["long-form intros", "gaming", "tech"], "Intro Text Animation 2",
    {"family": "Anton", "weight": "regular", "case": "upper"},
    {"text": "#F4F6FA", "glow_rgb": "#AA0000"},
    {"text_w": 0.55, "stagger": 0.5, "enter": 0.55, "rot": 106.0, "glow": [0.25, 0.6], "portrait_scale": 1.0},
    4.0,
    {"type": "object", "required": ["text"], "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"},
     "text": {"type": "string", "minLength": 1, "description": "two lines separated by |"}}, "additionalProperties": False},
    [{"slot": "text", "type": "string", "description": "two lines separated by | (WELCOME|BACK)"}]))
designs.append(base(5, "Impact Shake Intro", "li05_impact_shake",
    "Two lines slam in from left and right and wobble on impact; long white shadow and a red glow. Loud, energy intro.",
    ["long-form intros", "gaming", "sports"], "Intro Text Animation 3",
    {"family": "Poppins", "weight": "extrabold", "case": "upper"},
    {"text": "#F4F6FA", "glow_rgb": "#AA0000"},
    {"text_w": 0.5, "stagger": 0.35, "enter": 0.35, "rot": 62.5, "shake": 14.0, "shake_t": 0.45, "glow": 0.4, "portrait_scale": 1.0},
    3.5,
    {"type": "object", "required": ["text"], "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"},
     "text": {"type": "string", "minLength": 1, "description": "two lines separated by |"}}, "additionalProperties": False},
    [{"slot": "text", "type": "string", "description": "two lines separated by | (YOUR|TEXT)"}]))
designs.append(base(6, "Char Rise Intro", "li06_char_rise",
    "Every character rises into place from below with a 60° tilt, a radial cyan gradient, double long shadows and a glow.",
    ["long-form intros", "music", "streamers"], "Text Rise Animation",
    {"family": "Poppins", "weight": "extrabold", "case": "upper"},
    {"text": "#F4F6FA", "grad_a": "#43FFFF", "grad_b": "#00B7FF", "glow_rgb": "#AA0000"},
    {"text_w": 0.55, "stagger": 0.06, "enter": 0.4, "rise": 0.18, "rot": 60.0, "glow": 0.5, "shadow1": 229.0, "shadow2": 45.0, "portrait_scale": 1.0},
    3.0,
    {"type": "object", "required": ["text"], "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"},
     "text": {"type": "string", "minLength": 1}}, "additionalProperties": False},
    [{"slot": "text", "type": "string", "description": "headline (WHAT'S UP)"}]))

# dc-11
dc11 = {
    "schema_version": V, "id": "dc-11", "name": "AM Subtitle Animations", "category": "dynamic-captions", "version": 1,
    "description": "Word-timed captions in the owner's Alight Motion preset styles: pop, open, slide, zoom, popup and wave — gradient/glow look with long shadows.",
    "reference": {"site": "Alight Motion pack (owner-provided)",
                  "titles": ["Pop in Subtitles", "Open Up Subtitles", "Slide Up Subtitles", "Zoom In Subtitles", "Smooth PopUp Subtitles", "Wave Sub-Text"], "urls": [],
                  "observations": "Per-word patterns from the preset XML (elastic pop, vertical open, rise+drop, rise+zoom, overshoot popup, wave), re-timed to word timestamps."},
    "research": {"classification": "E", "date": "2026-12-30", "source": f"{PACK}/"},
    "niches": ["captions", "vlogs", "gaming", "podcast clips"],
    "aspects": ["9:16", "16:9", "1:1"],
    "typography": {"family": "Poppins", "weight": "extrabold", "case": "upper"},
    "palette": {"text": "#FFFFFF", "background": "#000000", "glow_rgb": "#AA0000"},
    "animation": {"max_w": 0.8, "anchor_y": 0.8, "anim_dur": 0.5, "hold": 1.2, "glow": 0.28, "shadow_angle": 225.0, "shadow_len": 0.006,
                  "wave_amp": 0.012, "wave_speed": 7.0, "portrait_scale": 1.0},
    "timing": {"fps": 30, "default_duration": 5.0},
    "easing": {"from_pack": "AM elastic / cubic-bezier strings via vve.easing.am_ease"},
    "transition": {"in": "cut", "out": "cut"},
    "layers": {"graphics": "per-word (and per-character) AM-styled sprites (Pillow)", "ass": None, "video": "none"},
    "sound_effects": [],
    "rendering": {"renderer": "dc11_am_subtitles"},
    "customization": [{"slot": "style", "type": "string", "description": "pop · open · slide · zoom · popup · wave"}],
    "storyboard": [{"t": 0.0, "beat": "each word runs the preset on its timestamp"}],
    "preview": {"reference_preview": None},
    "content_schema": {"type": "object", "required": ["words"], "properties": {
        "template_id": {"type": "string"}, "topic": {"type": "string"}, "language": {"type": "string"},
        "words": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["w", "start", "end"],
                   "properties": {"w": {"type": "string", "minLength": 1}, "start": {"type": "number", "minimum": 0},
                                  "end": {"type": "number", "minimum": 0}, "emphasis": {"type": "boolean"}}}},
        "style": {"type": "string", "enum": ["pop", "open", "slide", "zoom", "popup", "wave"]},
        "anchor_y": {"type": "number", "minimum": 0.2, "maximum": 0.9},
        "colors": {"type": "object", "additionalProperties": {"type": "string", "pattern": "^#[0-9A-Fa-f]{6}$"}}}},
}

examples = {
    "li-01": {"template_id": "li-01", "topic": "channel intro", "text": "NORTHWIND"},
    "li-02": {"template_id": "li-02", "topic": "vlog intro", "text": "SO HEY|GUYS|WELCOME"},
    "li-03": {"template_id": "li-03", "topic": "channel intro", "text": "HELLO|Guys"},
    "li-04": {"template_id": "li-04", "topic": "channel intro", "text": "WELCOME|BACK"},
    "li-05": {"template_id": "li-05", "topic": "gaming intro", "text": "YOUR|TEXT"},
    "li-06": {"template_id": "li-06", "topic": "stream intro", "text": "WHAT'S UP"},
    "dc-11": {"template_id": "dc-11", "topic": "captions", "style": "pop",
              "words": [{"w": "hello", "start": 0.4, "end": 1.0}, {"w": "friends", "start": 1.0, "end": 1.7},
                        {"w": "kaise", "start": 1.7, "end": 2.1}, {"w": "ho", "start": 2.1, "end": 2.6}]},
}

(cat := TPL / "long-form-intros").mkdir(exist_ok=True)
for d in designs:
    (cat / f"{int(d['id'][3:]):02d}-{d['name'].lower().replace(' ', '-')}.json").write_text(json.dumps(d, indent=1) + "\n")
(TPL / "dynamic-captions/11-am-subtitle-animations.json").write_text(json.dumps(dc11, indent=1) + "\n")
for tid, content in examples.items():
    (TPL / "examples" / f"{tid}.content.json").write_text(json.dumps(content, indent=1) + "\n")

schema = json.load(open(TPL / "schema.json"))
cats = schema["properties"]["category"]["enum"]
if "long-form-intros" not in cats:
    cats.append("long-form-intros")
    (TPL / "schema.json").write_text(json.dumps(schema, indent=1) + "\n")
print("wrote", len(designs) + 1, "designs,", len(examples), "examples; categories:", len(cats))

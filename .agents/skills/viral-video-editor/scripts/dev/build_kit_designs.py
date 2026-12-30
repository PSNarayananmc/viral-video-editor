"""Generate the design + example files for the Creator Edit Kit templates
(dc-12 kit captions, tr-09…tr-11 white-overlay transitions).

The numbers are the kit's own recipe (kit/README.txt, kit/06 Code/captions/typo.css,
caption-studio.src.html): 112 px type on 1080, line-height .83, letter-spacing −.025em,
28 frames per character, 1.8 frames apart, 0.3 em start blur, gentle ease
cubic-bezier(.333 0 .35 1), safe area x 136–920 y 226–1460. Run once:
    python3 dev/build_kit_designs.py   (from scripts/)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
TPL = HERE / "templates"
V = 1


def design(tid, name, renderer, description, niches, ref_obs, animation, content_schema, customization,
           duration, story, layers_gfx, typo=None, pal=None):
    cat = {"dc": "dynamic-captions", "tr": "transitions"}[tid[:2]]
    return {
        "schema_version": V, "id": tid, "name": name, "category": cat, "version": "1.0.0",
        "description": description,
        "reference": {"site": "Creator Edit Kit (owner-provided)", "titles": [], "urls": [],
                      "observations": ref_obs},
        "research": {"classification": "E", "date": "2026-12-31",
                     "source": "kit/ (Creator Edit Kit) — recipe in kit/README.txt and kit/06 Code"},
        "niches": niches,
        "aspects": ["9:16", "16:9", "1:1"],
        "typography": typo or {"family": "Inter Display", "weight": "black", "case": "lower", "tracking_em": -0.025},
        "palette": pal or {"text": "#FFFFFF", "shade_50": "#F3F3F1", "shade_100": "#CFCFCC", "scrim": "#000000"},
        "animation": animation,
        "timing": {"fps": 30, "default_duration": duration},
        "easing": {"kit_gentle": "cubic-bezier(.333, 0, .35, 1) — vve.easing.bezier"},
        "transition": {"in": "cut", "out": "cut"},
        "layers": {"graphics": layers_gfx, "ass": None, "video": "none (over footage)"},
        "sound_effects": ["kit SFX: 'White Flash Hit' or 'Whoosh Fast' under a hard cut (see vve/sound.py)"],
        "rendering": {"renderer": renderer},
        "customization": customization,
        "storyboard": story,
        "preview": {"reference_preview": None},
        "content_schema": content_schema,
    }


COLORS = {"type": "object", "additionalProperties": {"type": "string", "pattern": "^#[0-9A-Fa-f]{6}$"}}

# ---------------------------------------------------------------- dc-12 kit captions
dc12 = design(
    "dc-12", "Creator Kit Captions", "dc12_kit_captions",
    "THE kit caption look: lowercase Inter Display Black with one italic Instrument Serif accent word, "
    "per-character slide-in + fade + blur 0.3 em -> sharp (28 frames each, 1.8 frames apart, gentle ease), "
    "the kit's 4-stop white shade fill, a soft drop shadow and a soft black gradient under the captions. "
    "Default caption template — use this first.",
    ["captions", "reels", "shorts", "talking head", "kit"],
    "The Creator Edit Kit caption recipe, rebuilt exactly: type scale, gradient stops, per-character timing "
    "and the safe area come from kit/06 Code/captions (typo.css + caption-studio.src.html).",
    {"size_w": 0.10370, "max_lines": 2.0, "chunk_words": 3.0, "chunk_chars": 18.0, "chunk_pause": 0.6,
     "chunk_tail": 0.35, "soft_break_min": 6.0, "settle_s": 0.93333, "stagger_s": 0.06, "blur_em": 0.3,
     "line_h": 0.83, "tracking_em": -0.025, "serif_em": 1.21, "serif_mr_em": 0.03, "num_em": 1.62,
     "num_track_em": -0.02, "shadow_a": 0.32, "shadow_dy_em": 0.03, "shadow_blur_em": 0.12,
     "scrim_a": 0.55, "exit_s": 0.33333, "exit_stag_s": 0.06667, "kw_min": 6.5, "anchor_y": 0.72},
    {"type": "object", "required": ["words"],
     "properties": {
         "template_id": {"type": "string"}, "topic": {"type": "string"}, "language": {"type": "string"},
         "words": {"type": "array", "minItems": 1, "items": {
             "type": "object", "required": ["w", "start", "end"],
             "properties": {"w": {"type": "string", "minLength": 1}, "start": {"type": "number", "minimum": 0},
                            "end": {"type": "number", "minimum": 0}, "emphasis": {"type": "boolean"}}}},
         "colors": COLORS,
         "variant": {"type": "string", "enum": ["light", "dark"],
                     "description": "light = white shade on footage (default); dark = black-to-graphite shade for white/paper backgrounds (no shadow, no scrim)."},
         "align": {"type": "string", "enum": ["left", "center", "right"], "description": "Kit default is left at the safe-area edge."},
         "pattern": {"type": "integer", "minimum": 1, "maximum": 7,
                     "description": "Line motion pattern from the kit's Caption Studio (1-7); default 2: rise, from left, rise, rise."},
         "scrim": {"type": "boolean", "description": "Soft black gradient over the footage under the captions (default: on, unless variant is dark)."},
         "anchor_y": {"type": "number", "minimum": 0.2, "maximum": 0.9,
                      "description": "Vertical centre of the caption block as a fraction of frame height (set by the plan from face detection)."}}},
    [{"slot": "words[]", "type": "timed words", "description": "w / start / end / emphasis — the accent word gets the italic serif"},
     {"slot": "colors.*", "type": "colour", "description": "override any palette key"},
     {"slot": "variant / align / pattern / scrim", "type": "see content_schema", "description": "look options"}],
    6.0,
    [{"t": 0.0, "beat": "first characters slide in, blurred"}, {"t": 1.2, "beat": "words settle sharp as they are spoken"},
     {"t": 4.2, "beat": "soft blur-fade exit, line by line"}],
    "Kit-styled per-character captions over footage (Pillow): gradient ink, drop shadow, bottom scrim", )

# ---------------------------------------------------------------- tr-09…tr-11 white overlays
def tr_schema(enum_key, enum_vals, desc):
    return {"type": "object",
            "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"}, "colors": COLORS,
                           enum_key: {"type": "string", "enum": enum_vals, "description": desc}}}


TR_ANIM = {"strength": 1.0}
tr09 = design(
    "tr-09", "White Flash", "tr09_white_flash",
    "The kit's white flash across a cut: pure white burst, screen-blended (drawn as white with the video's "
    "luminance as alpha). Quick (0.5 s) or soft (1 s). Use on hard cuts and punch-ins.",
    ["transitions", "all short-form", "kit"],
    "Kit asset 05 Transitions: 'White Flash - Quick (0.5s).mp4' / 'White Flash - Soft (1s).mp4', screen blend.",
    TR_ANIM, tr_schema("overlay", ["flash-quick", "flash-soft"], "Which kit flash: quick (0.5 s) or soft (1 s)."),
    [{"slot": "overlay", "type": "quick|soft", "description": "flash length"}], 1.0,
    [{"t": 0.0, "beat": "white burst on the cut"}, {"t": 0.5, "beat": "bloom falls off"}],
    "Kit white overlay video, screen-blended above the cut")
tr10 = design(
    "tr-10", "White Sheet Pass", "tr10_white_sheet",
    "The kit's white sheet sweeps across the frame — up, down, left or right — covering the cut and passing on. "
    "Screen-blended white on footage.",
    ["transitions", "all short-form", "kit"],
    "Kit asset 05 Transitions: 'White Sheet Pass - Up/Down/Left/Right.mp4', screen blend.",
    TR_ANIM, tr_schema("direction", ["up", "down", "left", "right"], "Which way the sheet sweeps."),
    [{"slot": "direction", "type": "up|down|left|right", "description": "sweep direction"}], 1.0,
    [{"t": 0.0, "beat": "sheet enters"}, {"t": 0.5, "beat": "full cover"}, {"t": 0.9, "beat": "sheet leaves"}],
    "Kit white overlay video, screen-blended above the cut")
tr11 = design(
    "tr-11", "White Dip / Rise", "tr11_white_dip",
    "The kit's held white moments: a 1.5 s white dip (bloom up, hold, fall) or the sheet rise + hold for "
    "full-screen graphics. Screen-blended white on footage.",
    ["transitions", "all short-form", "kit"],
    "Kit asset 05 Transitions: 'White Dip - Hold (1.5s).mp4' / 'White Sheet Rise + Hold (for full-screen graphics).mp4'.",
    TR_ANIM, tr_schema("overlay", ["dip-hold", "rise-hold"], "A 1.5 s dip, or the sheet rise + hold."),
    [{"slot": "overlay", "type": "dip-hold|rise-hold", "description": "which white moment"}], 1.6,
    [{"t": 0.0, "beat": "white blooms up"}, {"t": 0.6, "beat": "hold"}, {"t": 1.3, "beat": "falls off"}],
    "Kit white overlay video, screen-blended above the cut")

# ---------------------------------------------------------------- write
(TPL / "dynamic-captions/12-kit-captions.json").write_text(json.dumps(dc12, indent=1) + "\n")
for t, fname in ((tr09, "09-white-flash.json"), (tr10, "10-white-sheet-pass.json"), (tr11, "11-white-dip.json")):
    (TPL / "transitions" / fname).write_text(json.dumps(t, indent=1) + "\n")

WORDS = [{"w": "how", "start": 0.15, "end": 0.35}, {"w": "to", "start": 0.35, "end": 0.5},
         {"w": "make", "start": 0.5, "end": 0.8}, {"w": "*captions*", "start": 0.8, "end": 1.45},
         {"w": "look", "start": 1.45, "end": 1.8}, {"w": "premium", "start": 1.8, "end": 2.45},
         {"w": "5", "start": 2.9, "end": 3.1}, {"w": "rules", "start": 3.1, "end": 3.7},
         {"w": "for", "start": 3.7, "end": 3.9}, {"w": "hooks", "start": 3.9, "end": 4.5}]
(TPL / "examples/dc-12.content.json").write_text(json.dumps(
    {"template_id": "dc-12", "topic": "captions", "words": WORDS}, indent=1) + "\n")
(TPL / "examples/tr-09.content.json").write_text(json.dumps(
    {"template_id": "tr-09", "topic": "transition", "overlay": "flash-quick"}, indent=1) + "\n")
(TPL / "examples/tr-10.content.json").write_text(json.dumps(
    {"template_id": "tr-10", "topic": "transition", "direction": "up"}, indent=1) + "\n")
(TPL / "examples/tr-11.content.json").write_text(json.dumps(
    {"template_id": "tr-11", "topic": "transition", "overlay": "dip-hold"}, indent=1) + "\n")

# validate against the schema (load_design validates every design against templates/schema.json)
import sys
sys.path.insert(0, str(HERE / "scripts"))
from vve import templates  # noqa: E402

for t, rel in ((dc12, "dynamic-captions/12-kit-captions.json"), (tr09, "transitions/09-white-flash.json"),
               (tr10, "transitions/10-white-sheet-pass.json"), (tr11, "transitions/11-white-dip.json")):
    templates.load_design(TPL / rel)
    c = json.loads((TPL / "examples" / f"{t['id']}.content.json").read_text())
    templates._validate(c, t["content_schema"], f"example content for {t['id']}")
print("dc-12, tr-09, tr-10, tr-11 written and validated")

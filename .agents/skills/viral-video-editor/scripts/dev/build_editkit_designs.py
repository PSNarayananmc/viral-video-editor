"""Generate the design + example files for the Edit Kit port templates
(kt-11 Backdrop Word, tr-12 Before/After Wipe, ed-09 Measurement Lines).

Specs come from the Edit Kit presets (third-party/edit-kit, MIT by Sahil Sharma; see
docs/EDIT_KIT.md): Real Estate "giant word behind the agent", Construction "before/after wipe
slider with a yellow handle" + hazard-stripe wipes, "measurement lines with dimensions snapping
onto walls" in JetBrains Mono. Run once:
    python3 dev/build_editkit_designs.py   (from scripts/)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
TPL = HERE / "templates"
sys.path.insert(0, str(HERE / "scripts"))
from vve import templates  # noqa: E402

COLORS = {"type": "object", "additionalProperties": {"type": "string", "pattern": "^#[0-9A-Fa-f]{6}$"}}


def design(tid, name, renderer, description, niches, animation, content_schema, customization,
           duration, story, typo, pal, layers_gfx, ref_obs):
    cat = {"kt": "kinetic-typography", "tr": "transitions", "ed": "documentary-storytelling"}[tid[:2]]
    return {
        "schema_version": 1, "id": tid, "name": name, "category": cat, "version": "1.0.0",
        "description": description,
        "reference": {"site": "Edit Kit (Sahil Sharma, MIT)", "titles": [], "urls": [],
                      "observations": ref_obs},
        "research": {"classification": "E", "date": "2026-12-31",
                     "source": "third-party/edit-kit — skills/{reels,youtube}/references/presets.md"},
        "niches": niches,
        "aspects": ["9:16", "16:9", "1:1"],
        "typography": typo,
        "palette": pal,
        "animation": animation,
        "timing": {"fps": 30, "default_duration": duration},
        "easing": {"entry": "out_cubic with blur-in (the Edit Kit's smooth-zoom feel)", "exit": "in_quad fade"},
        "transition": {"in": "cut", "out": "cut"},
        "layers": {"graphics": layers_gfx, "ass": None, "video": "none (over footage)"},
        "sound_effects": ["kit SFX: 'hit' or 'pop' when the word lands (see vve/sound.py CUE_MAP)"],
        "rendering": {"renderer": renderer},
        "customization": customization,
        "storyboard": story,
        "preview": {"reference_preview": None},
        "content_schema": content_schema,
    }


kt11 = design(
    "kt-11", "Backdrop Word", "kt11_backdrop_word",
    "A giant condensed word slams in behind the speaker — HOPE, SOLD, DONE — and sits like a backdrop "
    "placed AWAY from the face, with a small mono label chip. Dark ink over footage by default; "
    "accent ink for dark backgrounds. Real Estate / Gadzhi look.",
    ["real estate", "construction", "business", "luxury", "gadzhi"],
    {"word_w": 0.94, "enter_scale": 1.14, "enter": 0.5, "enter_delay": 0.12, "exit": 0.35,
     "exit_scale": 1.06, "blur_em": 0.3, "ink_alpha": 0.85, "label_scale": 0.14,
     "label_gap": 0.38, "y_default": 0.42, "y_low": 0.70, "y_high": 0.26},
    {"type": "object", "required": ["word"],
     "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"}, "colors": COLORS,
                    "word": {"type": "string", "minLength": 1, "maxLength": 14},
                    "label": {"type": "string", "description": "small mono chip under the word (optional)"},
                    "variant": {"type": "string", "enum": ["ink", "accent"], "description": "ink = dark word over footage (default); accent = accent colour for dark footage"},
                    "anchor_y": {"type": "number", "minimum": 0.1, "maximum": 0.9,
                                 "description": "the face centre (set by the plan from face detection); the word goes to the opposite end"}}},
    [{"slot": "word / label", "type": "text", "description": "the giant word + optional chip"},
     {"slot": "variant", "type": "ink|accent", "description": "word colour mode"}],
    4.0,
    [{"t": 0.0, "beat": "word slams in, blurred, scaled 1.14 -> 1.0"}, {"t": 0.6, "beat": "label chip pops"},
     {"t": 3.6, "beat": "fade + blur out"}],
    {"family": "Anton", "weight": "regular", "case": "upper"},
    {"ink": "#0A0A0C", "accent": "#C9A24B", "chip": "#0A0A0C"},
    "giant Anton word at ~94 % width, drawn over the footage at 85 % alpha, scale-punch entry",
    "Real Estate preset: 'giant word behind the agent (HOPE, SOLD)' + big condensed numbers; placed away from the face.")
tr12 = design(
    "tr-12", "Before/After Wipe", "tr12_before_after_wipe",
    "The construction before/after slider: an off-white panel with a safety-yellow handle and a "
    "hazard-stripe leading edge sweeps across the cut, BEFORE / AFTER labels riding the handle.",
    ["transitions", "construction", "real estate", "renovation", "all short-form"],
    {"panel_w": 0.52, "panel_alpha": 0.96, "stripe_band": 0.14, "stripe_step": 0.055,
     "handle_w": 0.018, "knob_r": 0.028},
    {"type": "object",
     "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"}, "colors": COLORS,
                    "before": {"type": "string", "maxLength": 12, "description": "label on the covered side (default BEFORE)"},
                    "after": {"type": "string", "maxLength": 12, "description": "label ahead of the handle (default AFTER)"}}},
    [{"slot": "before / after", "type": "text", "description": "the two labels"}],
    1.2,
    [{"t": 0.0, "beat": "panel enters from the left"}, {"t": 0.6, "beat": "full cover, handle at centre"},
     {"t": 1.1, "beat": "panel exits right, revealing the next shot"}],
    {"family": "Anton", "weight": "regular", "case": "upper"},
    {"panel": "#F2F0EA", "hazard": "#FFC400", "handle": "#FFC400", "knob": "#141414", "label_ink": "#141414"},
    "off-white panel + hazard stripes + yellow handle, Anton labels",
    "Construction preset: 'before/after wipe slider with a yellow handle' + 'hazard-stripe diagonal wipe transitions'.")
ed09 = design(
    "ed-09", "Measurement Lines", "ed09_measurement_lines",
    "Construction callouts: an arrowed measure line draws on, end ticks snap in, and the "
    "measurement chip pops in the mono face — '24 ft' snapping onto walls. One or two measures, "
    "stacked with a stagger. Safety-yellow accents on a dark chip.",
    ["construction", "renovation", "real estate", "documentary", "diy"],
    {"line_len": 0.72, "line_alpha": 0.95, "draw": 0.55, "stagger": 0.75, "row_gap": 0.16},
    {"type": "object", "required": ["measures"],
     "properties": {"template_id": {"type": "string"}, "topic": {"type": "string"}, "colors": COLORS,
                    "measures": {"type": "array", "minItems": 1, "maxItems": 2, "items": {
                        "type": "object", "required": ["value"],
                        "properties": {"value": {"type": "string", "minLength": 1, "maxLength": 14},
                                       "label": {"type": "string", "maxLength": 18}}}},
                    "value": {"type": "string", "description": "single-measure shorthand (used when measures is absent)"},
                    "label": {"type": "string"}}},
    [{"slot": "measures[]", "type": "value + label", "description": "1-2 measurement callouts"}],
    4.0,
    [{"t": 0.1, "beat": "first line draws on left -> right"}, {"t": 0.5, "beat": "ticks snap, chip pops"},
     {"t": 0.85, "beat": "second measure, staggered"}],
    {"family": "JetBrains Mono", "weight": "medium", "case": "asis"},
    {"line": "#F2F0EA", "accent": "#FFC400", "chip": "#141414", "dim": "#9A9AA6"},
    "arrowed measure line + end ticks + mono measurement chip",
    "Construction preset: 'measurement lines with dimensions snapping onto walls' in JetBrains Mono.")

(TPL / "kinetic-typography/11-backdrop-word.json").write_text(json.dumps(kt11, indent=1) + "\n")
(TPL / "transitions/12-before-after-wipe.json").write_text(json.dumps(tr12, indent=1) + "\n")
(TPL / "documentary-storytelling/09-measurement-lines.json").write_text(json.dumps(ed09, indent=1) + "\n")
(TPL / "examples/kt-11.content.json").write_text(json.dumps(
    {"template_id": "kt-11", "topic": "real estate", "word": "SOLD", "label": "EP 03 · 1.7 MILLION"}, indent=1) + "\n")
(TPL / "examples/tr-12.content.json").write_text(json.dumps(
    {"template_id": "tr-12", "topic": "renovation", "before": "BEFORE", "after": "AFTER"}, indent=1) + "\n")
(TPL / "examples/ed-09.content.json").write_text(json.dumps(
    {"template_id": "ed-09", "topic": "site measurements",
     "measures": [{"value": "24 ft", "label": "SPAN"}, {"value": "11 ft", "label": "CLEAR HEIGHT"}]}, indent=1) + "\n")

for t, rel in ((kt11, "kinetic-typography/11-backdrop-word.json"),
               (tr12, "transitions/12-before-after-wipe.json"),
               (ed09, "documentary-storytelling/09-measurement-lines.json")):
    templates.load_design(TPL / rel)
    c = json.loads((TPL / "examples" / f"{t['id']}.content.json").read_text())
    templates._validate(c, t["content_schema"], f"example content for {t['id']}")
print("kt-11, tr-12, ed-09 written and validated")

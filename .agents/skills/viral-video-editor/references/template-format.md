# Template format

A template is **three separate things**. A JSON file alone is not a template.

| Part | File | Fixed / dynamic | Role |
|---|---|---|---|
| Design | `templates/<category>/NN-name.json` | fixed | identity, reference, classification, aspect list, typography, palette, animation parameters, timing, renderer name, `content_schema` |
| Content | `<anything>.content.json` (examples in `templates/examples/`) | dynamic | the words, numbers and accent choices for one video; validated against the design's `content_schema` |
| Renderer | `scripts/vve/renderers/<name>.py` | fixed | Python class registered under `rendering.renderer` that draws the design with the content |

## Design file (what `templates/schema.json` requires)

```json
{
  "id": "kt-01",                       // never changes once published (TEMPLATE_MAP.md)
  "name": "Word Impact",
  "category": "kinetic-typography",
  "reference": {                       // the MotionVid page(s) this design is modelled on
    "templates": ["https://motionvid.ai/templates/<slug>"],
    "preview_measured": "2026-12-28"   // date the public preview was frame-inspected
  },
  "research": { "classification": "E", "date": "2026-12-28" },   // E = exact recreation, X = extended, T = trend-based
  "aspects": ["9:16", "16:9", "1:1"],
  "duration": { "min": 2.5, "default": 4.0, "max": 8.0 },
  "typography": { "family": "Anton", "weight": "regular", "display": true },
  "palette": { "background": "#141210", "text": "#FFFFFF", "accent": "#F2D64B" },
  "animation": { "enter_sx": 0.3, "enter_sy": 2.8, "shrink_start": 1.45 },  // numbers only; the renderer reads them by name
  "timing":   { "words_per_second": 1.6 },
  "rendering": { "renderer": "kt01_word_impact", "layers": ["G"], "fps": 30 },
  "content_schema": { "type": "object", "required": ["line1", "line2"], "properties": { "line1": { "type": "string" }, "line2": { "type": "string" } } }
}
```

Rules: `palette` values are `#RRGGBB`; `animation` is a flat map of numbers (ratios of width /
height where the name says so); `duration` is in seconds; `aspects[0]` is the default. The
`animation` names are the renderer's contract with the design — the renderer must read them, not
hard-code values, so a designer can retune timing without touching code.

## Content file

Only what `content_schema` allows. Content never changes composition, colours or timing curves;
it may choose among accents the design offers. Example (`kt-01`):

```json
{ "line1": "ONE HIT.", "line2": "TWO PLAYERS." }
```

Timed caption content (`dc-01`) carries the words with source timestamps — these must come from
the transcription (Phase 4) or from the agent's listening, never invented:

```json
{ "words": [ { "text": "force", "start": 0.4, "end": 0.8, "emphasis": "accent" },
             { "text": "बल", "start": 0.4, "end": 0.8 } ] }
```

## Text fitting (no overflow, no clipping)

Every renderer measures text with Pillow **before** drawing and reduces the size until it fits:
`textlayout.fit_size(text, family, weight, max_width, max_lines, start, minimum)` returns the
size and the wrapped lines. Minimum sizes are design parameters (e.g. captions never below 7 %
of the width); if text cannot fit even at the minimum, the renderer wraps to more lines or the
content is rejected with a clear error — text is never silently clipped. Safe areas come from
`config/settings.json` (`aspects.<ratio>.safe`).

## Renderer

```python
from .base import Renderer, register

@register("kt01_word_impact")            # must equal rendering.renderer in the design
class WordImpact(Renderer):
    has_graphics = True                  # draws RGBA frames (G layer)
    has_ass = False                      # emits ASS events (A layer)

    def prepare(self):                   # called once: read design + content, measure text
    def graphics(self, t, frame):        # return an RGBA image for time t (if has_graphics)
    def ass(self, doc):                  # add ASS events (if has_ass)
    def video_filters(self):             # optional FFmpeg filters for the footage (V layer)
```

`self.ctx` gives `w, h, fps, design, content, settings, pal(key, fallback)`. Layers and the
pipeline are described in `rendering-guide.md`.

## Validating and rendering

```bash
bash scripts/_vve validate --template templates/kinetic-typography/01-word-impact.json \
                           --content templates/examples/kt-01.content.gaming.json
bash scripts/render --template <design.json> --content <content.json> --input <video> --output <mp4> --preview
```

`validate` checks the design against `schema.json`, the content against `content_schema`, and
that a renderer is registered for `rendering.renderer`. Exit codes: 0 ok, 1 runtime failure,
2 invalid arguments/template, 3 environment not ready, 4 plan not approved.

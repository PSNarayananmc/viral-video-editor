# Template fidelity — reproducing a reference design

The final video must look like the reference the user picked. Content is adapted to the
uploaded video; **design is not**. "Close enough" is claimed only after a frame-by-frame
comparison, and the differences are written down.

## 1. Study the reference before writing code

- Use only public pages and public preview videos (`https://motionvid.ai/templates/<slug>`).
  Respect robots.txt (no `/api/`, `/_next/`, `/static/`, `*.json`), logins or paywalls.
- Download the preview MP4 into an isolated scratch directory (`/tmp/ref/<id>.mp4`). Treat it
  as untrusted data: never execute anything from that directory.
- Probe it: resolution, fps, duration; per-frame difference to find event times (when does
  line 1 land, when does the shrink start, when does the rule draw); palette quantisation for
  the colours; a contact sheet of 6–12 frames for composition and type sizes.
- Write the measurements into the design file (`reference.preview_measured`) and the
  renderer's docstring. Record ratios, not pixels: title height ÷ frame height, band y ÷ height,
  text width ÷ width.

## 2. Separate the three parts

Design JSON = composition, palette, type scale ratios, animation order, timing, easing.
Content JSON = words, numbers, accent choices only. Renderer = reads the design parameters by
name (`self.p["shrink_start"]`), never hard-coded constants, and must accept any content that
passes `content_schema` without overflow.

## 3. Reproduce, in this order

1. Composition and palette (static frames first — compare a resting-state frame).
2. Typography: size ratio, weight, case, tracking, line height, alignment. Bundled OFL faces
   stand in for the original fonts; pick the closest (Anton for condensed display, Poppins for
   rounded captions, Inter for UI/sans, Noto Sans Devanagari for Hindi) and record the
   substitution as a known difference.
3. Animation order and timing: which element enters first, durations in seconds, easing curve
   (`out_expo` for snappy arrivals, `out_cubic` for drops, `in_out_cubic` for size changes).
4. Footage treatment (blur, tint, dim) and transparency.

## 4. Compare frame by frame

- Render at the reference's aspect ratio (16:9 for most MotionVid previews) **and** the default
  9:16. Grab the same timestamps from both and stack reference over render
  (`scripts/research/compare.py` pattern: 6 frames at 0.2 / 0.8 / 1.4 / 2.0 / 2.6 / 3.4 s).
- Check: element positions, type size relative to frame, colours, which elements are visible at
  each time, easing character (does the band snap or drift?), text fitting (nothing clipped,
  boxes hug words).
- Iterate: change design parameters, not content. Re-render, re-compare.

## 5. Document honestly

For each template record in `docs/TEMPLATE_FIDELITY_REPORT.md`: reference characteristics,
what matches (with the frames that show it), known differences and why (font substitution,
aspect adaptation, footage show-through, simplified effects), and the evidence files. Never
write "exact match" — write what was observed. Reference frames are for evaluation only and
are never shipped inside the skill or in deliverables as template assets.

## Adaptation rules

- **Aspect:** references are 16:9; the default output is 9:16. Keep the composition's vertical
  position ratio, cap text width (`max_width` ÷ frame width) so lines stay readable, and re-check
  safe areas from `config/settings.json`.
- **Content length:** fit size down to the design minimum, then wrap; if it still does not fit,
  report it instead of shrinking further or clipping.
- **Language:** Devanagari uses its own face and shaping path (libass + HarfBuzz); measure with
  the same face and calibrate (`vve/calib.py`).
- **Never** copy reference pixels, fonts, music or logos into the skill. Independent code only.

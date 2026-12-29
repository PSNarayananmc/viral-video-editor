# Rendering guide

## Pipeline

```
source.mp4 ──► fps,scale,crop,setsar ──► [V] video_filters (gblur, eq, …) ──► overlay ◄── [G] RGBA frames (Pillow, rawvideo pipe)
                                                                        │
                                                          [A] ASS events (libass) ◄── ass=filename=…
                                                                        ▼
                                                     libx264 CRF 18 · yuv420p · AAC 192 kbps · +faststart
```

| Layer | Produced by | Good for | Cost |
|---|---|---|---|
| **A** ASS | `asswriter.AssDoc` → `ass=` filter | text, word-timed captions, vector boxes, `\t` tweens | cheap (libass) |
| **G** Graphics | `Renderer.graphics(t, frame)` → RGBA → `overlay` | textures, shapes, icons, anything Pillow draws | ~20–80 ms/frame at 1080×1920 |
| **V** Video | `Renderer.video_filters()` → FFmpeg filters | blur, tint, saturation of the footage | inside ffmpeg |

A renderer sets `has_ass` / `has_graphics` and implements only what it needs; unused layers are
omitted from the filter graph. Frames are written from a thread while `communicate()` runs.

## Environment

Everything is per-user under `VVE_HOME=~/.local/share/viral-video-editor` (override with the
env var): `venv/` (Python 3.11 via uv), `bin/ffmpeg` + `bin/ffprobe` (static build with libass,
HarfBuzz, FreeType, FriBidi, libx264), `fonts/` (OFL), `fonts.conf`, `cache/`. `scripts/_vve`
sets `FONTCONFIG_FILE`, `PYTHONPATH` and the ffmpeg paths and execs `python -m vve`. Nothing in
the skill replaces system packages. Exit codes: 0 ok · 1 runtime · 2 arguments · 3 environment ·
4 not approved.

## Text: Pillow measures, libass draws

libass sizes fonts from its own metrics, which differ from Pillow's em size (measured ≈ 0.57×
for Poppins SemiBold and ≈ 0.51× for Noto Sans Devanagari on this build). `vve/calib.py`
renders a probe word once per face, compares ink size and offset with Pillow, and caches
`{"scale", "dx", "dy"}` in `cache/ass_calibration.json`. Caption renderers use it so a box drawn
from Pillow's glyph bbox sits exactly around the word libass draws:

```python
cal = calib.calibration()[ass_name]
size_ass = size * cal["scale"];  x = px - cal["dx"] * size / 100;  y = py - cal["dy"] * size / 100
doc.event(start, end, word, style, override=f"\\an7\\pos({x:.0f},{y:.0f})\\fs{size_ass:.0f}")
```

Delete the cache file (or run `python -m vve.calib`) after changing fonts or FFmpeg builds.

## Lessons that cost time (do not repeat)

- `\an4` is **middle-left**; use `\an7` for top-left anchoring.
- Override blocks go after the `Dialogue:` fields and before the text: `Dialogue: 0,0:00:00.00,…,,{\an7\pos(…)}`.
  `AssDoc.event()` does this; putting `{…}` earlier yields "0 events".
- A vector drawing (`\p1`) is the event **text**, not part of the override:
  `doc.event(t0, t1, rounded_rect_path(...), style, override="\\an7\\pos(0,0)\\p1\\bord2\\1c&H..&")`.
  With `\an7\pos(0,0)` one drawing unit is one pixel at PlayRes = output size.
- `\fscx/\fscy` scale about the alignment anchor; entering words scaled from `\an7` grow
  downward-right. Accept it or centre on `\an5` with measured offsets.
- `Popen.communicate()` closes stdin — write frames from a thread, signal an `Event`, then call
  `communicate()`.
- Cast box coordinates to int before `ImageDraw.rounded_rectangle`.
- `-map` the label returned by `build_graph()` (it changes when there is no ASS layer).

## Performance (measured 2026-12-29, 2 vCPU, 1080×1920 @ 30 fps)

| Template | Graphics per frame | Wall time for the clip | Peak RSS (ffmpeg / python) |
|---|---|---|---|
| kt-01 (G: paper texture cached, words per frame) | ~28 ms | ~3.9 s for 4 s | ~660 MB / ~240 MB |
| ci-02 (G: tint + grid + rotating soft icon + sweep) | ~75 ms | ~9.5 s for 4 s | ~650 MB / ~140 MB |
| dc-01 (A only) | 0 ms | ~4.5 s for 6 s | ~600 MB / ~45 MB |
| proof (G: many elements) | ~190 ms | ~30 s for 5 s | ~670 MB / ~160 MB |
| kt-01 preview (540×960, ultrafast) | ~12 ms | ~1.4 s for 4 s | ~140 MB / ~100 MB |

Cache anything that does not change per frame (textures, grid, icon at 2° steps). Blur is the
expensive call — precompute blurred layers at a few sizes instead of per frame.

## Adding a renderer

1. Design file in `templates/<category>/` with `rendering.renderer` = your registry name.
2. `scripts/vve/renderers/<name>.py` with `@register("<name>")`, import it in
   `renderers/__init__.py`.
3. Content example in `templates/examples/`, then `scripts/_vve validate` and `render --preview`.
4. Compare against the reference (`references/template-fidelity.md`) and record the result.

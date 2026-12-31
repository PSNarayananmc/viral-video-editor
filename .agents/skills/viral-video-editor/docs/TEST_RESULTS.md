# Test results

## Real speech: transcription end to end (2026-12-31)

faster-whisper **small** (int8, CPU, 2 vCPU) run on a real public-domain speech clip through the
skill's own pipeline — no hand-timed samples involved:

- Clip: the 11 s JFK inaugural excerpt (public domain, US-government work), fetched from
  `raw.githubusercontent.com/openai/whisper/main/tests/jfk.flac`.
- `scripts/transcribe --input … --out …`: **22 words, 1 segment, language `en` auto-detected at
  0.94, 0 uncertain words, 4.1 s**. The transcript is the correct famous line ("And so, my
  fellow Americans, ask not what your country can do for you, ask what you can do for your
  country."); word timestamps are monotonic and plausible (0.00–10.34 s) and
  `uncertain-words.md` came out empty (all probabilities ≥ 0.51).
- Full chain on the same clip: transcript → `plan --action build --style bold-impact` →
  dc-12 captions rendered over the clip. The caption groups follow the real word timings
  ("and so" · "my fellow" · "americans," · "ask not what" · …), and the characters enter
  blurred and sharpen on schedule.
- Dependency finding: the requirements pin `av>=14,<16` is load-bearing — **av 19 removes the
  `metadata_errors` argument faster-whisper passes** (the sandbox had av 19 outside the pin and
  failed; installing the pinned av 15 fixed it). A clean `install.sh` install never sees this.

Still untested on real speech: Hindi and Hinglish ASR (the language path is code-reviewed and
the detector reports `en` correctly here, but no real Hindi/Hinglish recording has been run).

## With the Edit Kit styles (2026-12-31, evening)

The library is now **94 templates** (91 + kt-11 Backdrop Word, tr-12 Before/After Wipe,
ed-09 Measurement Lines — looks ported from the owner's Edit Kit style presets, MIT).

| Check | Result |
|---|---|
| Full library test `scripts/tests/run_all.sh` — previews of all 94 templates | **94 / 94 rendered, 0 failed** |
| Final renders — kt-03, dc-02, dc-11, dc-12, **kt-11**, ci-07, st-06, gm-05, pc-03, ed-05, **ed-09**, sm-05, in-04, mi-03, ex-01, tr-08, tr-09, li-01 | **18 / 18**; `verify` all PASS |
| Both aspects for all 94 (`scripts/research/render_all.py`, 16:9 + 9:16) | **188 / 188 rendered** |
| `scripts/theme` (footage theme designer) | measured the navy fixture as dark/cool, picked a warm gold accent at 6.0:1 (need ≥ 3), correct empty regions; all 11 style ids run |
| `plan --style gadzhi --brand acme` | style + brand palette applied to kt-11/ed-09 scene colours (dc-12 ink untouched), gadzhi policy (no cut flash, zoom 0.10, sparse SFX) honoured; 3-scene plan preview renders and verifies |
| Sound doctrine (`vve/sound.py`) | generic cue names (`pop`/`hit`/`shimmer`) resolve to kit sounds via CUE_MAP; every cue is peak-normalised to −17 dBFS (measured per file) before its trim; music bed at 0.35 under the sidechain duck |
| kt-11 / tr-12 / ed-09 | numerically checked: the giant word renders and holds; the wipe panel covers 0 % → 48 % → 0 % across the cut with the yellow handle visible; the measure line + ticks + mono chip land |

## With the Creator Edit Kit (2026-12-31)

Same temporary environment (system Python 3.12, Pillow, FFmpeg 7.1.6; fonts in `/tmp/vve-home`,
kit fonts copied from the skill's `fonts/`). The library is now **91 templates** (80
MotionVid-modelled + li-01…li-06 + dc-11 from the AM pack + dc-12/tr-09…tr-11 from the owner's
Creator Edit Kit).

| Check | Result |
|---|---|
| Full library test `scripts/tests/run_all.sh` — previews of all 91 templates | **91 / 91 rendered, 0 failed** |
| Final renders — kt-03, dc-02, dc-11, **dc-12**, ci-07, st-06, gm-05, pc-03, ed-05, sm-05, in-04, mi-03, ex-01, tr-08, **tr-09**, li-01 | **16 / 16**; `verify` all PASS |
| Both aspects for all 91 (`scripts/research/render_all.py`, 16:9 + 9:16) | **182 / 182 rendered** |
| Kit template sources | vendored at `kit/` (the kit's own files: typo.css + Caption Studio numbers for dc-12, the white-overlay MP4s for tr-09…tr-11, zoom-punch.js for `vve/zoom.py`, LUTs, SFX/music) |
| dc-12 kit captions | rendered 9:16/16:9 + dark/center/anchor variants and numerically checked: ink present in the safe band, entry staggered (bright-pixel count grows as characters settle), exit blur-fade |
| tr-09…tr-11 white overlays | frame-by-frame luminance profile matches the kit's own MP4s (flash: 0 % → 100 % white in 2 frames, gone by 0.5 s; sheet: symmetric cover at 0.27 s; dip: hold 1.5 s); 16:9/1:1 renders cover-crop correctly |
| Kit plan treatment end-to-end | `plan build` (grade + face-centred zoom + flash on cut + music/whoosh) → approval gate holds (exit 4) → final render → **verify ok** (−14.1 LUFS, −1.6 dBTP, drift −55 ms) → deliver package |
| Kit sound | music bed ducked under the voice (sidechain), SFX cue at 0 s, mix limited at −1.5 dBTP before the −14 LUFS normalisation; `audio.normalize` now falls back to dynamic loudnorm when the linear gain would exceed peak headroom |
| Comparison sheets | `download/fidelity/compare_1…10.jpg` (MotionVid-modelled templates vs references; the AM and kit templates have no MotionVid reference) |

## With the Alight Motion pack (2026-12-30, evening run)

Same temporary environment as below (system Python 3.12, Pillow 11.3, FFmpeg 7.1.6; fonts in
`/tmp/vve-home`). The library is now **87 templates** (80 MotionVid-modelled + li-01…li-06 and
dc-11 from the owner's AM preset pack).

| Check | Result |
|---|---|
| Full library test `scripts/tests/run_all.sh` — previews of all 87 templates | **87 / 87 rendered, 0 failed** |
| Final renders — kt-03, dc-02, **dc-11**, ci-07, st-06, gm-05, pc-03, ed-05, sm-05, in-04, mi-03, ex-01, tr-08, **li-01** | **14 / 14**; `verify` all PASS |
| Both aspects for all 87 (`scripts/research/render_all.py`, 16:9 + 9:16) | 174 / 174 rendered |
| AM template sources | parsed from `third-party/alight-motion-pack/` (12 XML files) via `vve/amxml.py` → `docs/research/amxml_measurements.json`; `scripts/amxml <file.xml>` re-extracts one |
| dc-11 caption styles | `pop · open · slide · zoom · popup · wave` each rendered on the "hello friends kaise ho" example and inspected (stills in `download/pipeline-test`-style crops) |
| Comparison sheets | `download/fidelity/compare_1…9.jpg` (80 vs MotionVid references, li-* vs their AM preset specs) |

## Re-run after fidelity pass 2 (2026-12-30, later the same day)

The sandbox had been recycled again, so this run used a **temporary environment**: system Python 3.12
with Pillow 11.3 / numpy 2.1.3, system FFmpeg 7.1.6 (libass present), the same OFL fonts in
`/tmp/vve-home` (built by `scripts/research/env_tmp.sh`). The shipped `install.sh` path (uv Python
3.11 + static FFmpeg n9.1) is what the earlier run below used; it was not re-run here.

| Check | Result |
|---|---|
| Full library test `scripts/tests/run_all.sh` — previews of all 80 templates with their example content | **80 / 80 rendered, 0 failed** (dc-01 and kt-01 now have a default example file); wall median 1.9 s, max 7.3 s per clip; graphics median 15 ms/frame, max 61 ms/frame |
| Final renders (1080×1920, H.264 CRF 18, AAC, loudness-normalised) — kt-03, dc-02, ci-07, st-06, gm-05, pc-03, ed-05, sm-05, in-04, mi-03, ex-01, tr-08 | 12 / 12; wall median 8.1 s, max 22.8 s; graphics median 60 ms/frame |
| `verify` on the finals | 12 / 12 pass (h264, 1080×1920, 30 fps, AAC, drift < 100 ms, loudness within 1.5 LU of −14, true peak ≤ −1 dBTP + 0.3, no black segment ≥ 1 s) |
| Both aspects for all 80 (`scripts/research/render_all.py`, 16:9 + 9:16 previews) | 160 / 160 rendered |
| Reference comparison sheets (all 80, `download/fidelity/compare_1…8.jpg`, reference frames not in the repository) | reviewed; 30 templates re-laid out in this pass — list in `TEMPLATE_FIDELITY_REPORT.md` |
| `plan build` with a faces file (synthetic face in the lower third) and `--platform instagram` | dc-01 scene got `anchor_y 0.385`, zone **above-head** ("face occupies the lower frame (top at 0.50 H)"); kt-01 scene (no face samples) stayed at 0.66; `anchor_y` written into the dc-01 content |
| Final render **before** approval | refused, **exit 4** |
| `plan approve` → final render (dc-01 `caption_style: karaoke` + kt-01) | 2 scenes, 7.0 s, **−14.0 LUFS, −12.2 dBTP** (synthetic sine audio), A/V drift −71 ms, verify all PASS; frame at 2.5 s shows the karaoke fill on the spoken word in the upper caption zone |
| `deliver` | `fixture/`: `fixture.mp4`, `cover.jpg`, `edit-plan.json`, `suggestions.md` |
| Caption looks | `box`, `karaoke`, `highlighter`, `neo-minimal`, `line-focus` each rendered on the physics example (dc-01, 9:16) and inspected on stills |

Reproduce the pipeline check with `scripts/research/pipeline_test.sh <out-dir>`.


---

# Earlier run (2026-12-30, uv Python 3.11 venv + static FFmpeg n9.1)

Environment: dev sandbox, Debian 13, 2 vCPU, 8 GB RAM, no GPU. Per-user install via `install.sh`
(Python 3.11.18, Pillow 13, numpy 2.4.6, jsonschema, opencv-python-headless 4.14, faster-whisper
1.2.1, ctranslate2, PyAV; static FFmpeg n9.1 with libass/HarfBuzz/libx264; 9 OFL font families;
Natural Earth data; YuNet model). **Ubuntu 20.04 is the designed target and was not available.**

Reproduce: `bash scripts/tests/run_all.sh <out-dir>` (≈ 5 min). Outputs in `download/phase3/`:
`preview/<id>.mp4` (80), `final/<id>.mp4` (12), `stats/*.json`, `verify/*.json`,
`review_<category>.jpg` (reference frames beside our frames, 12 sheets).

## 1. Environment

`doctor`: **PASS**, 0 failed, 0 warnings. `install.sh` ran from a clean sandbox twice (the sandbox
was recycled mid-project) — idempotent, reuses downloads. No system packages changed.

## 2. Template library (80 templates)

| Check | Result |
|---|---|
| Design files validate against `schema.json` | 80 / 80 |
| Renderer registered for every design | 80 / 80 |
| Example content validates against each `content_schema` | 87 content files |
| Preview render (540×960, 0.5 s / 1.5 s / 3.0 s inspected on review sheets) | **80 / 80 rendered, 0 failed** |
| Preview wall time | median 1.8 s, max 5.5 s per clip; graphics median 15 ms/frame, max 46 ms/frame |
| Final renders (1080×1920, H.264 CRF 18, AAC, loudness-normalised) — kt-03, dc-02, ci-07, st-06, gm-05, pc-03, ed-05, sm-05, in-04, mi-03, ex-01, tr-08 | 12 / 12; wall median 8.2 s, max 21.2 s; graphics median 59 ms/frame |
| `verify` on the finals | 12 / 12 pass (h264, 1080×1920, 30 fps, AAC, drift < 100 ms, loudness within 1.5 LU of −14, true peak ≤ −1 dBTP + 0.3, no black segment ≥ 1 s) |
| Aspects | 9:16 default for all; 16:9 and 1:1 exercised on kt-01 (Phase 2); `--aspect` accepted everywhere |
| Devanagari | kt/dc bilingual and dc-01 Hindi render with correct shaping |

## 3. Pipeline (synthetic 11 s clip + hand-timed transcript fixture)

| Step | Result |
|---|---|
| `analyze` | pace 125 wpm, keywords, hook candidates written (`analysis.md`) |
| `plan build` (dc-01 + kt-01 scenes) | storyboard JSON + markdown with per-scene caption anchor |
| Final render **before** approval | refused, **exit 4** ("plan not approved") |
| `plan approve` → final render | 2 scenes rendered over the source, concatenated, audio normalised: **−13.4 LUFS, −3.5 dBTP** (target −14 / −1), A/V drift −23 ms, verify all PASS |
| Rebuilding the plan after approval | approval invalidated (hash) → deliver refused until re-approved — correct behaviour |
| `deliver` | `output/speech/`: `speech.mp4`, `cover.jpg`, `edit-plan.json`, `suggestions.md` |
| `faces` | YuNet loaded; 0 faces on the fixture (correct); Haar fallback path exercised earlier |
| `refresh-templates` | public catalogue compared with the stored copy: 2 new templates reported (e.g. "Flip Clock Transition"); templates/ untouched |

## 4. Not tested (honest list)

- **Real speech transcription.** huggingface.co blocked model downloads from this sandbox (HTTP
  429). `transcribe` is standard faster-whisper usage but ran only against a hand-timed fixture.
  English, Hindi and Hinglish accuracy are therefore **unverified**.
- Ubuntu 20.04; real user footage; 24/60 fps, mono, no-audio or rotated inputs; failure paths
  (corrupted input, low disk, interrupted render).
- Frame-by-frame fidelity for the 77 new templates (contact-sheet review only); see
  `TEMPLATE_FIDELITY_REPORT.md`.
- Face detection on footage that actually contains faces.

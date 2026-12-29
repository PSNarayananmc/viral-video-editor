# PLAN — `viral-video-editor` skill

Phase 1 document, 2026-12-28. **Status: Phase 1 complete, waiting for `approved` before any script
or template is implemented.**

Companion documents: `TEMPLATE_MAP.md` (80-template map), `MOTIONVID_RESEARCH.md`,
`RESEARCH.md`, `SYSTEM_COMPATIBILITY.md` (inspection, dependencies, renderer feasibility),
`research/motionvid_catalog.json` (catalogue metadata).

## 1. What is being built

An Antigravity skill at `.agents/skills/viral-video-editor/` that lets the agent edit a user's video
into a short-form edit with motion graphics, dynamic captions and transitions, using **80 local
motion-graphics templates** implemented with FFmpeg + libass + Pillow. No web app, no desktop app,
no timeline editor, no external LLM API. The agent (Antigravity) makes the creative decisions;
local scripts do deterministic work.

## 2. Responsibility split

| Antigravity agent (creative) | Local scripts (deterministic) |
|---|---|
| Understand the request and niche; ask which video if ambiguous | `doctor` — environment check |
| Read the transcript, identify hooks, key statements, pauses, uncertain words | `transcribe` — faster-whisper, word timestamps, language, confidence |
| Choose editing intensity and exactly three templates, with reasons | `analyze` — pace, pauses, repeated words, silence, candidate hook windows (numbers only) |
| Build the storyboard and edit plan; revise after feedback | `plan` — validate edit-plan JSON, compute layout/safe zones/face boxes, expand to render jobs |
| Review sampled frames, request fixes, write title/caption/hashtags | `render` — preview and final renders; `verify` — automated checks + sample frames |
| Keep MotionVid research current (with user approval) | `refresh_templates` — re-check references, flag stale trend evidence, propose changes |

All decisions travel in `edit-plan.json` (schema in `references/edit-plan-schema.md`, Phase 4).
The agent never edits videos by hand: it edits the plan and re-runs `render`.

## 3. Rendering engine design

Three layers, composed by FFmpeg (details and probe results in `SYSTEM_COMPATIBILITY.md`):

| Layer | Technology | Used for |
|---|---|---|
| **A** — text | ASS subtitles rendered by libass | captions, kinetic typography, lower thirds, titles |
| **G** — graphics | procedural RGBA frames from Pillow, streamed to `overlay` | cards, charts, shapes, masks, split-flap, maps, HUD elements |
| **V** — video | FFmpeg filters (`scale`/`crop` expressions, `overlay` + alpha, `gblur`, speed) | reframing to 9:16, punch-ins, transitions, speed ramps |

Default output: 1080×1920, 30 fps, H.264 (`libx264`, CRF 18–20, `yuv420p`, `+faststart`), AAC
192 kb/s, loudness normalised to about −14 LUFS (two-pass `loudnorm`). Also 16:9 (1920×1080) and
1:1 (1080×1080). Source resolution is never upscaled beyond the target box; smaller sources are
fitted and blurred-filled. Preview: 540×960, `ultrafast`, watermarked "PREVIEW".

## 4. Template system

### Definition of done for a template

A template exists only when **all** of the following are present:

1. `templates/<category>/<nn>-<name>.json` validating against `templates/schema.json`.
2. A renderer implementation reachable through the JSON's `renderer` field (a Python class composed
   from the shared primitives), with unit tests that assert at least two frames differ in the
   intended way.
3. A rendered 3-second sample in the category test suite, inspected by the agent (frames viewed).
4. Metadata: unique ID, name, category, version, description, MotionVid reference URL(s) where
   applicable, research classification and date, niches, aspect ratios, typography, palette,
   animation sequence, timing, easing, transition behaviour, graphic layers, sound-effect
   suggestions (names only), rendering instructions, customization parameters, example storyboard,
   preview info.

"A JSON configuration alone does not count" is enforced by `templates/index.json` refusing to list
templates without a renderer, and by the `refresh_templates` duplicate/missing-renderer check.

### Shared primitives (Phase 2)

- Easing library (linear, ease-in/out, cubic, back-out overshoot, elastic settle, expo).
- Keyframe tracks (`t → value`) with per-property interpolation.
- Text layout: font loading (Pillow + bundled OFL fonts), measurement, wrapping, multi-line
  alignment, Devanagari-aware line breaking (no breaks inside conjuncts; break at spaces/danda).
- Shapes: rounded cards, pills, rules, arrows (straight/curved), rings, bars, strokes with
  draw-on animation, torn-paper and noise textures (procedural), simple gradients.
- Masking helpers: circle reveal, band wipe, slice offset (glitch).
- Layer emitters: ASS event writer (A) and RGBA frame iterator (G).
- Layout engine: safe zones for 9:16/16:9/1:1 (top 12 %, bottom 18 %, right 12 % excluded on
  9:16), face-box avoidance, caption slot (lower third area above the bottom zone).

### Customisation

Every template exposes: text slots, accent colour (default from `config/settings.json`), font
pair (max two families per video), position anchor, in/out timing, hold duration, intensity
(low/normal/high). The agent sets these in the edit plan; defaults produce the reference look.

## 5. Automatic editing workflow (as required by the brief)

| Step | Script / actor | Output |
|---|---|---|
| 1 Diagnose | `doctor`, `plan --probe` (ffprobe) | duration, resolution, fps, aspect, audio streams, size, codec |
| 2 Transcribe | `transcribe` | `transcript.json` (words with start/end/confidence/language), `transcript.txt`, `uncertain-words.md` |
| 3 Analyse | `analyze` | pace (words/min), pauses, repeated words, silence, candidate hook windows, key phrases; the agent interprets |
| 4 Select three templates | agent, with `plan --recommend` listing candidates by niche | template IDs + reasons |
| 5 Storyboard | agent → `edit-plan.json` | table: time, spoken line, layout, zoom, caption treatment, graphic, animation, sound |
| 6 Approval | **agent stops; waits for explicit user approval** | approved plan |
| 7 Preview | `render --preview` | low-res MP4 + sample frames |
| 8 Final render | `render` | MP4 |
| 9 Verify | `verify` + agent frame review | report; fixes go back to the plan |
| 10 Deliver | `plan --deliver` | `output/<video-name>/` with final MP4, cover image, edit-plan JSON, template IDs, title, caption, hashtags |

Rules: the original video is never modified (read-only input, output in a separate directory);
no final render before approval; every modification = plan update + re-render.

## 6. Transcription and content understanding

- `faster-whisper` on CPU (`int8`) by default; GPU (`float16`/`int8_float16`) only if detected.
- Languages: English, Hindi, Hinglish (mixed). Model chosen by RAM/VRAM table in
  `SYSTEM_COMPATIBILITY.md`; downloads never exceed budget; model cache under the skill data dir.
- Output: full transcript, word timestamps, sentence segmentation (pause + punctuation),
  per-word confidence, uncertain-word list (low `avg_logprob`, high `no_speech_prob`, or mixed-script
  tokens), optional speaker turns from pause patterns (experimental; labelled as such).
- Names and key phrases are **never rewritten automatically**; uncertain words are shown to the user.
- Analysis never proposes a cut that changes meaning; silence removal keeps ≥ 0.15 s handles.

## 7. Project structure (to be created in later phases)

```
.agents/skills/viral-video-editor/
├── SKILL.md                 (Phase 5)   ├── scripts/  doctor · transcribe · analyze · plan · render · verify · refresh_templates
├── README.md                (Phase 7)   ├── templates/ index.json · schema.json · 12 category dirs (80 files)
├── install.sh               (Phase 2)   ├── references/ edit-plan-schema.md · template-format.md · rendering-guide.md · troubleshooting.md
├── requirements.txt         (Phase 2)   ├── config/settings.json
├── .gitignore               (Phase 2)   └── docs/ PLAN · RESEARCH · MOTIONVID_RESEARCH · TEMPLATE_MAP · SYSTEM_COMPATIBILITY ·
                                            LICENSES · TEMPLATE_CATALOG · KNOWN_ISSUES · TEST_RESULTS (last four created when their phases run)
```

Script rules: each script runs standalone, supports `--help`, validates arguments, uses exit codes
`0` ok / `1` runtime failure / `2` invalid arguments / `3` environment not ready / `4` plan not
approved, prints readable progress, never fails silently.

## 8. Development phases and gates

| Phase | Scope | Gate |
|---|---|---|
| **1 (this)** | system inspection, MotionVid catalogue study (196 previews inspected), trend research, renderer evaluation, 80-template map, architecture, dependencies, risks | **User: `approved`** |
| 2 | isolated environment (`uv` 3.11, pins, static FFmpeg, OFL fonts), five-second renderer proof (typography + moving graphics + transition + transparency), three prototype templates (`kt-01`, `ci-02`, `dc-01`) rendered on real footage, frames inspected, performance logged | **Prototype approval** |
| 3 | remaining 77 templates with renderers and tests; schema validation; index; catalogue; one render per category inspected | Review |
| 4 | doctor / transcribe / analyze / plan / render / verify; edit-plan schema; refresh_templates | Review |
| 5 | `SKILL.md`, natural-language activation tests ("make this viral", "add captions", …) | Review |
| 6 | integration tests, output verification on real files, `TEST_RESULTS.md`, `KNOWN_ISSUES.md` | Review |
| 7 | README, LICENSES, final catalogue, delivery | Acceptance |

## 9. Testing plan (to be executed; no results exist yet)

- Installation: clean `uv` env; FFmpeg build check; font check; Ubuntu 20.04 checklist on the
  target machine (cannot be done in this sandbox).
- Transcription: English, Hindi, Hinglish samples; word timestamps; uncertain-word handling.
- Video: portrait, landscape, square; 24/30/60 fps; 720p/1080p; mono/stereo/no-audio inputs.
- Failure paths: missing FFmpeg, missing fonts, offline, corrupted input, unsupported codec, low
  disk, missing model, interrupted render.
- Output: ffprobe resolution/fps/codec, audio–video drift < 100 ms, loudness ≈ −14 LUFS, no
  clipped text, no missing graphics, no unexpected black frames; frames inspected by the agent.
- Results go to `docs/TEST_RESULTS.md`; unresolved items to `docs/KNOWN_ISSUES.md`. Untested
  items are never labelled verified.

## 10. Risks and open decisions

Risks are listed in `SYSTEM_COMPATIBILITY.md` §7. Decisions requested from the user:

1. **Prototype set** — confirm `kt-01 word-impact`, `ci-02 chapter-card`, `dc-01 highlight-captions`
   as the three Phase 2 templates (or name others from `TEMPLATE_MAP.md`).
2. **Fonts to bundle (all OFL)** — proposed: Inter (UI/body), Bebas Neue (condensed display),
   Source Serif 4 (editorial), Noto Sans Devanagari (Hindi). Maximum two families are used per video.
3. **Gaming templates** — MotionVid has no gaming category; the eight gaming templates are
   independent HUD-style designs. Confirm or replace some with other categories.
4. **Python 3.11 pins** — numpy ≤ 2.4.6 and scipy ≤ 1.17.1 are required for 3.11 (newer releases
   dropped 3.11 wheels). Alternative: allow Python 3.12 via `uv`. Default: keep 3.11 as specified.
5. **FFmpeg on target** — default plan uses a per-user static FFmpeg and falls back to the system
   4.2.7 build with reduced transitions. Confirm this is acceptable.
6. **Map data** — `st-03 map-spotlight` needs bundled public-domain borders (Natural Earth). Confirm.

## 11. Phase 2 status (2026-12-29) — prototype built, waiting for approval

Phase 2 is complete and **stopped at its gate**. Built: `install.sh`, `requirements.txt`,
`config/settings.json`, `SKILL.md` (status-aware), `scripts/_vve`, `doctor`, `render` (preview /
final, 9:16 · 16:9 · 1:1), `proof`, `validate`, the `vve` package (env, easing, textlayout,
graphics, asswriter, calib, templates, render), three renderers (`kt01_word_impact`,
`ci02_chapter_card`, `dc01_highlight_captions`), their design and example content files, the
schema, `references/` (template-format, template-fidelity, rendering-guide) and the Phase 2
reports (`PHASE2_READINESS`, `TEMPLATE_FIDELITY_REPORT`, `TEST_RESULTS`, `LICENSES`,
`KNOWN_ISSUES`). `doctor` passes with 0 warnings; 18 test renders verified (0 ms A/V drift).
Deviations from this plan: Anton replaces Bebas Neue as the display face (closer to the
measured references); `SKILL.md` was created now instead of Phase 5 so the skill is
discoverable; a Pillow↔libass calibration step was added. Template IDs are unchanged.
**Next:** Phase 3 (remaining 77 templates) starts only after explicit prototype approval.

## 12. Phases 3–7 status (2026-12-30) — complete, pending user acceptance

Built after blanket approval: all 80 templates (design + content + renderer, `TEMPLATE_CATALOG.md`),
transcription (`faster-whisper`; model download blocked in the sandbox, tested with a fixture),
analysis, face detection (YuNet + Haar fallback), edit plans with approval enforcement (exit 4),
plan rendering with concatenation, loudness normalisation (−14 LUFS / −1 dBTP), verification,
delivery packaging, `refresh_templates` (report-only), the companion skill `motion-prompt-creator`,
and the full test matrix (`scripts/tests/run_all.sh`). Ubuntu 20.04 remains untested here.

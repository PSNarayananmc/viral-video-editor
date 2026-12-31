---
name: viral-video-editor
description: >-
  Edits an uploaded video into a viral-ready short using 94 motion-graphics templates — 80 modelled on
  MotionVid, six long-form intros + AM subtitles from the owner's Alight Motion pack, and the
  owner's Creator Edit Kit as the default look: kit captions (lowercase Inter Display Black with
  one italic serif accent word, per-character slide + fade + blur), white-flash/sheet cut
  transitions, face-centred zoom punch, LUT grade, and kit SFX + music. Also kinetic typography,
  word-timed dynamic captions (English, Hindi, Hinglish), cinematic chapter cards and lower
  thirds, transitions, documentary lists and quotes, gaming HUD overlays, podcast audiograms,
  educational explainers, social CTAs, charts, minimal titles and experimental titles. The
  owner's Edit Kit styles are the priority path: pick one of its 11 presets (Gadzhi, Vox, Bold
  Impact, Real Estate, Construction, …) before templates, with a footage-based theme designer
  and client brand kits. Use when the user asks to "make
  this video viral", "add captions", "edit this for Reels/Shorts", wants a
  MotionVid-style template applied, or asks for a storyboarded edit plan. Fully local: FFmpeg +
  libass + Pillow + faster-whisper on Python 3.11; no external AI APIs.
---

# Viral Video Editor

**Status: complete library (2026-12-31, updated with the Creator Edit Kit + Edit Kit styles).** All 94 templates
render (`docs/TEMPLATE_CATALOG.md`), the pipeline (doctor → transcribe → faces → analyze → plan →
approve → render → verify → deliver) works end to end, and `refresh-templates` reports catalogue
changes without touching templates. Ubuntu 20.04 is the designed target but has only been tested on
Debian 13 — see `docs/KNOWN_ISSUES.md` before promising anything about it.

## Setup

```bash
bash .agents/skills/viral-video-editor/install.sh       # once: Python 3.11 (uv), static FFmpeg, OFL fonts, map + face data
bash .agents/skills/viral-video-editor/scripts/doctor   # exit 0 = ready, 3 = environment not ready
```

## The ten-step workflow

| Step | Command | Output |
|---|---|---|
| 1 Diagnose | `doctor`, `ffprobe` | environment + duration, resolution, fps, aspect, audio |
| 2 Transcribe | `scripts/transcribe --input in.mp4 --out output/<name>/` | `transcript.json` (word timings, confidence, language), `transcript.txt`, `uncertain-words.md` |
| 2b Faces (optional) | `scripts/faces --input in.mp4 --out output/<name>/faces.json` | face boxes over time → captions go under the chin, else above the head, else as low as the platform safe zone allows (experimental) |
| 3 Analyse | `scripts/analyze --transcript … --out output/<name>/` | `analysis.md`: pace, pauses, silences, repeated words, keywords, hook candidates |
| 4 Select style + templates | **style first**: `scripts/plan --action recommend --niche <niche>` lists the 11 Edit Kit styles, then the templates — **look at the pictures**: `templates/index.json` → open `templates/previews/<id>.jpg` (or `.gif`) of each candidate | the chosen style + template ids; show the user the stills of your picks (1–3 templates per video) |
| 5 Storyboard | `scripts/plan --action build --input in.mp4 --transcript … --selections selections.json --out output/<name>/edit-plan.json [--faces …] [--platform instagram\|tiktok\|shorts\|all]` | `edit-plan.json` + `edit-plan.md` (table: time, template, layout, content, why) |
| 6 **Approval** | show `edit-plan.md` and **stop** | the user's explicit approval (or changes) |
| 7 Preview | `scripts/render --plan … --output preview.mp4 --preview` | half-resolution preview (allowed before approval) |
| 8 Final render | `scripts/plan --action approve --plan …` then `scripts/render --plan … --output final.mp4` | refused with exit 4 until approved and unchanged; audio normalised to −14 LUFS / −1 dBTP |
| 9 Verify | automatic after a plan render, or `scripts/verify --input final.mp4` | codec, resolution, drift, loudness, black segments |
| 10 Deliver | `scripts/plan --action deliver --plan … --final final.mp4 --output output` | `output/<video-name>/` with `<name>.mp4`, `cover.jpg`, `edit-plan.json`, `suggestions.md` |

### Edit Kit styles — the PRIORITY path (choose this first)

The owner's **Edit Kit** (MIT, vendored at `third-party/edit-kit/`) is the skill's priority
resource: pick a STYLE before picking templates (`plan --action recommend` lists them). `plan
--action build` applies a style even when none is given (its own `talking-head` default). It
contributes the 11 style presets and three workflow pieces (`docs/EDIT_KIT.md`):

- `plan --action build --style gadzhi|vox|bold-impact|real-estate|construction|…` — the style
  sets palette, grade, zoom amount, cut-flash policy, SFX density and pacing on top of the kit
  treatment (styles whose rule is "smooth zooms, no flash cuts" drop the white flash);
- `scripts/theme --input <video> --style <id>` — colours and fonts designed from the footage;
  `plan --theme theme.json` applies them (the theme beats the preset palette; a brand still wins)
  (light, temperature, dominant hues, emptiest regions; the accent contrasts the frame);
- `plan --action build --brand <client>` — a client brand kit (`references/brand-template.json`
  in `$VVE_HOME/brands/<client>/brand.json`) overrides every preset colour: one video = one brand;
- the Edit Kit sound doctrine: each SFX cue peaks at −17 dBFS under the voice, generic cue names
  (`pop`, `whoosh`, `hit`, `shimmer`…) resolve to kit sounds (`vve/sound.py`).

New looks ported from its style presets: **kt-11 Backdrop Word** (giant word placed away from
the face), **tr-12 Before/After Wipe** (yellow handle + hazard stripes), **ed-09 Measurement
Lines** (dimension callouts in the mono face).

### The Creator Edit Kit (treatment inside the style)

The owner's Creator Edit Kit is vendored inside this skill at `kit/` and defines the **default
look** (`docs/CREATOR_KIT.md` has the full guide; `kit/README.md` maps every asset). Reach for it
before the MotionVid catalogue:

| Need | Kit default |
|---|---|
| Captions | **dc-12 Creator Kit Captions** — lowercase Inter Display Black, ONE italic Instrument Serif accent word (`*stars*` or auto-picked), per-character slide + fade + blur 0.3 em → sharp, gradient ink, soft black scrim. Latin script only — Hindi goes to dc-01. |
| Cut transitions | **tr-09 White Flash** / **tr-10 White Sheet Pass** / **tr-11 White Dip** — the kit's white overlay videos, screen-blended |
| Camera | **zoom punch** on the hook: smootherstep in 0.9 s → hold 1 s → ease out 2 s, 8 %, centred on the detected face (`vve/zoom.py`) |
| Colour | `grade: clean-natural` LUT on every scene (`film-500t` / `apple-log-rec709` for Apple Log footage) |
| Sound | kit music bed (`late-night-build` / `launch-day`) ducked under the voice + kit SFX cues (`vve/sound.py`) |

`scripts/plan --action build` applies all of this automatically (grade + face-centred zoom punch
on the first scene, a `flash-quick` white flash on every cut, the music bed and an opening whoosh)
— pass `--no-kit` to opt out, or override per scene in the selections (`grade`, `zoom`,
`transition`). The plan's markdown storyboard shows the kit treatment per scene. Kit fonts are
installed by `install.sh`; the kit's licences are in `docs/LICENSES.md`; `Get These Too.txt`
lists third-party songs that must never be added to this repository.

### The Alight Motion pack (long-form intros and AM subtitles)

The owner's AM preset XMLs live in `third-party/alight-motion-pack/`; their measured specs are in
`docs/research/amxml_measurements.json` (`scripts/amxml <file.xml>` re-extracts one). From them:
`li-01…li-06` (long-form 16:9 intros: cinematic bars, swing words, split entry, elastic spin, impact
shake, character rise) and `dc-11` with `style: pop | open | slide | zoom | popup | wave`
(word-timed AM subtitle looks). Fonts in the pack are not redistributed — OFL stand-ins are used.

Single template renders (for trying a template): `scripts/render --template <design.json>
--content <content.json> --input <video> --output <mp4> [--preview] [--aspect 9:16|16:9|1:1]
[--start S --end E]`. Example content: `templates/examples/<id>.content.json`.
`scripts/_vve proof --output /tmp/render/proof.mp4` is the five-second pipeline self-test.

### Picking a template by look

The library is visual: **always choose from the previews in this repository**, never from memory.
`templates/index.json` lists every template with `category`, `description`, `niches`, `aspects`,
`content_fields`, the MotionVid `reference` it was modelled on, and its own preview files. Open
`templates/previews/<id>.jpg` (a still of the finished state) or `templates/previews/<id>.gif`
(the animation) with your image viewer before you decide, and paste those stills into the
storyboard so the user sees what they will get. Match the user's words to a category first
("captions" → dynamic-captions, "like MrBeast/Hormozi" → dc-01/kt-01, "documentary" →
documentary-storytelling, "podcast clip" → podcast, "gaming" → gaming-esports), then pick the
specific look. Each preview was rendered with the example content in `templates/examples/`.

`selections.json` = `[{"template": "dc-01", "start": 0.5, "end": 5.5, "reason": "…", "content": {…optional…}}]`.
Caption templates get their words from the transcript automatically; text templates need `content`
written by you from the user's material.

## Hard rules

- **Never modify or overwrite the original video.** Read-only input; outputs go to `output/<video-name>/`.
- **No final render before storyboard approval.** Previews are fine; the plan renderer enforces exit 4.
- **No external AI APIs** (no OpenAI, Gemini, Claude, NVIDIA NIM, API keys). Understanding and
  content decisions are the agent's; rendering and transcription run locally.
- **No Remotion, no web app, no desktop app.** Never replace system Python, glibc or FFmpeg —
  everything lives under `~/.local/share/viral-video-editor`.
- **Never invent facts.** Captions come from the transcript; names, numbers and uncertain words
  (`uncertain-words.md`) are shown to the user, never rewritten automatically.
- **Template fidelity:** reproduce the reference's composition, typography, colours, animation
  order, timing and easing; adapt only the content (`references/template-fidelity.md`). Document
  differences; never claim an exact match without a frame-by-frame comparison.
- **Never ship MotionVid assets, paid templates, unlicensed fonts, music or logos.** Independent
  implementations; SIL OFL fonts; licences in `docs/LICENSES.md`. Respect robots.txt: only public
  catalogue pages and public previews are consulted; never bypass logins or paywalls.
- **Templates change only through the user-approved refresh process:** `scripts/refresh_templates`
  reports new/removed/renamed catalogue entries; a template is redesigned only when the user asks.
- **Honesty:** never fabricate results or trend claims ("trending" needs two independent sources
  dated within 30 days). Untested means untested.

## Template fidelity in one paragraph

Each template is a **design** file (`templates/<category>/NN-name.json`, validated against
`templates/schema.json`), a **content** file (words/numbers, validated against the design's
`content_schema`) and a **renderer** (`scripts/vve/renderers/*.py`). The design stores the ratios
measured from the public preview; renderers read them by name; text is fitted at render time so
nothing overflows. References are 16:9 and use unknown commercial fonts; our output adapts to 9:16
with a per-template portrait scale and OFL stand-in fonts (Anton, Inter, Poppins, Source Serif 4,
Courier Prime, VT323, Caveat, JetBrains Mono, Noto Sans Devanagari). Known differences per
template are in `docs/TEMPLATE_FIDELITY_REPORT.md`.

## Layout

```
install.sh · requirements.txt · config/settings.json · styles.json (the 11 Edit Kit styles) · SKILL.md · README.md · LICENSE (MIT, (c) 2026 PSNarayananmc)
scripts/  _vve · doctor · render · proof · transcribe · analyze · faces · theme · plan · verify · refresh_templates · amxml
          tests/run_all.sh (91-template matrix) · dev/ (design generators, smoke sheets)
scripts/vve/  env · easing · textlayout · graphics · shapes · sprites · asswriter · calib · templates · render · captions · amxml
              kit · zoom · sound · theme · styles (Creator Kit + Edit Kit) · transcribe · analyze · faces · audio · verify · plan · refresh · geo · doctor · cli
              renderers/ base · gfx · kt01 · ci02 · dc01 · dc12 (kit captions) · kt_group · dc_group · ci_group · tr_group (tr-01…tr-11)
                         st_group · gm_group · ed_group · pc_sm_group · mi_ex_group · li_group · amlook
templates/ schema.json · <13 categories>/ (94 designs) · examples/ (101 content files)
references/ template-format · template-fidelity · rendering-guide · edit-plan-schema · caption-styles · troubleshooting
kit/  the Creator Edit Kit (SFX, music, fonts, LUTs, white overlays, code) — vendored, drives the defaults
docs/ CREATOR_KIT.md (the kit guide) · EDIT_KIT.md (styles, theme, brands) · OTHER_REFERENCES.md (ghost-editor, easymotion, lottielab, uppbeat — studied, nothing copied)
templates/ index.json · previews/ (<id>.jpg + <id>.gif for all 94) — what the agent looks at when it picks
docs/ PLAN · RESEARCH · MOTIONVID_RESEARCH · TEMPLATE_MAP · SYSTEM_COMPATIBILITY · TEMPLATE_CATALOG ·
      TEMPLATE_FIDELITY_REPORT · TEST_RESULTS · LICENSES · KNOWN_ISSUES · PHASE2_READINESS
```

Companion skill: **motion-prompt-creator** writes MotionVid-style video briefs (prompt, scene
table, API-shaped request, edit-plan selections) from any request.

**Licence:** MIT, (c) 2026 PSNarayananmc — `LICENSE` in this folder and at the repository root;
third-party packs and their licences: `THIRD_PARTY.md` and `docs/LICENSES.md`.
**Systems:** Linux x86-64 supported (tested on Debian 13, Ubuntu 20.04+ baseline); macOS and
Windows are not automated — `install.sh` prints the manual steps; see
`docs/SYSTEM_COMPATIBILITY.md`.

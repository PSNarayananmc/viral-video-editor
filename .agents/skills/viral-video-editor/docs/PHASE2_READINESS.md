# Phase 2 readiness report (2026-12-29)

Short answer: **ready for prototype review.** The environment installs per-user, the pipeline
renders H.264/AAC with sound, three templates work end to end, and the frame comparisons against
their MotionVid references are documented. Phases 3–7 have **not** started — they wait for
explicit prototype approval.

## Phase 1 documents — inspection result

| Document the brief names | Actual file | State |
|---|---|---|
| PLAN / architecture | `docs/PLAN.md` | complete; Phase 2 status appended (§11) |
| MotionVid research | `docs/MOTIONVID_RESEARCH.md` | complete (325 catalogue entries, 196 previews inspected, 93 exact links) |
| Research / trends | `docs/RESEARCH.md` | complete; trend claims are labelled with sources and dates |
| 80-template map | `docs/TEMPLATE_MAP.md` | complete; IDs unchanged (kt-01 … ex-03) |
| SYSTEM_REPORT | `docs/SYSTEM_COMPATIBILITY.md` | complete — the file was named differently in Phase 1; content covers what the brief describes |
| Catalogue data | `docs/research/motionvid_catalog.json` | 325 entries (id, title, url, categories, preview and poster URLs) |

Approval verified: the implementation prompt ended with "…and approved", which is taken as the
Phase 1 approval and the instruction to begin Phase 2.

## Inconsistencies found and how they were resolved

1. **`SYSTEM_REPORT.md` vs `SYSTEM_COMPATIBILITY.md`** — kept the existing file, referenced
   under its real name everywhere (no duplicate).
2. **Phase 1 proposed Bebas Neue as the condensed display face; the references measured for
   kt-01 use a heavier condensed face** — bundled **Anton** instead (OFL) for display, Poppins
   for captions, Inter for UI text, Noto Sans Devanagari for Hindi. Source Serif 4 is deferred
   to the serif templates in Phase 3.
3. **PLAN said `SKILL.md` is written in Phase 5, but a skill folder without `SKILL.md` is not
   discoverable** — `SKILL.md` now exists with an honest status block (three templates, the
   rest pending) and will be extended in Phase 5.
4. **Phase 1 planned captions through the ASS layer with Pillow-measured geometry** — libass
   sizes fonts differently from Pillow; solved with a one-time measured calibration
   (`vve/calib.py`), documented in `references/rendering-guide.md`.
5. **Template IDs in `TEMPLATE_MAP.md` versus file names** — the design files are numbered per
   category (`01-word-impact.json` = `kt-01`, `02-chapter-card.json` = `ci-02`,
   `01-highlight-captions.json` = `dc-01`); the `id` field is the stable key the agent uses.

## Defaults adopted for the six Phase 1 decisions (no answer received → default kept)

| # | Decision | Default adopted |
|---|---|---|
| 1 | Prototype set | `kt-01`, `ci-02`, `dc-01` (built) |
| 2 | Bundled fonts | Inter 4.1 (4 static weights), Poppins (SemiBold/Bold/ExtraBold), Anton, Noto Sans Devanagari VF — all OFL |
| 3 | Gaming templates | kept as the eight independent HUD-style designs in `TEMPLATE_MAP.md` |
| 4 | Python version | 3.11 via uv, numpy ≤ 2.4.6 |
| 5 | FFmpeg on target | per-user static build in `$VVE_HOME/bin`; system 4.2.7 only as fallback with reduced transitions |
| 6 | Map data for `st-03` | Natural Earth (public domain) when Phase 3 reaches that template |

Any of these can be changed before Phase 3 without rework except #2 (fonts) — say so now if
you want a different display face.

## What Phase 2 delivered

- `install.sh` — per-user Python 3.11 venv, static FFmpeg n9.1 (libass, HarfBuzz, libx264),
  OFL fonts, fontconfig include; verified on the dev sandbox (Debian 13). **Ubuntu 20.04 not yet
  tested** — see `KNOWN_ISSUES.md`.
- `scripts/doctor` — passes with 0 failures, 0 warnings.
- `scripts/render` — preview and final renders, 9:16 / 16:9 / 1:1, clip selection, stats.
- `scripts/_vve proof` — five-second renderer proof (typography, moving graphics, a band-wipe
  transition at the cut, transparency over footage, audio).
- Three templates with design + content + renderer: `kt-01`, `ci-02`, `dc-01` (Devanagari included).
- `references/template-format.md`, `references/template-fidelity.md`, `references/rendering-guide.md`.
- `docs/TEMPLATE_FIDELITY_REPORT.md`, `docs/TEST_RESULTS.md`, `docs/LICENSES.md`, `docs/KNOWN_ISSUES.md`.

## Fidelity in one line each

- `kt-01` reproduces Kinetic Quote's sequence (dark paper, condensed uppercase, line-1 punch-in,
  line-2 drop with large grey ghost, shrink to rest, dark-red rule). Fonts are OFL stand-ins.
- `ci-02` reproduces Chapter Ribbon's composition (lavender graph card, soft rotating icon,
  blurred band stroke that settles into the labelled ribbon, typing title). The user's footage
  shows through faintly by design (`tint_alpha` 0.86; set 1.0 for a solid card).
- `dc-01` reproduces Word-by-Word Captions (chunked words, boxed yellow current word, green
  emphasis, white plain words) with measured box alignment in Latin and Devanagari.

No template is claimed to be an exact match; every known difference is listed in the report.

## Gate

**Stop here.** Phase 3 (the remaining 77 templates) begins only after your explicit prototype
approval. Please review `download/phase2/comparison_*.jpg` and the MP4s, then reply with
`approved` (or the changes you want first).

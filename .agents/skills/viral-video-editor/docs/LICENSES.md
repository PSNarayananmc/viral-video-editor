# Licences

**This repository's own code, template designs and documentation are MIT, (c) 2026
PSNarayananmc** — see `LICENSE` at the repository root and `LICENSE` in each skill folder
(`.agents/skills/viral-video-editor/`, `.agents/skills/motion-prompt-creator/`).

The skill ships only original code, original template designs and open-licensed fonts/data. It
contains **no** MotionVid assets, previews, fonts, music or logos.

## Bundled fonts (downloaded by `install.sh` into `$VVE_HOME/fonts`) — all SIL Open Font License 1.1

| Font | Files | Source |
|---|---|---|
| Anton | Anton-Regular.ttf | github.com/google/fonts (ofl/anton) |
| Poppins | SemiBold · Bold · ExtraBold | google/fonts (ofl/poppins) |
| Inter 4.1 | Regular · Medium · SemiBold · Bold | github.com/rsms/inter release 4.1 (`extras/ttf`) |
| Noto Sans Devanagari (variable) | NotoSansDevanagari-VF.ttf | google/fonts (ofl/notosansdevanagari) |
| Source Serif 4 (variable, roman + italic) | SourceSerif4-VF.ttf · SourceSerif4-Italic-VF.ttf | google/fonts (ofl/sourceserif4) |
| Courier Prime | Regular · Bold | google/fonts (ofl/courierprime) |
| VT323 | VT323-Regular.ttf | google/fonts (ofl/vt323) |
| Caveat (variable) | Caveat-VF.ttf | google/fonts (ofl/caveat) |
| JetBrains Mono (variable) | JetBrainsMono-VF.ttf | google/fonts (ofl/jetbrainsmono) |
| Inter Display | Black · ExtraBold · Bold · Medium | **Creator Edit Kit** (bundled in the skill at `fonts/`, SIL OFL 1.1 — `InterDisplay-OFL.txt`) |
| Instrument Serif | Italic | **Creator Edit Kit** (bundled in the skill at `fonts/`, SIL OFL 1.1 — `InstrumentSerif-OFL.txt`) |

OFL permits bundling and redistribution with software; fonts are not sold on their own and the
reserved font names are not reused for modified versions. Licence texts: the `OFL.txt` in each
family's upstream directory.

## Data downloaded by `install.sh`

| Data | Licence | Source |
|---|---|---|
| Natural Earth 1:110m admin-0 countries (GeoJSON) | Public domain | github.com/nvkelso/natural-earth-vector |
| YuNet face detector ONNX (2023mar) | Apache-2.0 (OpenCV Zoo) | github.com/opencv/opencv_zoo |

## Software installed per user

| Component | Licence |
|---|---|
| FFmpeg static build (BtbN, n9.1 gpl) | GPL-3.0-or-later build configuration (FFmpeg LGPL-2.1+ with GPL components: libx264 GPL-2.0-or-later); libass ISC; HarfBuzz MIT-style; FreeType FreeType License; FriBidi LGPL-2.1+ |
| Python 3.11 | PSF-2.0 |
| uv | MIT OR Apache-2.0 |
| Pillow | HPND (Pillow Software License) |
| numpy | BSD-3-Clause |
| jsonschema | MIT |
| opencv-python-headless | Apache-2.0 |
| faster-whisper | MIT |
| ctranslate2 | MIT |
| av (PyAV) | BSD-3-Clause |
| Whisper models (downloaded on first use from Systran/faster-whisper-*) | MIT |

## Reference material (not redistributed)

MotionVid (motionvid.ai) public template pages and public preview videos were studied as design
references. Every template is an independent implementation written from measurements; no preview
video, poster, font, music or logo from MotionVid is included. Comparison sheets produced during
evaluation are for the user's review only. The `motion-prompt-creator` companion skill quotes four
example prompts published on the public MotionVid pages for instruction and mirrors the field names
of its public API documentation; it claims no affiliation.

- `third-party/alight-motion-pack/` — twelve Alight Motion XML exports provided by the repository
  owner (not an open-source licence). Design reference only; never executed. The fonts referenced
  inside them are **not** redistributed; the templates use the OFL stand-ins listed above.

## The Creator Edit Kit (bundled at `kit/`, owner-provided)

| Asset | Licence |
|---|---|
| Original Synth SFX (63 WAVs), Music (2 tracks), LUTs (3 .cube), white-overlay transitions (8 MP4s), code in `06 Code` | the kit's readme: original, free to use in your videos; **do not resell the kit** |
| UI SFX (936 sounds, 12 styles) | CC0 (`kit/01 SFX/UI SFX (CC0)/LICENSE (CC0).txt`) |
| Inter Display + Instrument Serif | SIL Open Font License 1.1 (files in `kit/03 Fonts & Captions/Fonts/`) |

`Get These Too.txt` lists third-party songs/packs that are **not** part of the kit and must never
be added to this repository or to renders.

## The Edit Kit (vendored at `third-party/edit-kit/` in the repository, not inside the skill)

Core (`edit`, `director`, `reels`, `youtube`, `saas`, `fx`, `theme`, `sound`, `qa`,
installers, self-test, theme/scripts/analyze.py) — MIT (`LICENSE`, notice kept in that folder). The extra
skills keep their original licences (`licenses/` folder: HyperFrames Apache-2.0, ReelMimic MIT,
webgl-animation-skills MIT, claude-code-video-toolkit MIT, frontend-design Apache-2.0,
painted-animation MIT, video-shotcraft Apache-2.0, vox-director MIT). Adapted code in this
skill: `vve/theme.py` (from the MIT `theme/scripts/analyze.py`). Nothing from the pack executes.

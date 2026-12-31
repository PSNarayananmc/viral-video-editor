# Third-party skill packs

Copied verbatim from the owner's shared folder unless noted otherwise. Each folder keeps its own
licence and notice files; the summaries below are for orientation only — the LICENSE inside each
folder is authoritative.

## The Creator Edit Kit (owner-provided, 2026-12-31) — vendored inside the skill

`.agents/skills/viral-video-editor/kit/` (106 MB): 63 original synth SFX, 936 CC0 UI sounds, two
original music tracks, Inter Display + Instrument Serif fonts (SIL OFL), three LUTs, eight
white-overlay transition videos, and the Node/FFmpeg code that generated them. The kit's readme:
everything except the fonts and UI SFX is original and free to use in videos; **do not resell the
kit**. UI SFX are CC0 (`kit/01 SFX/UI SFX (CC0)/LICENSE (CC0).txt`); fonts are SIL OFL (licence
files in `kit/03 Fonts & Captions/Fonts/`). `kit/Get These Too.txt` lists third-party songs/packs
that are **not** part of the kit and must never be added to this repository. The kit drives the
skill's defaults — see `.agents/skills/viral-video-editor/docs/CREATOR_KIT.md`.

## The minecraft skill (owner-provided, 2026-12-31) — installed as `.agents/skills/minecraft/`

The owner's 3D Minecraft viral Shorts production spec (`/minecraft`): voxel-grid geometry rules,
golden-hour UnrealBloomPass lighting, flying-camera grammar, 60 fps RMS lip-sync and the
4K 60 fps vertical export pipeline. It ships with the owner's reference render scripts
(`refs/` — Playwright headless-Chromium frame capture piped to FFmpeg; they keep their original
Windows paths and are reference recipes, not a turnkey installer) and the companion tutorial +
act script (`references/minecraft-3d-tutorial-act-script.pdf`). The spec was distilled from public
tutorial videos; their transcripts are kept in `refs/yt_research/` with uploader metadata trimmed.
MIT — see `.agents/skills/minecraft/LICENSE`.

## The Edit Kit (MIT; Drive, 2026-12-31)

`third-party/edit-kit/` (124 MB, 2 205 files): a Claude-Code skills collection built on
HyperFrames — 41 skills (`edit`, `director`, `reels`, `youtube`, `saas`, `fx`, `theme`, `sound`,
`qa`, plus extra skills by other authors under their original licences, kept in `licenses/`),
the 11 editing-style presets, the footage theme designer, client brand kits and the
installers/self-test. The core is MIT; the extra skills are open-source work by their authors
(HyperFrames, ReelMimic, webgl-animation-skills, claude-code-video-toolkit, …) under
Apache-2.0/MIT — each licence file is kept inside `third-party/edit-kit/licenses/`. Vendored as reference — nothing from it executes in this repository. The
viral-video-editor skill ports from it: the 11 style presets (`config/styles.json`), the theme
designer (`vve/theme.py`, adapted from its MIT `analyze.py`), brand kits, the sound doctrine and
three looks (kt-11, tr-12, ed-09) — see
`.agents/skills/viral-video-editor/docs/EDIT_KIT.md`.

## Owner's shared folder (2026-12-30)

| Folder | What it is | Licence |
|---|---|---|
| `third-party/hyperframes-main/` | HyperFrames — agent-native framework that renders HTML + CSS + GSAP motion graphics to MP4 via headless Chrome + FFmpeg; includes ~1,100 example HTML compositions | Apache-2.0 |
| `third-party/cinematic-skills-main/` | Cinematic video skills (README, skills/, assets/) | MIT |
| `third-party/claude-video-main/` | Claude video skills (frames.py, watch.py, …) | MIT |
| `third-party/rea-video-main/` | REA video reverse-engineering skills (python package `rea_video`, eval, docs) | Apache-2.0 |
| `third-party/threejs-skills-main/` | Three.js skills (markdown only) | MIT |
| `third-party/skills-main/` | the upstream `skills` repository (19 skills, each with its own LICENSE.txt; see THIRD_PARTY_NOTICES.md inside) | per-skill |

None of these were executed or modified. `hyperframes-main` is large (~320 MB unpacked, ~13.9k
files); clone with `--depth 1` if you only need the skills in `.agents/skills/`.

## Studied but not vendored

| Source | What it is | Licence | How it is used |
|---|---|---|---|
| ghost-editor (open-source skill, MIT) | Cuts talking-head reels in 21 styles (HyperFrames compositions) | MIT (`LICENSE`); the repository also carries a `.public-edition` marker, so the code is **not** redistributed here | Caption grouping rules, one-keyword-per-group scoring, four caption looks (`karaoke`, `highlighter`, `neo-minimal`, `line-focus`) and the face-aware caption placement rule were re-implemented in Python/ASS in `.agents/skills/viral-video-editor/scripts/vve/captions.py`, `faces.py` and `renderers/dc01_highlight_captions.py` — see `.agents/skills/viral-video-editor/docs/OTHER_REFERENCES.md` |
| easymotion.io · lottielab.com/templates · uppbeat.io/motion-graphics | Public motion-template catalogues | Their own terms (free for personal use / subscription; Lottie files and brand animations under their terms) | Design vocabulary only; nothing downloaded or copied |
| motionvid.ai/templates | The catalogue these 80 templates are modelled on | MotionVid's terms | Public preview pages were measured for geometry and colour; **no MotionVid asset, frame or file is in this repository** |

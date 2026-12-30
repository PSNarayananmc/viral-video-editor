# Third-party skill packs

Copied verbatim from the owner's shared folder on 2026-12-30. Each folder keeps its own licence
and notice files; the summaries below are for orientation only — the LICENSE inside each folder
is authoritative.

| Folder | What it is | Licence |
|---|---|---|
| `third-party/hyperframes-main/` | HyperFrames (HeyGen) — agent-native framework that renders HTML + CSS + GSAP motion graphics to MP4 via headless Chrome + FFmpeg; includes ~1,100 example HTML compositions | Apache-2.0 |
| `third-party/cinematic-skills-main/` | Cinematic video skills (README, skills/, assets/) | MIT |
| `third-party/claude-video-main/` | Claude video skills (frames.py, watch.py, …) | MIT |
| `third-party/rea-video-main/` | REA video reverse-engineering skills (python package `rea_video`, eval, docs) | Apache-2.0 |
| `third-party/threejs-skills-main/` | Three.js skills (markdown only) | MIT |
| `third-party/skills-main/` | Anthropic's `skills` repository (19 skills, each with its own LICENSE.txt; see THIRD_PARTY_NOTICES.md inside) | per-skill |

None of these were executed or modified. `hyperframes-main` is large (~320 MB unpacked, ~13.9k
files); clone with `--depth 1` if you only need the skills in `.agents/skills/`.

## Studied but not vendored

| Source | What it is | Licence | How it is used |
|---|---|---|---|
| [kurbaitaev/ghost-editor](https://github.com/kurbaitaev/ghost-editor) | Open-source Claude skill that cuts talking-head reels in 21 styles (HyperFrames compositions) | MIT (`LICENSE`); the repository also carries a `.public-edition` marker, so the code is **not** redistributed here | Caption grouping rules, one-keyword-per-group scoring, four caption looks (`karaoke`, `highlighter`, `neo-minimal`, `line-focus`) and the face-aware caption placement rule were re-implemented in Python/ASS in `.agents/skills/viral-video-editor/scripts/vve/captions.py`, `faces.py` and `renderers/dc01_highlight_captions.py` — see `.agents/skills/viral-video-editor/docs/OTHER_REFERENCES.md` |
| easymotion.io · lottielab.com/templates · uppbeat.io/motion-graphics | Public motion-template catalogues | Their own terms (free for personal use / subscription; Lottie files and brand animations under their terms) | Design vocabulary only; nothing downloaded or copied |
| motionvid.ai/templates | The catalogue these 80 templates are modelled on | MotionVid's terms | Public preview pages were measured for geometry and colour; **no MotionVid asset, frame or file is in this repository** |

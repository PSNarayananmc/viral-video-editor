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

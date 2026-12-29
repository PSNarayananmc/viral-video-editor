# Viral Video Editor — Antigravity skills

![Viral Video Editor — 80 motion-graphics templates](assets/hero.png)

Two agent skills that turn an uploaded video into a viral-ready short, modelled on the public
MotionVid template catalogue, with fully local rendering (Python 3.11 via uv, static FFmpeg with
libass, Pillow, faster-whisper, OpenCV). No web app, no external AI APIs, no system-package changes.

## Skills

| Skill | Path | What it does |
|---|---|---|
| **viral-video-editor** | [`.agents/skills/viral-video-editor/`](.agents/skills/viral-video-editor/SKILL.md) | 80 motion-graphics templates (kinetic typography, word-timed captions in English/Hindi/Hinglish, cinematic cards, transitions, documentary lists, gaming HUD, podcast, educational, social, charts, minimal, experimental) + the editing pipeline: transcribe → analyse → storyboard → **user approval** → render → verify → deliver |
| **motion-prompt-creator** | [`.agents/skills/motion-prompt-creator/`](.agents/skills/motion-prompt-creator/SKILL.md) | writes a MotionVid-style video brief (designer-style prompt, scene table, API-shaped request, edit-plan selections) from any request |

## Demos

| Word impact (kt-01) | Chapter card (ci-02) | Pipeline proof (captions + transition) |
|---|---|---|
| ![](assets/demo-word-impact.gif) | ![](assets/demo-chapter-card.gif) | ![](assets/demo-pipeline-proof.gif) |

## Quick start

```bash
bash .agents/skills/viral-video-editor/install.sh        # per-user install into ~/.local/share/viral-video-editor
bash .agents/skills/viral-video-editor/scripts/doctor    # exit 0 = ready
bash .agents/skills/viral-video-editor/scripts/transcribe --input video.mp4 --out output/name/
bash .agents/skills/viral-video-editor/scripts/plan --action recommend --niche gaming
```

Then follow the ten-step workflow in
[`.agents/skills/viral-video-editor/SKILL.md`](.agents/skills/viral-video-editor/SKILL.md).
Exit codes: `0` ok · `1` runtime failure · `2` invalid arguments · `3` environment not ready ·
`4` plan not approved.


## Gallery

Every image below is a render from this skill (9:16 previews over a test clip).

![All 80 templates](assets/gallery-all.jpg)

<details>
<summary>Kinetic typography (10)</summary>

![Kinetic typography (10)](assets/gallery-kinetic-typography.jpg)

</details>

<details>
<summary>Dynamic captions (10)</summary>

![Dynamic captions (10)](assets/gallery-dynamic-captions.jpg)

</details>

<details>
<summary>Cinematic (8)</summary>

![Cinematic (8)](assets/gallery-cinematic.jpg)

</details>

<details>
<summary>Transitions (8)</summary>

![Transitions (8)](assets/gallery-transitions.jpg)

</details>

<details>
<summary>Documentary storytelling (8)</summary>

![Documentary storytelling (8)](assets/gallery-documentary-storytelling.jpg)

</details>

<details>
<summary>Gaming & esports (8)</summary>

![Gaming & esports (8)](assets/gallery-gaming-esports.jpg)

</details>

<details>
<summary>Podcast (6)</summary>

![Podcast (6)](assets/gallery-podcast.jpg)

</details>

<details>
<summary>Educational (6)</summary>

![Educational (6)](assets/gallery-educational.jpg)

</details>

<details>
<summary>Social media (6)</summary>

![Social media (6)](assets/gallery-social-media.jpg)

</details>

<details>
<summary>Infographics (4)</summary>

![Infographics (4)](assets/gallery-infographics.jpg)

</details>

<details>
<summary>Minimalist (3)</summary>

![Minimalist (3)](assets/gallery-minimalist.jpg)

</details>

<details>
<summary>Experimental (3)</summary>

![Experimental (3)](assets/gallery-experimental.jpg)

</details>

## Documentation

[Template catalogue (80)](.agents/skills/viral-video-editor/docs/TEMPLATE_CATALOG.md) ·
[Template fidelity report](.agents/skills/viral-video-editor/docs/TEMPLATE_FIDELITY_REPORT.md) ·
[Test results](.agents/skills/viral-video-editor/docs/TEST_RESULTS.md) ·
[Known issues](.agents/skills/viral-video-editor/docs/KNOWN_ISSUES.md) ·
[Licences](.agents/skills/viral-video-editor/docs/LICENSES.md) ·
[Research](.agents/skills/viral-video-editor/docs/MOTIONVID_RESEARCH.md)

Templates are independent implementations measured from public MotionVid previews; no MotionVid
assets, fonts, music or logos are included. Fonts are SIL OFL; map data Natural Earth (public
domain); face model YuNet (Apache-2.0). Ubuntu 20.04 is the designed target; tests so far ran on
Debian 13 — see the known issues before relying on it.

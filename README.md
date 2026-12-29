# Viral Video Editor — Antigravity skills

Two agent skills that turn an uploaded video into a viral-ready short, modelled on the public
MotionVid template catalogue, with fully local rendering (Python 3.11 via uv, static FFmpeg with
libass, Pillow, faster-whisper, OpenCV). No web app, no external AI APIs, no system-package changes.

## Skills

| Skill | Path | What it does |
|---|---|---|
| **viral-video-editor** | [`.agents/skills/viral-video-editor/`](.agents/skills/viral-video-editor/SKILL.md) | 80 motion-graphics templates (kinetic typography, word-timed captions in English/Hindi/Hinglish, cinematic cards, transitions, documentary lists, gaming HUD, podcast, educational, social, charts, minimal, experimental) + the editing pipeline: transcribe → analyse → storyboard → **user approval** → render → verify → deliver |
| **motion-prompt-creator** | [`.agents/skills/motion-prompt-creator/`](.agents/skills/motion-prompt-creator/SKILL.md) | writes a MotionVid-style video brief (designer-style prompt, scene table, API-shaped request, edit-plan selections) from any request |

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

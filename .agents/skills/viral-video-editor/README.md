# Viral Video Editor — Antigravity skill

Turns an uploaded video into a viral-ready short with 94 motion-graphics templates, using only
local tooling (Python 3.11 via uv, static FFmpeg with libass, Pillow, faster-whisper, OpenCV) —
80 modelled on the public MotionVid catalogue, six long-form intro templates and six AM subtitle
styles rebuilt from the owner's Alight Motion preset pack, and the owner's **Creator Edit Kit as
the default look**: kit captions (dc-12), white-flash/sheet cut transitions, face-centred zoom
punch, LUT grade, kit SFX + music — plus the owner's Edit Kit as 11 style presets (Gadzhi, Vox,
Bold Impact, Real Estate, Construction, …) with a footage-based theme designer and client brand
kits. No web app, no external AI APIs, no changes to system packages.

```
bash install.sh                         # per-user install into ~/.local/share/viral-video-editor
bash scripts/doctor                     # environment check (exit 0 ok · 3 not ready)
bash scripts/transcribe --input video.mp4 --out output/name/   # word-timed transcript (EN · HI · Hinglish)
bash scripts/plan --action recommend --niche gaming                   # template candidates with reference links
bash scripts/plan --action build … --selections selections.json --out output/name/edit-plan.json
# → show edit-plan.md to the user, wait for approval
bash scripts/plan --action approve --plan output/name/edit-plan.json
bash scripts/render --plan output/name/edit-plan.json --output output/name/final.mp4
bash scripts/plan --action deliver --plan output/name/edit-plan.json --final output/name/final.mp4 --output output
```

Exit codes: `0` ok · `1` runtime failure · `2` invalid arguments/template · `3` environment not ready ·
`4` plan not approved. `--help` works on every script.

**Systems:** Linux x86-64 supported and automated by `install.sh` (tested on Debian 13,
Ubuntu 20.04+ baseline, CPU only); macOS and Windows are not automated — `install.sh` prints
the manual steps (`docs/SYSTEM_COMPATIBILITY.md`).
**Licence:** MIT, (c) 2026 PSNarayananmc (`LICENSE`); third-party packs and fonts keep their
own licences (`docs/LICENSES.md`).

Pick a template by looking: `templates/index.json` lists all 91 with their own preview still and
GIF in `templates/previews/<id>.jpg|gif` (never from memory). Use the Creator Edit Kit first
(`docs/CREATOR_KIT.md`): dc-12 kit captions are the default, plans get the kit grade, zoom punch,
white-flash cuts and music automatically. dc-01 captions have five looks
(`caption_style`: box · karaoke · highlighter · neo-minimal · line-focus, see `references/caption-styles.md`).

Docs: `SKILL.md` (workflow and rules) · `docs/CREATOR_KIT.md` (the Creator Edit Kit — used first) · `docs/EDIT_KIT.md` (11 styles, theme, brands) · `docs/TEMPLATE_CATALOG.md` (all 94 templates with reference
links), `docs/OTHER_REFERENCES.md` (the AM pack, ghost-editor and other catalogues studied) · `docs/TEMPLATE_FIDELITY_REPORT.md` · `docs/TEST_RESULTS.md` · `docs/KNOWN_ISSUES.md` ·
`docs/LICENSES.md`. Companion skill: `motion-prompt-creator` (MotionVid-style video briefs).

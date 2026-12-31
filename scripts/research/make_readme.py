"""Generate the repository README from templates/index.json (thumbnails = our own stills).
Usage: make_readme.py <repo-dir>"""
import json, sys
from pathlib import Path
REPO = Path(sys.argv[1]); SK = Path(__file__).resolve().parents[2] / ".agents/skills/viral-video-editor"
idx = json.load(open(SK / "templates/index.json"))
CATS = [("kinetic-typography", "Kinetic typography", "Big words that move: impacts, marquees, magnifiers, split-flap boards"),
        ("dynamic-captions", "Dynamic captions", "Word-timed captions: the Creator Kit look (dc-12, the default), boxes, typed highlights, pops, marker lists, AM subtitle styles, bilingual lines"),
        ("cinematic", "Cinematic", "Chapter cards, lower thirds, documentary quotes, headlines, day counters"),
        ("transitions", "Transitions", "Kit white flashes, sheets and dips (the plan default on cuts), plus wipes, tears, flaps, glitch cuts, zooms, whip pans, light streaks"),
        ("documentary-storytelling", "Documentary & storytelling", "Chapter lists, gauges, map spotlights, timelines, clippings, contrast arrows"),
        ("gaming-esports", "Gaming & esports", "Kill feeds, scoreboards, stat pops, timers, pixel scores, versus cards"),
        ("podcast", "Podcast", "Speaker titles, follow pills, audiograms, quote cards, progress bars"),
        ("educational", "Educational", "Numbered steps, definition cards, checklists, versus lists, sticky notes, top lists"),
        ("social-media", "Social media", "Hook titles, subscribe CTAs, comment replies, polls, milestones, panel reveals"),
        ("infographics", "Infographics", "Count-ups, bar / ring / line charts"),
        ("minimalist", "Minimalist", "Centred type, line lower thirds, paper quotes"),
        ("experimental", "Experimental", "Neon signs, blob titles, text cylinders"),
        ("long-form-intros", "Long-form intros", "16:9 channel intros rebuilt from the owner's Alight Motion preset pack: cinematic bars, swinging words, split entry, elastic spin, impact shake and character rise; dc-11 adds the pack's AM subtitle styles")]
DEMO_SECTION = """## DEMO VIDEO

https://github.com/user-attachments/assets/ad5498a7-d8a7-451a-aec0-ad2bd7b4de43

*THE VIDEO CLIPS WERE CUT BY ME NOT THE AGENT*


https://github.com/user-attachments/assets/f13ff207-74cb-41b9-91e3-c4e53a0918d1

#here i have only gave it the voice over

"""
# the owner's demo-video section is theirs: carry any existing "## DEMO VIDEO" block from the
# repo README across regenerations, and keep ours if there is none yet
USER_DEMO_LINKS = ""
_prev = Path(REPO) / "README.md"
if _prev.is_file():
    import re as _re
    _src = open(_prev, encoding="utf-8").read()
    _m = _re.search(r"(## DEMO VIDEO.*?)(?=\n## )", _src, _re.S)
    if _m:
        DEMO_SECTION = _m.group(1).rstrip() + "\n\n"
    _d = _re.search(r"## Demos\n\n((?:https://\S+\n\n?)+)", _src)  # links the owner added under Demos
    if _d:
        USER_DEMO_LINKS = _d.group(1) + ("\n" if not _d.group(1).endswith("\n\n") else "")
by = {}
for t in idx:
    by.setdefault(t["category"], []).append(t)
demos = [("demo-kit-captions", "dc-12 Creator Kit captions (the default)"), ("demo-white-flash", "tr-09 White flash on a cut"), ("demo-word-impact", "kt-01 Word impact"), ("demo-captions", "dc-01 Highlight captions"), ("demo-chapter-card", "ci-02 Chapter card"), ("demo-flight-card", "gm-02 Flight card"), ("demo-map", "st-03 Map spotlight")]
out = []
out.append('''<h1 align="center">Viral Video Editor</h1>
<p align="center"><b>94 motion-graphics templates — 80 modelled on the public MotionVid catalogue, 7 from the owner's Alight Motion preset pack, 4 from the Creator Edit Kit, 3 from the owner's Edit Kit styles — that an agent applies to your video. Fully local.</b></p>

![Viral Video Editor — 94 motion-graphics templates](assets/hero.png)

Two agent skills. **viral-video-editor** edits an uploaded video into a viral-ready short:
transcribe → analyse → storyboard → **your approval** → render → verify → deliver.
**motion-prompt-creator** writes a MotionVid-style video brief from any idea.
Everything runs on your machine (Python 3.11, static FFmpeg + libass, Pillow, faster-whisper, OpenCV):
no web app, no external AI APIs, no system packages replaced, the original video is never touched.

<p align="center"><sub>Antigravity · Claude Code · Codex — skills live in <code>.agents/skills/</code></sub></p>

''' + DEMO_SECTION + '''## How it works

![Pipeline: transcribe, analyse, faces, pick templates, storyboard, approve, render, verify, deliver](assets/pipeline.svg)

| Step | What happens | Who |
|---|---|---|
| 1 Transcribe | faster-whisper word timestamps (English, Hindi, Hinglish) | local |
| 2 Analyse & faces | pace, pauses, keywords, hooks; face boxes and platform safe zones | local |
| 3 Pick templates | the agent **looks at the preview stills and GIFs** in `templates/previews/` and chooses 1–3 per video | agent |
| 4 Storyboard | `edit-plan.json` + a markdown table the user can read | agent |
| 5 **Approval** | nothing is rendered in final quality until the user says yes (hash-sealed plan, exit 4 otherwise) | **user** |
| 6 Render | ASS/libass captions, Pillow graphics, FFmpeg filters; audio normalised to −14 LUFS | local |
| 7 Verify & deliver | codec, resolution, drift, loudness, black segments → `output/<video>/` with cover, SRT and plan | local |

## Demos

''' + USER_DEMO_LINKS + '''Every frame below is rendered by this skill from its example content over a test clip.''')
out.append("")
out.append("| " + " | ".join(n for _, n in demos) + " |")
out.append("|" + "---|" * len(demos))
out.append("| " + " | ".join(f'<img src="assets/{g}.gif" width="220" alt="{n}">' for g, n in demos) + " |")
out.append('''
More: [kinetic marquee](.agents/skills/viral-video-editor/templates/previews/kt-03.gif) ·
[magnifier](.agents/skills/viral-video-editor/templates/previews/kt-05.gif) ·
[boxed keywords](.agents/skills/viral-video-editor/templates/previews/dc-02.gif) ·
[newspaper clipping](.agents/skills/viral-video-editor/templates/previews/st-07.gif) ·
[stat card](.agents/skills/viral-video-editor/templates/previews/in-01.gif) ·
[neon sign](.agents/skills/viral-video-editor/templates/previews/ex-01.gif) — every template has a
`.jpg` still and a `.gif` in [`templates/previews/`](.agents/skills/viral-video-editor/templates/previews/),
listed in [`templates/index.json`](.agents/skills/viral-video-editor/templates/index.json).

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

## Skills

| Skill | Path | What it does |
|---|---|---|
| **viral-video-editor** | [`.agents/skills/viral-video-editor/`](.agents/skills/viral-video-editor/SKILL.md) | the 94-template library + the editing pipeline |
| **motion-prompt-creator** | [`.agents/skills/motion-prompt-creator/`](.agents/skills/motion-prompt-creator/SKILL.md) | a designer-style video brief (scene table, narration, on-screen text, API-shaped request, edit-plan selections) from any request |

## The template library

![All 94 templates](assets/gallery-all.jpg)

Click a thumbnail to see the animation. Each preview was rendered with the example content in
`templates/examples/<id>.content.json`.
''')
for key, title, blurb in CATS:
    rows = by.get(key, [])
    if not rows:
        continue
    out.append(f'\n### {title} ({len(rows)})\n\n{blurb}. [Category sheet](assets/gallery-{key}.jpg)\n')
    out.append('<table><tr>')
    for i, t in enumerate(rows):
        if i and i % 4 == 0:
            out.append('</tr><tr>')
        ref = t["reference"].get("titles") or []
        out.append(f'<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/{t["gif"]}"><img src=".agents/skills/viral-video-editor/{t["still"]}" alt="{t["id"]} {t["name"]}" width="180"></a><br/><sub><b>{t["id"]}</b> {t["name"]}<br/>modelled on: {", ".join(ref) if ref else "independent design"}</sub></td>')
    out.append('</tr></table>\n')
out.append('''
### Edit Kit styles

The owner's Edit Kit (MIT) adds 11 named style presets — Gadzhi, Vox, Bold Impact, Real Estate,
Construction, Podcast, Finance, SaaS, Ali Abdaal Clean, Creator Explainer, Motion Graphics —
applied with `plan --style <id>`: palette, grade, zoom and cut policy per style, plus a
footage-based theme designer (`scripts/theme`) and client brand kits (`plan --brand`).
Details: [`docs/EDIT_KIT.md`](.agents/skills/viral-video-editor/docs/EDIT_KIT.md).

### The Creator Edit Kit — used first

The owner's Creator Edit Kit is vendored inside the skill and drives the defaults:
**dc-12** kit captions (lowercase Inter Display Black, one italic serif accent word, per-character
slide + fade + blur), **tr-09…tr-11** white-flash/sheet/dip cut transitions, a face-centred
**zoom punch** on the hook, the **Clean Natural** LUT grade on every scene, and kit **music +
SFX** mixed under the voice. `plan --action build` applies all of it; `--no-kit` opts out.
Details: [`docs/CREATOR_KIT.md`](.agents/skills/viral-video-editor/docs/CREATOR_KIT.md).

### Caption looks (dc-01)

`dc-01` and `dc-11` take a look: dc-01 takes a `caption_style`: `box` (MotionVid word-by-word highlight, default) · `karaoke`
(colour fill sweeps each word as it is spoken) · `highlighter` (marker swipe behind the keyword) ·
`neo-minimal` (small letter-spaced lowercase with a hairline underline) · `line-focus` (lyrics roll).
Caption groups are sentence/clause/pause aware and never leave a short word alone; with face data
they sit under the chin, else above the head, else as low as the platform safe zone allows
(`--platform instagram|tiktok|shorts|all`). Details:
[`references/caption-styles.md`](.agents/skills/viral-video-editor/references/caption-styles.md).

## Systems

| System | Status |
|---|---|
| **Linux x86-64** | **Supported and automated** — `install.sh` installs per-user Python 3.11 (uv), a per-user static FFmpeg (libass included) and the fonts; nothing touches system packages. Tested on Debian 13; Ubuntu 20.04+ is the designed baseline. CPU only. |
| **macOS** | Not automated, untested — `install.sh` prints the manual steps (brew FFmpeg + Python 3.11); point `VVE_FFMPEG`/`VVE_FFPROBE` at your binaries. |
| **Windows** | Not automated, untested — use WSL2 with Ubuntu 20.04+, or follow the manual steps (`winget install ffmpeg`, Python 3.11). |

Details: [`docs/SYSTEM_COMPATIBILITY.md`](.agents/skills/viral-video-editor/docs/SYSTEM_COMPATIBILITY.md).

## Licence

MIT, (c) 2026 PSNarayananmc — [`LICENSE`](LICENSE) (also in each skill folder). The vendored
third-party packs keep their own licences (`THIRD_PARTY.md`); fonts are SIL OFL; UI SFX CC0;
the Creator Edit Kit inside the skill is the owner's and may not be resold.

## Documentation

[Template catalogue (94)](.agents/skills/viral-video-editor/docs/TEMPLATE_CATALOG.md) ·
[Template fidelity report](.agents/skills/viral-video-editor/docs/TEMPLATE_FIDELITY_REPORT.md) ·
[Caption styles](.agents/skills/viral-video-editor/references/caption-styles.md) ·
[Template format](.agents/skills/viral-video-editor/references/template-format.md) ·
[Edit-plan schema](.agents/skills/viral-video-editor/references/edit-plan-schema.md) ·
[Troubleshooting](.agents/skills/viral-video-editor/references/troubleshooting.md) ·
[Test results](.agents/skills/viral-video-editor/docs/TEST_RESULTS.md) ·
[Known issues](.agents/skills/viral-video-editor/docs/KNOWN_ISSUES.md) ·
[Licences](.agents/skills/viral-video-editor/docs/LICENSES.md) ·
[Other references studied](.agents/skills/viral-video-editor/docs/OTHER_REFERENCES.md) ·
[Third-party packs](THIRD_PARTY.md)

## Honest notes

- Templates are **independent implementations** measured from public MotionVid preview pages
  (geometry, colour, timing); no MotionVid asset, frame, font or file is in this repository.
  Fonts are SIL OFL; map data Natural Earth (public domain); face model YuNet (Apache-2.0).
- Caption grouping rules, four caption looks and the face-aware placement rule were re-implemented
  from ideas in the open-source ghost-editor skill (MIT) — see
  [`docs/OTHER_REFERENCES.md`](.agents/skills/viral-video-editor/docs/OTHER_REFERENCES.md).
- Ubuntu 20.04 is the designed target; tests so far ran on Debian 13 in a sandbox without a
  downloadable whisper model — see the known issues before relying on it.
''')
(REPO / "README.md").write_text("\n".join(out))
print("README", len("\n".join(out)) // 1000, "kB")

<h1 align="center">Viral Video Editor</h1>
<p align="center"><b>94 motion-graphics templates — 80 modelled on the public MotionVid catalogue, 7 from the owner's Alight Motion preset pack, 4 from the Creator Edit Kit, 3 from the owner's Edit Kit styles — that an agent applies to your video. Fully local.</b></p>

![Viral Video Editor — 94 motion-graphics templates](assets/hero.png)

Three agent skills. **viral-video-editor** edits an uploaded video into a viral-ready short:
transcribe → analyse → storyboard → **your approval** → render → verify → deliver.
**motion-prompt-creator** writes a MotionVid-style video brief from any idea.
**minecraft** (`/minecraft`) is a 3D Minecraft viral Shorts production spec — grid-locked voxel
geometry, golden-hour bloom, flying cameras, 60 fps RMS lip-sync, 4K 60 fps vertical export.
Everything runs on your machine (Python 3.11, static FFmpeg + libass, Pillow, faster-whisper, OpenCV):
no web app, no external AI APIs, no system packages replaced, the original video is never touched.

<p align="center"><sub>Antigravity · Claude Code · Codex — skills live in <code>.agents/skills/</code></sub></p>

## DEMO VIDEO

--------------------------------------------------------------------------------------------------------------------------------------------------------------------

https://github.com/user-attachments/assets/ad5498a7-d8a7-451a-aec0-ad2bd7b4de43

*THE VIDEO CLIPS WERE CUT BY ME NOT THE AGENT*

--------------------------------------------------------------------------------------------------------------------------------------------------------------------

https://github.com/user-attachments/assets/f13ff207-74cb-41b9-91e3-c4e53a0918d1

here i have only gave it the voice over
--------------------------------------------------------------------------------------------------------------------------------------------------------------------

https://github.com/user-attachments/assets/2edafb08-cd51-4652-936b-c41124a91f5c

--------------------------------------------------------------------------------------------------------------------------------------------------------------------

## How it works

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

| dc-12 Creator Kit captions (the default) | tr-09 White flash on a cut | kt-01 Word impact | dc-01 Highlight captions | ci-02 Chapter card | gm-02 Flight card | st-03 Map spotlight |
|---|---|---|---|---|---|---|
| <img src="assets/demo-kit-captions.gif" width="220" alt="dc-12 Creator Kit captions (the default)"> | <img src="assets/demo-white-flash.gif" width="220" alt="tr-09 White flash on a cut"> | <img src="assets/demo-word-impact.gif" width="220" alt="kt-01 Word impact"> | <img src="assets/demo-captions.gif" width="220" alt="dc-01 Highlight captions"> | <img src="assets/demo-chapter-card.gif" width="220" alt="ci-02 Chapter card"> | <img src="assets/demo-flight-card.gif" width="220" alt="gm-02 Flight card"> | <img src="assets/demo-map.gif" width="220" alt="st-03 Map spotlight"> |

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
| **minecraft** (`/minecraft`) | [`.agents/skills/minecraft/`](.agents/skills/minecraft/SKILL.md) | 3D Minecraft animated Shorts production spec: voxel geometry, golden-hour bloom, flying cameras, RMS lip-sync, 4K 60 fps vertical export — with the reference render pipeline in `refs/` |

## The template library

![All 94 templates](assets/gallery-all.jpg)

Click a thumbnail to see the animation. Each preview was rendered with the example content in
`templates/examples/<id>.content.json`.


### Kinetic typography (11)

Big words that move: impacts, marquees, magnifiers, split-flap boards. [Category sheet](assets/gallery-kinetic-typography.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-01.jpg" alt="kt-01 Word Impact" width="180"></a><br/><sub><b>kt-01</b> Word Impact<br/>modelled on: Kinetic Quote, Stat Pop</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-02.jpg" alt="kt-02 Blur Word Wheel" width="180"></a><br/><sub><b>kt-02</b> Blur Word Wheel<br/>modelled on: Blur Word Wheel</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-03.jpg" alt="kt-03 Marquee Rows" width="180"></a><br/><sub><b>kt-03</b> Marquee Rows<br/>modelled on: Marquee Word Rows</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-04.jpg" alt="kt-04 Gradient Text Reveal" width="180"></a><br/><sub><b>kt-04</b> Gradient Text Reveal<br/>modelled on: Cinematic Gradient Text Reveal</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-05.jpg" alt="kt-05 Magnifier Focus" width="180"></a><br/><sub><b>kt-05</b> Magnifier Focus<br/>modelled on: Magnifying Glass Focus</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-06.jpg" alt="kt-06 Stretch Type" width="180"></a><br/><sub><b>kt-06</b> Stretch Type<br/>modelled on: Stretch Text</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-07.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-07.jpg" alt="kt-07 Gravity Quote" width="180"></a><br/><sub><b>kt-07</b> Gravity Quote<br/>modelled on: Gravity Quote</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-08.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-08.jpg" alt="kt-08 Scattered Letters" width="180"></a><br/><sub><b>kt-08</b> Scattered Letters<br/>modelled on: Scattered Letters</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-09.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-09.jpg" alt="kt-09 Split Flap" width="180"></a><br/><sub><b>kt-09</b> Split Flap<br/>modelled on: Split-Flap Departure Board</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-10.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-10.jpg" alt="kt-10 Pixel Type" width="180"></a><br/><sub><b>kt-10</b> Pixel Type<br/>modelled on: Pixel Type, Retro Error Popups</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/kt-11.gif"><img src=".agents/skills/viral-video-editor/templates/previews/kt-11.jpg" alt="kt-11 Backdrop Word" width="180"></a><br/><sub><b>kt-11</b> Backdrop Word<br/>modelled on: independent design</sub></td>
</tr></table>


### Dynamic captions (12)

Word-timed captions: the Creator Kit look (dc-12, the default), boxes, typed highlights, pops, marker lists, AM subtitle styles, bilingual lines. [Category sheet](assets/gallery-dynamic-captions.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-01.jpg" alt="dc-01 Highlight Captions" width="180"></a><br/><sub><b>dc-01</b> Highlight Captions<br/>modelled on: Word by Word Captions, Word Box Highlights, Typing Text with Highlight</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-02.jpg" alt="dc-02 Boxed Keyword Captions" width="180"></a><br/><sub><b>dc-02</b> Boxed Keyword Captions<br/>modelled on: Word Box Highlights</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-03.jpg" alt="dc-03 Typed Highlight Captions" width="180"></a><br/><sub><b>dc-03</b> Typed Highlight Captions<br/>modelled on: Typing Text with Highlight, Typewriter Page</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-04.jpg" alt="dc-04 Word Pop Captions" width="180"></a><br/><sub><b>dc-04</b> Word Pop Captions<br/>modelled on: independent design</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-05.jpg" alt="dc-05 Marker Captions" width="180"></a><br/><sub><b>dc-05</b> Marker Captions<br/>modelled on: Chapter List Highlight, Tweet Highlighter, Vox Style Newspaper Article</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-06.jpg" alt="dc-06 Circled Keyword Captions" width="180"></a><br/><sub><b>dc-06</b> Circled Keyword Captions<br/>modelled on: Circled Key Words, Documentary Highlight Text</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-07.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-07.jpg" alt="dc-07 Crossout Replace Captions" width="180"></a><br/><sub><b>dc-07</b> Crossout Replace Captions<br/>modelled on: Marker Cross-Out, Who Gets Rich Off the Poor</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-08.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-08.jpg" alt="dc-08 Caption Stack" width="180"></a><br/><sub><b>dc-08</b> Caption Stack<br/>modelled on: independent design</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-09.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-09.jpg" alt="dc-09 Sentiment Colour Captions" width="180"></a><br/><sub><b>dc-09</b> Sentiment Colour Captions<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-10.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-10.jpg" alt="dc-10 Bilingual Captions" width="180"></a><br/><sub><b>dc-10</b> Bilingual Captions<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-11.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-11.jpg" alt="dc-11 AM Subtitle Animations" width="180"></a><br/><sub><b>dc-11</b> AM Subtitle Animations<br/>modelled on: Pop in Subtitles, Open Up Subtitles, Slide Up Subtitles, Zoom In Subtitles, Smooth PopUp Subtitles, Wave Sub-Text</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/dc-12.gif"><img src=".agents/skills/viral-video-editor/templates/previews/dc-12.jpg" alt="dc-12 Creator Kit Captions" width="180"></a><br/><sub><b>dc-12</b> Creator Kit Captions<br/>modelled on: independent design</sub></td>
</tr></table>


### Cinematic (8)

Chapter cards, lower thirds, documentary quotes, headlines, day counters. [Category sheet](assets/gallery-cinematic.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ci-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ci-01.jpg" alt="ci-01 Cinematic Intro" width="180"></a><br/><sub><b>ci-01</b> Cinematic Intro<br/>modelled on: Serif Chapter Title, Aura Cinematic Brand Reveal</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ci-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ci-02.jpg" alt="ci-02 Chapter Card" width="180"></a><br/><sub><b>ci-02</b> Chapter Card<br/>modelled on: Chapter Ribbon, Serif Chapter Title</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ci-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ci-03.jpg" alt="ci-03 Lower Third Cinematic" width="180"></a><br/><sub><b>ci-03</b> Lower Third Cinematic<br/>modelled on: Gold Glass Lower Thirds, Name Title</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ci-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ci-04.jpg" alt="ci-04 Documentary Quote" width="180"></a><br/><sub><b>ci-04</b> Documentary Quote<br/>modelled on: Documentary Quote, Quote Strike Panel</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ci-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ci-05.jpg" alt="ci-05 Headline Reveal" width="180"></a><br/><sub><b>ci-05</b> Headline Reveal<br/>modelled on: Newspaper Headline Reveal, News Headline Announcement</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ci-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ci-06.jpg" alt="ci-06 Paper Strip Title" width="180"></a><br/><sub><b>ci-06</b> Paper Strip Title<br/>modelled on: Paper Strip Title</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ci-07.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ci-07.jpg" alt="ci-07 Glitch Card" width="180"></a><br/><sub><b>ci-07</b> Glitch Card<br/>modelled on: Glitch Text</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ci-08.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ci-08.jpg" alt="ci-08 Day Counter" width="180"></a><br/><sub><b>ci-08</b> Day Counter<br/>modelled on: Vlog Day Counter</sub></td>
</tr></table>


### Transitions (12)

Kit white flashes, sheets and dips (the plan default on cuts), plus wipes, tears, flaps, glitch cuts, zooms, whip pans, light streaks. [Category sheet](assets/gallery-transitions.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-01.jpg" alt="tr-01 Accent Wipe" width="180"></a><br/><sub><b>tr-01</b> Accent Wipe<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-02.jpg" alt="tr-02 Split Slide" width="180"></a><br/><sub><b>tr-02</b> Split Slide<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-03.jpg" alt="tr-03 Paper Tear" width="180"></a><br/><sub><b>tr-03</b> Paper Tear<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-04.jpg" alt="tr-04 Flap Flip" width="180"></a><br/><sub><b>tr-04</b> Flap Flip<br/>modelled on: independent design</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-05.jpg" alt="tr-05 Glitch Cut" width="180"></a><br/><sub><b>tr-05</b> Glitch Cut<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-06.jpg" alt="tr-06 Zoom Through" width="180"></a><br/><sub><b>tr-06</b> Zoom Through<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-07.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-07.jpg" alt="tr-07 Whip Pan" width="180"></a><br/><sub><b>tr-07</b> Whip Pan<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-08.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-08.jpg" alt="tr-08 Light Streak" width="180"></a><br/><sub><b>tr-08</b> Light Streak<br/>modelled on: Logo Streak Reveal</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-09.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-09.jpg" alt="tr-09 White Flash" width="180"></a><br/><sub><b>tr-09</b> White Flash<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-10.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-10.jpg" alt="tr-10 White Sheet Pass" width="180"></a><br/><sub><b>tr-10</b> White Sheet Pass<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-11.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-11.jpg" alt="tr-11 White Dip / Rise" width="180"></a><br/><sub><b>tr-11</b> White Dip / Rise<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/tr-12.gif"><img src=".agents/skills/viral-video-editor/templates/previews/tr-12.jpg" alt="tr-12 Before/After Wipe" width="180"></a><br/><sub><b>tr-12</b> Before/After Wipe<br/>modelled on: independent design</sub></td>
</tr></table>


### Documentary & storytelling (9)

Chapter lists, gauges, map spotlights, timelines, clippings, contrast arrows. [Category sheet](assets/gallery-documentary-storytelling.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ed-09.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ed-09.jpg" alt="ed-09 Measurement Lines" width="180"></a><br/><sub><b>ed-09</b> Measurement Lines<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/st-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/st-01.jpg" alt="st-01 Chapter List" width="180"></a><br/><sub><b>st-01</b> Chapter List<br/>modelled on: Chapter List Highlight</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/st-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/st-02.jpg" alt="st-02 Year Title" width="180"></a><br/><sub><b>st-02</b> Year Title<br/>modelled on: Big Stat Story</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/st-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/st-03.jpg" alt="st-03 Map Spotlight" width="180"></a><br/><sub><b>st-03</b> Map Spotlight<br/>modelled on: Map Spotlight, Location Pin, Country Highlight Map</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/st-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/st-04.jpg" alt="st-04 Timeline Marker" width="180"></a><br/><sub><b>st-04</b> Timeline Marker<br/>modelled on: Arrow Timeline</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/st-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/st-05.jpg" alt="st-05 Source Card" width="180"></a><br/><sub><b>st-05</b> Source Card<br/>modelled on: Frosted List Card, Glass Side Panel</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/st-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/st-06.jpg" alt="st-06 Reveal List" width="180"></a><br/><sub><b>st-06</b> Reveal List<br/>modelled on: Who Gets Rich Off the Poor</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/st-07.gif"><img src=".agents/skills/viral-video-editor/templates/previews/st-07.jpg" alt="st-07 Clipping Zoom" width="180"></a><br/><sub><b>st-07</b> Clipping Zoom<br/>modelled on: Marker Callouts, Breaking News Story</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/st-08.gif"><img src=".agents/skills/viral-video-editor/templates/previews/st-08.jpg" alt="st-08 Contrast Arrow" width="180"></a><br/><sub><b>st-08</b> Contrast Arrow<br/>modelled on: Contrast Arrow, Arrow Fan Checklist</sub></td>
</tr></table>


### Gaming & esports (8)

Kill feeds, scoreboards, stat pops, timers, pixel scores, versus cards. [Category sheet](assets/gallery-gaming-esports.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/gm-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/gm-01.jpg" alt="gm-01 Kill Feed" width="180"></a><br/><sub><b>gm-01</b> Kill Feed<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/gm-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/gm-02.jpg" alt="gm-02 Scoreboard Bar" width="180"></a><br/><sub><b>gm-02</b> Scoreboard Bar<br/>modelled on: Flight Progress Card, Ranked List Highlight</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/gm-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/gm-03.jpg" alt="gm-03 Stat Card" width="180"></a><br/><sub><b>gm-03</b> Stat Card<br/>modelled on: Stat Card Count-Up, Profile Stats Card</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/gm-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/gm-04.jpg" alt="gm-04 Moment Zoom" width="180"></a><br/><sub><b>gm-04</b> Moment Zoom<br/>modelled on: Stat Pop</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/gm-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/gm-05.jpg" alt="gm-05 Round Timer" width="180"></a><br/><sub><b>gm-05</b> Round Timer<br/>modelled on: Quiz Question Timer, Drop Countdown Sticker</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/gm-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/gm-06.jpg" alt="gm-06 Meter Fill" width="180"></a><br/><sub><b>gm-06</b> Meter Fill<br/>modelled on: Loading Progress Bar, Premium Gauge Progress</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/gm-07.gif"><img src=".agents/skills/viral-video-editor/templates/previews/gm-07.jpg" alt="gm-07 Pixel Score" width="180"></a><br/><sub><b>gm-07</b> Pixel Score<br/>modelled on: Pixel Type, Retro Error Popups</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/gm-08.gif"><img src=".agents/skills/viral-video-editor/templates/previews/gm-08.jpg" alt="gm-08 Versus Card" width="180"></a><br/><sub><b>gm-08</b> Versus Card<br/>modelled on: Versus Sticker Lists, Butterfly Compare Bars</sub></td>
</tr></table>


### Podcast (6)

Speaker titles, follow pills, audiograms, quote cards, progress bars. [Category sheet](assets/gallery-podcast.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/pc-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/pc-01.jpg" alt="pc-01 Speaker Lower Third" width="180"></a><br/><sub><b>pc-01</b> Speaker Lower Third<br/>modelled on: Simple Profile Lower Thirds, Name Title</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/pc-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/pc-02.jpg" alt="pc-02 Handle Pill" width="180"></a><br/><sub><b>pc-02</b> Handle Pill<br/>modelled on: Glass Follow Pill, Simple Handle Lower Thirds</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/pc-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/pc-03.jpg" alt="pc-03 Audiogram" width="180"></a><br/><sub><b>pc-03</b> Audiogram<br/>modelled on: Audio Visualizer, Podcast Clip Audiogram</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/pc-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/pc-04.jpg" alt="pc-04 Quote Card" width="180"></a><br/><sub><b>pc-04</b> Quote Card<br/>modelled on: Modern Quote Card</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/pc-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/pc-05.jpg" alt="pc-05 Punch In Caption" width="180"></a><br/><sub><b>pc-05</b> Punch In Caption<br/>modelled on: independent design</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/pc-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/pc-06.jpg" alt="pc-06 Progress Bar" width="180"></a><br/><sub><b>pc-06</b> Progress Bar<br/>modelled on: independent design</sub></td>
</tr></table>


### Educational (6)

Numbered steps, definition cards, checklists, versus lists, sticky notes, top lists. [Category sheet](assets/gallery-educational.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ed-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ed-01.jpg" alt="ed-01 Numbered Steps" width="180"></a><br/><sub><b>ed-01</b> Numbered Steps<br/>modelled on: Premium Process Diagram, Step by Step Circle Process</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ed-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ed-02.jpg" alt="ed-02 Definition Card" width="180"></a><br/><sub><b>ed-02</b> Definition Card<br/>modelled on: Definition Card</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ed-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ed-03.jpg" alt="ed-03 Checklist Card" width="180"></a><br/><sub><b>ed-03</b> Checklist Card<br/>modelled on: Notes Checklist, Frosted List Card</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ed-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ed-04.jpg" alt="ed-04 Versus Lists" width="180"></a><br/><sub><b>ed-04</b> Versus Lists<br/>modelled on: Versus Sticker Lists, Butterfly Compare Bars</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ed-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ed-05.jpg" alt="ed-05 Sticky Notes" width="180"></a><br/><sub><b>ed-05</b> Sticky Notes<br/>modelled on: Sticky Notes</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ed-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ed-06.jpg" alt="ed-06 Top List" width="180"></a><br/><sub><b>ed-06</b> Top List<br/>modelled on: Top 5 Countdown List, Quick Tips List</sub></td>
</tr></table>


### Social media (6)

Hook titles, subscribe CTAs, comment replies, polls, milestones, panel reveals. [Category sheet](assets/gallery-social-media.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/sm-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/sm-01.jpg" alt="sm-01 Hook Title" width="180"></a><br/><sub><b>sm-01</b> Hook Title<br/>modelled on: Hook Title Card</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/sm-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/sm-02.jpg" alt="sm-02 Subscribe Cta" width="180"></a><br/><sub><b>sm-02</b> Subscribe Cta<br/>modelled on: Subscribe Bar Click, Link in Bio End Card</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/sm-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/sm-03.jpg" alt="sm-03 Comment Reply" width="180"></a><br/><sub><b>sm-03</b> Comment Reply<br/>modelled on: Comment Reply Bubble, Chat Message Reveal</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/sm-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/sm-04.jpg" alt="sm-04 Poll Sticker" width="180"></a><br/><sub><b>sm-04</b> Poll Sticker<br/>modelled on: Story Poll Sticker, Quiz Question Timer</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/sm-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/sm-05.jpg" alt="sm-05 Milestone Counter" width="180"></a><br/><sub><b>sm-05</b> Milestone Counter<br/>modelled on: 3D Milestone Card, Heart Like Burst</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/sm-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/sm-06.jpg" alt="sm-06 Panel Reveal" width="180"></a><br/><sub><b>sm-06</b> Panel Reveal<br/>modelled on: Story Frames, Phone Carousel</sub></td>
</tr></table>


### Infographics (4)

Count-ups, bar / ring / line charts. [Category sheet](assets/gallery-infographics.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/in-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/in-01.jpg" alt="in-01 Count Up Stat" width="180"></a><br/><sub><b>in-01</b> Count Up Stat<br/>modelled on: Stat Card Count-Up, Big Stat Story, Stat Pop</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/in-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/in-02.jpg" alt="in-02 Bar Chart" width="180"></a><br/><sub><b>in-02</b> Bar Chart<br/>modelled on: Documentary Bar Chart, Butterfly Compare Bars</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/in-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/in-03.jpg" alt="in-03 Ring Progress" width="180"></a><br/><sub><b>in-03</b> Ring Progress<br/>modelled on: Documentary Data Rings, Pie Chart Marketing Spend</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/in-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/in-04.jpg" alt="in-04 Line Chart" width="180"></a><br/><sub><b>in-04</b> Line Chart<br/>modelled on: Documentary Line Chart, Premium Line Chart</sub></td>
</tr></table>


### Minimalist (3)

Centred type, line lower thirds, paper quotes. [Category sheet](assets/gallery-minimalist.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/mi-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/mi-01.jpg" alt="mi-01 Centered Type" width="180"></a><br/><sub><b>mi-01</b> Centered Type<br/>modelled on: Simple Centered Lower Thirds, Serif Chapter Title</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/mi-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/mi-02.jpg" alt="mi-02 Line Lower Third" width="180"></a><br/><sub><b>mi-02</b> Line Lower Third<br/>modelled on: Simple Line Lower Thirds</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/mi-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/mi-03.jpg" alt="mi-03 Paper Quote" width="180"></a><br/><sub><b>mi-03</b> Paper Quote<br/>modelled on: Documentary Highlight, Editorial Science Intro</sub></td>
</tr></table>


### Experimental (3)

Neon signs, blob titles, text cylinders. [Category sheet](assets/gallery-experimental.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ex-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ex-01.jpg" alt="ex-01 Neon Sign" width="180"></a><br/><sub><b>ex-01</b> Neon Sign<br/>modelled on: Neon Sign</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ex-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ex-02.jpg" alt="ex-02 Blob Title" width="180"></a><br/><sub><b>ex-02</b> Blob Title<br/>modelled on: Morphing Blob Title</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/ex-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/ex-03.jpg" alt="ex-03 Text Cylinder" width="180"></a><br/><sub><b>ex-03</b> Text Cylinder<br/>modelled on: Spinning Text Cylinder</sub></td>
</tr></table>


### Long-form intros (6)

16:9 channel intros rebuilt from the owner's Alight Motion preset pack: cinematic bars, swinging words, split entry, elastic spin, impact shake and character rise; dc-11 adds the pack's AM subtitle styles. [Category sheet](assets/gallery-long-form-intros.jpg)

<table><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/li-01.gif"><img src=".agents/skills/viral-video-editor/templates/previews/li-01.jpg" alt="li-01 Cinematic Bars Intro" width="180"></a><br/><sub><b>li-01</b> Cinematic Bars Intro<br/>modelled on: Cinematic Animation</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/li-02.gif"><img src=".agents/skills/viral-video-editor/templates/previews/li-02.jpg" alt="li-02 Swing Words Intro" width="180"></a><br/><sub><b>li-02</b> Swing Words Intro<br/>modelled on: Intro Smooth Animation</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/li-03.gif"><img src=".agents/skills/viral-video-editor/templates/previews/li-03.jpg" alt="li-03 Split Entry Intro" width="180"></a><br/><sub><b>li-03</b> Split Entry Intro<br/>modelled on: Intro Text Animation 1</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/li-04.gif"><img src=".agents/skills/viral-video-editor/templates/previews/li-04.jpg" alt="li-04 Elastic Spin Intro" width="180"></a><br/><sub><b>li-04</b> Elastic Spin Intro<br/>modelled on: Intro Text Animation 2</sub></td>
</tr><tr>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/li-05.gif"><img src=".agents/skills/viral-video-editor/templates/previews/li-05.jpg" alt="li-05 Impact Shake Intro" width="180"></a><br/><sub><b>li-05</b> Impact Shake Intro<br/>modelled on: Intro Text Animation 3</sub></td>
<td width="25%" align="center"><a href=".agents/skills/viral-video-editor/templates/previews/li-06.gif"><img src=".agents/skills/viral-video-editor/templates/previews/li-06.jpg" alt="li-06 Char Rise Intro" width="180"></a><br/><sub><b>li-06</b> Char Rise Intro<br/>modelled on: Text Rise Animation</sub></td>
</tr></table>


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

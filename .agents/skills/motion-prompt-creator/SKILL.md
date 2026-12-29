---
name: motion-prompt-creator
description: >-
  Turns whatever a customer wants — a product, a topic, a link, a PDF, a set of numbers, a raw
  idea — into a complete video prompt in the style used by MotionVid ("ask for a video like you
  would ask a designer"): length and aspect ratio up front, a hook, scene-by-scene script with
  on-screen text, narration, music/brand direction, plus a MotionVid-API-compatible request JSON
  and an edit plan the viral-video-editor skill can render locally. Use when someone asks for a
  "video prompt", wants to "make a video about X", "write a prompt for MotionVid / Veo / Sora", or
  needs a storyboard before producing a video.
---

# Motion Prompt Creator

MotionVid's agent model, learned from its public pages (agents/claude, api-docs, 2026-12-29):

- You brief a video **in plain language, like briefing a designer**. Say the **length and the
  aspect ratio (16:9 or 9:16) in the first message**.
- The service then writes the **script**, animates each **scene**, records the **voiceover**, adds
  **music** and the **brand kit**, shows a **preview before rendering**, and takes **revisions in
  plain words**.
- Its API request (`POST /v1/videos`) carries: `prompt`, `model`, `duration`, `aspect_ratio`
  (`16:9`, `9:16`, `1:1`, `4:5`), `narration`, `narration_language`, `music`, `sfx`, `ai_video`
  (`auto|on|off|full`), `storyboard` (approval gates), `on_screen_text`, `plan`, `self_review`,
  `brand_settings` (colours, heading/body fonts, visual_style, brand_name, brand_description),
  `images` / `documents` / `audio` / `reference_videos`.
- Example briefs published on the site: "Make a 45 second explainer of this PDF for new customers,
  friendly voiceover." · "Make a 30 second explainer on how compound interest works, with
  voiceover and music." · "Turn https://yourapp.com into a 20 second vertical launch ad that ends
  on our logo." · "Make a 15 second animated bar chart of these numbers: 2023 1.2M, 2024 2.9M,
  2025 6.4M."

This skill recreates that: it produces the brief a designer-turned-video-system needs, for any
request. It never calls an external AI service — the agent writing the brief is the intelligence.

## Workflow

1. **Intake.** From the user's message, assets (links, PDFs, numbers, footage) and questions,
   establish: purpose (launch ad · explainer · documentary scene · short-form hook · data video ·
   logo/brand · edit of existing footage), audience, length, aspect ratio, language(s), narration
   voice (tone), music mood, brand kit (colours, fonts, name, one-line description), assets,
   must-say facts, call to action. Ask only for what changes the result (length/ratio/purpose);
   otherwise choose sensible defaults and state them.
2. **Structure the video** (`references/prompt-patterns.md`): hook in the first 3 s, 2–6 s scenes
   for shorts (4–10 s for explainers), one idea per scene, a closing CTA. Narration budget:
   ≈ 2.5 words per second (English), ≈ 2 words/s Hindi; on-screen text ≤ 8 words per scene.
3. **Write three artefacts** and save them in `output/<project>/`:
   - `prompt.md` — the designer-style brief (one paragraph) + scene table (time, visual,
     on-screen text, narration, motion, template hint from the viral-video-editor library).
   - `motionvid-request.json` — the API-shaped request (see `scripts/brief.py`).
   - `edit-plan-selections.json` — `{template, start, end, content, reason}` per scene for
     `viral-video-editor` `plan --action build` when the user wants a local render.
4. **Check** with `bash scripts/brief.py check brief.json` (duration adds up, word budgets fit,
   aspect/length present). Fix and re-check.
5. **Present** the brief for approval before anything is rendered ("show the preview before
   rendering" is part of the model).

## Hard rules

- Never invent product facts, prices, statistics or quotes; use `[placeholder]` and ask.
- Length and aspect ratio are stated first, always.
- Keep the user's words for names and key phrases.
- Style names from the site (Johnny Harris, Vox, Kurzgesagt, Warm Paper, Highlighter, Sketchbook…)
  are used only as *style directions* in prose ("paper-cutout documentary look"), never as claims
  of affiliation, and no MotionVid assets are used.

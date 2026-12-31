# Prompt patterns (what the reference site's briefs look like)

Source: MotionVid public pages — home ("One prompt. Any kind of video."), `/agents/claude`
(agent usage guide) and `/api-docs` (request schema), read on 2026-12-29. Quoted examples are the
site's own published example prompts; everything else here is our procedure.

## The brief shape

1. **Length and aspect ratio first** — "Say the length and the aspect ratio (16:9 or 9:16) in the
   first message." Default 30 s for multi-scene videos, 15 s for single-scene; up to 20 min.
2. **Purpose + subject in one sentence** — a 45 s explainer *of this PDF* for *new customers*; a
   20 s vertical launch ad that *ends on our logo*; a 15 s animated bar chart *of these numbers*.
3. **Voice and sound** — narration on/off, tone ("friendly voiceover"), language, music, SFX.
4. **Brand kit** — primary/secondary/accent colours, heading and body fonts, visual style,
   brand name and one-line description; images, documents, audio, reference videos as inputs.
5. **Process** — script → animated scenes → voiceover → preview → plain-word revisions.

## Scene grammar (ours)

| Beat | Share of length | Job | Typical templates |
|---|---|---|---|
| Hook | first 3 s | stop the scroll: one bold claim, question or number | kt-01, kt-06, sm-01, gm-04, dc-04 |
| Setup | 10–20 % | context in one line | ci-02, st-04, ed-01 |
| Body | 60–75 % | one idea per 2–6 s scene (shorts) or 4–10 s (explainers) | category by content: dc-*, st-*, ed-*, in-*, pc-* |
| Proof / data | inside body | numbers as count-ups, bars, rings, lines | in-01…in-04, st-02, gm-03 |
| CTA | last 3–5 s |one action, on-screen and spoken | sm-02, ci-06, mi-01 |

Budgets: narration ≈ 2.5 words/s (English), ≈ 2 words/s (Hindi); on-screen text ≤ 8 words per
scene; captions 2–4 words per chunk (dc-12 is the kit default; dc-01…dc-11 for other looks); the
plan already puts a white-flash cut between scenes (kit default) — ask for more only between
chapters.

## Style directions (prose only)

Observed style families on the site: documentary paper-and-highlighter looks, sketch/science
explainers, warm paper ads, bold kinetic typography, minimal lower thirds, HUD/gaming overlays,
data-chart explainers. Describe the look in words ("warm paper, hand-drawn circles, serif quotes")
and map colours/fonts into `brand_settings`; do not claim affiliation with any creator.

## Mapping to the local library

Pick templates by content type, then let `viral-video-editor plan --action build` fill captions
from the transcript. Captions default to dc-12 (the Creator Edit Kit look) and plans get the kit
grade, zoom punch, cut policy and music automatically (`--no-kit` to opt out; see the
viral-video-editor's `docs/CREATOR_KIT.md`). ALWAYS name a style — Gadzhi (luxury/business),
Vox (explainer), Bold Impact (motivation), Real Estate, Construction, Podcast, Finance, SaaS,
Ali Abdaal Clean, Creator Explainer, Motion Graphics — the edit applies it via `plan --style`
(a `talking-head` default applies when unnamed); colours come from `plan --brand <client>` or
the footage (`scripts/theme`). Styles are the priority layer (`docs/EDIT_KIT.md`). Text templates (kt-*, ci-*, st-*, ed-*, in-*) need `content` written by the
agent from the brief — never invented facts; use `[placeholder]` until the user confirms.

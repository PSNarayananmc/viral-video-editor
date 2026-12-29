# Additional trend research (short-form editing styles)

Research date: **2026-12-28**. Companion to `MOTIONVID_RESEARCH.md` (primary design reference).

## 1. Rules applied before calling anything "currently trending"

A style is labelled **T (currently trending)** only if **two independent public sources dated within
the previous 30 days (2026-11-28 to 2026-12-28)** name it. Anything older, single-source or
undated is labelled **E (evergreen)** or **X (experimental)**. No view counts, popularity figures or
"virality" statistics from these sources are reproduced as facts in this skill; they are vendor or
blog analyses and the skill does not depend on them.

## 2. Sources actually inspected

| Source | URL | Date on page | What it contributed |
|---|---|---|---|
| Creators Suite — "Short Form Video Trends: What Editors Are Doing Now" | https://creatorssuite.ai/blog/short-form-video-trends | Published Dec 10, 2026 | Hook-first openings (3–5 word on-screen text), captions as a design layer (2–5 words at a time, one highlighted keyword, one highlight colour, ≥1.2 s hold, avoid app button zones), a new shot/zoom/graphic every 2–3 s, punch-ins on key phrases, b-roll cutaways, reframing horizontal footage to 9:16, music under the voice. Notes that most figures in this space are unsourced vendor claims. |
| blog.mean.ceo — "Instagram Reels Trends \| December, 2026 (Startup Edition)" | https://blog.mean.ceo/instagram-reels-trends-december-2026 | Published Dec 9, 2026; section updated Dec 23, 2026 | Text-reveal/hidden-message formats, scrapbook recap edits ("pages flip up one by one"), fast transitions for completion, montage formats, text-led videos consumable on mute, strong hooks in the first 3 seconds, "then vs now" pairings, 15–30 s Reels. Cites weekly trackers (SocialPilot, Later "18 December", Virlo "23 December"). |
| Lightreel — "What Is Trending on Instagram in 2026" | https://lightreel.ai/blogs/whats-trending-on-instagram | "Last updated December 26, 2026" (activity Dec 19–26, 2026) | Beat-synced transformation edits, original-audio/one-take formats outperforming over-editing in narrative content, opening text that establishes the scenario before the payoff, numbered on-screen movements with a closing time, reveal-first editing, montage recaps, "the carousel idea packaged as a Reel". No third-party data sources named. |
| Revid — "Short Form Video Trends 2026: Formats That Win (With Data)" | https://www.revid.ai/blog/short-form-video-trends | Updated November 6, 2026 — **outside the 30-day window** | Fewer spoken words, visuals and on-screen text carrying the video; designed for mute; POV framing; hook → pattern interrupt → payoff; numbered series with a reusable opener. Used as supporting context only. |
| Increditors — "Video Editing Trends 2026" | https://increditors.com/video-editing-trends-2026-whats-changing-for-creators | No date verified | Search-result summary only; not used for any classification. |
| Kreateflo — "Kinetic Typography: Essential 2026 Video Retention Guide" | https://kreateflo.com/blog/why-kinetic-typography-keeps-viewers-engaged-on-short-form-video-1 | No date verified | Search-result summary only; its "42% completion" figure is **not** used. |

### Sources listed in the brief that were **not** inspected in Phase 1

TikTok Creative Center, public CapCut trend pages, Motionographer, Behance, Dribbble, Envato
editorial articles, professional creator editing breakdowns and motion-design portfolios were
**not** visited in this phase because of time budget. They are scheduled as the first task of
`refresh_templates` (Phase 4) and their absence is recorded in `KNOWN_ISSUES.md` when it is
created. No claim in this skill relies on them.

## 3. Classification of techniques

| Technique | Class | Evidence (sources inside the window) | Where it is used |
|---|---|---|---|
| Designed captions: few words at a time, one highlighted keyword, one highlight colour | **T** | Creators Suite (Dec 10), mean.ceo (Dec 9/23: "text-led videos consumable on mute") | dc-01, dc-02, dc-04, sm-01 |
| Hook-first opening within the first 3 seconds, short on-screen hook text | **T** | Creators Suite, mean.ceo, Lightreel (opening text establishing the scenario) | sm-01, kt-01, storyboard hook selection |
| Fast pacing: a new visual beat every 2–3 s, fast transitions | **T** | Creators Suite ("new shot/zoom/graphic every 2–3 s"), mean.ceo ("fast transitions") | editing-intensity presets, transitions tr-01…tr-08 |
| Scrapbook / photo-panel "carousel as a Reel" motion | **T** | Lightreel ("carousel idea packaged as a Reel"), mean.ceo ("scrapbook recap edits… pages flip up one by one") | sm-06 panel-reveal, ci-06 paper-strip-title |
| Restraint: original audio and one-take formats outperforming over-editing; candid/authentic treatment | **T** (as a counter-trend) | Lightreel, Creators Suite ("authentic/behind-the-scenes editing") | editing-intensity "low" preset; rule that every graphic must have an editorial purpose |
| Punch-in zooms on key phrases | E | Creators Suite only (single source) | pc-05, gm-04 |
| Reframing horizontal footage to 9:16 | E | Creators Suite only | V-layer reframing in `plan` |
| Numbered on-screen movements / counters | E | Lightreel only | ci-08 day-counter, ed-01 |
| "Then vs now" before/after pairing | E | mean.ceo only | ed-04 versus-lists, gm-08 versus-card |
| Reveal-first editing (payoff before context) | E | Lightreel only | storyboard ordering option |
| Kinetic typography, word-by-word reveals, text masking, split-flap, glitch, neon, 3D text cylinder | E / X | MotionVid catalogue (evergreen motion-design techniques) | kt-01…kt-10, ex-01…ex-03 |
| Lower thirds, chapter cards, documentaries with maps/timelines/sources | E | MotionVid catalogue, landing-page workflows | ci-*, st-* |
| HUD-inspired gaming graphics (kill feed, scoreboard, meters, timers) | E (independent) | No MotionVid reference; standard broadcast-HUD conventions | gm-01…gm-08 |
| Bilingual Hindi/Hinglish captions, sentiment-coloured captions, cross-out-and-replace captions | X | Independent designs; no public reference found | dc-07, dc-09, dc-10 |

## 4. Editorial rules derived from the research

1. One accent colour and at most two font families per video (also a MotionVid pattern: nearly
   every inspected template uses one accent on a neutral ground).
2. Captions: 2–5 words per chunk, current word highlighted, held ≥ 1.2 s, kept out of the
   platform's button zones and off the speaker's face.
3. Change the visual (cut, punch-in, graphic or caption state) every 2–3 seconds at normal
   intensity; at low intensity only on pauses and key phrases.
4. Open on the strongest moment or a 3–5 word hook within the first three seconds, chosen from the
   transcript, never fabricated.
5. Do not over-edit: when the speaker's delivery is the value (storytelling, podcast), prefer
   captions and one lower third over frequent graphics.
6. Never add emojis, random sound effects or particles; suggest audio names separately for the
   user to add in Instagram/YouTube.

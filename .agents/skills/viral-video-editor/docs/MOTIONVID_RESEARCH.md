# MotionVid Research — public catalogue study and mapping

Research date: **2026-12-28** (all observations). Researcher: automated agent (Phase 1 of the
`viral-video-editor` plan). This document records only what was actually observed on the public
website. Nothing here is an official MotionVid document, and no MotionVid asset is redistributed.

## 1. What was accessible

| Item | Result |
|---|---|
| `https://motionvid.ai/templates` | Public, HTTP 200, no login wall for browsing. Server-rendered HTML (Next.js). |
| `robots.txt` | Allows `/templates/` and `/templates/*/`; disallows `/api/`, `/_next/`, `/static/`, `*.json`. **Only allowed pages and the advertised sitemap were fetched.** No disallowed endpoint was called. |
| `sitemap.xml` | 333 URLs: 230 template/category URLs, 62 blog posts, 25 root pages, 9 use-case pages, 5 agent pages, 2 tool pages. |
| Category pages fetched | 14 (`text-animation`, `chart-animation`, `lower-thirds`, `process-animation`, `instagram-animation`, `app-animation`, `promo-video`, `logo-animation`, `youtube-intro`, `map-animation`, `countdown-video`, `news-intro`, `start-end-video`, `ai-video`). |
| Templates with a public preview video | **325 unique** (id, title, URL, poster, MP4). All 325 preview MP4s were downloadable (public CDN URLs embedded in the pages). |
| Previews inspected frame-by-frame | **196 motion-graphics templates** (six evenly spaced frames each, as labelled contact sheets). |
| Previews **not** inspected | 129 "Start-end AI video"/"AI video" previews (AI-generated footage prompts, not motion-graphics elements); the 9 "Countdowns" cards (that page uses a different card component that the parser did not capture); 34 sitemap URLs not listed on the fetched category pages. |
| Pricing / auth | FAQ on the page: templates are free to edit in-browser; free plan exports 3 min/month at 720p; paid plans add more. The site claims "210+ free motion graphics templates". **No account was created and nothing behind a paywall was accessed.** |

### Catalogue structure (from the page's embedded category data)

| Family | Category (slug) | Label | Listed |
|---|---|---|---|
| Motion graphics | text-animation | Titles & text | 64 |
| Motion graphics | instagram-animation | Instagram & TikTok | 29 |
| Motion graphics | chart-animation | Charts & stats | 28 |
| Motion graphics | process-animation | Process & timelines | 28 |
| Motion graphics | app-animation | App & UI | 25 |
| Motion graphics | promo-video | Promo & ads | 22 |
| Motion graphics | logo-animation | Logo animations | 15 |
| Motion graphics | lower-thirds | Lower thirds | 14 |
| Motion graphics | youtube-intro | YouTube intros | 13 |
| Motion graphics | countdown-video | Countdowns | 9 (not captured) |
| Motion graphics | map-animation | Maps | 7 |
| Motion graphics | news-intro | News | 6 |
| AI video | ai-explainers, ai-cinematic, ai-maps, ai-paper-characters, ai-ads, ai-news, ai-social, ai-charts, ai-lists, ai-titles, start-end-video | AI footage prompts | 129 previews |

Counts overlap (a template can sit in several categories), so they sum to more than the unique total.

### Format facts observed across the 196 inspected previews

- **182 of 196 are 1280×720 landscape**; 14 are vertical (~404×720).
- **Almost all are exactly 4.0 s long** (range 3–8 s), **30 fps**.
- The library is therefore a set of short, mostly landscape *elements* (titles, lower thirds,
  charts, cards). **Adapting these techniques to 9:16 short-form overlays is original work**, not a
  recreation of MotionVid's layouts.

### Landing-page "workflows" (end-to-end niche styles)

The landing page also shows 51 "workflow" cards with one-line descriptions and a still preview each
(`motionvid.ai/workflows/*.jpg`). These are AI editing recipes rather than templates. Ten stills were inspected (the "Documentary chapter" and "History reel" cards are described from their site text and the latter's still). The relevant ones for this skill:

| Workflow card | Section | Description on the site | What the still shows |
|---|---|---|---|
| Talking-head reel, edited like a fitness creator | YouTube edits | "You cut out on paper, visuals on top, captions with boxed key words" | Presenter cut-out over an anatomy image, numbered red circles, arrows, boxed keyword label |
| Podcast clip, Ali Abdaal style | YouTube edits | "Your voice, your cuts, bold paper cards" | Red podcast card with headline and a cut-out speaker |
| Business story, highlighter style | Documentary | "Numbers, dates, one turning point" | Big year "2011", small caps line, yellow marker highlight |
| YouTube channel intro | YouTube edits | "Mark snaps together, name punches in, tagline slides up, zoom-through exit" | Navy frame; "{ · }" mark in blue beside "Build Notes" with a small tagline |
| Documentary chapter | Documentary | "The year, the number, an archive photo, a real quote" | Still not fetched; design taken from the site description and the "Business story, highlighter style" still |
| Money story with archive photos | Documentary | "A famous number, archive photos, glowing type, one turning point" | Paper map, red pin, yellow highlighted "The Strait of Hormuz" |
| Video essay reel | Explainers | "Italic serif lead-ins, big bold words, a new shot every second" | Italic "a demo" + large "video", UI card with bars |
| Trading risk reel | Explainers | "Hook, risky case, safe case, the recovery maths, takeaway" | "+69%" in red with "FROM −41%" tag on a paper card |
| Three tips, vertical reel | Education | "A hook, three tips on real phone screens, save this" | "2/3" step index, underlined title, arrows, phone UI |
| Direct response video ad | Ads | "Hard cuts on every line, huge type, your app on phones" | Phone cut-out, yellow highlighted caption, labelled chips |
| History reel, vertical | Documentary | "A year, a document, a twist: cut-outs on sepia, made for phones" | Vintage newspaper "The Gazette · 1889 · PARIS" |

## 2. How to read the mapping tables

- **Columns cover the 14 required fields**: name (1), source URL (2), category (3), visual
  description (5), animation sequence (6), typography (7), colour (8), transition behaviour (9,
  inside the animation column), timing (10), best use (11), content types (12), implementation
  approach (13), original implementation name (14). Research date is 2026-12-28 for every row.
- **Preview URL (field 4)**: every row has a public preview MP4 embedded on its template page;
  the exact URL is stored in `research/motionvid_catalog.json` under `preview_video_url` (key:
  `title`). Previews are not bundled with this skill.
- **Animation sequences are approximate**: they were read from six evenly spaced frames of a
  4-second preview, plus the visible differences between frames. Exact easing and frame-accurate
  timing were **not** measured.
- **Class**: T = currently trending (two independent sources ≤ 30 days old), E = evergreen,
  X = experimental. See `RESEARCH.md` for the trend evidence.
- Our implementations are **independent**. Names in "Our implementation" are working names of
  templates in `TEMPLATE_MAP.md`.

## 3. Kinetic typography references (MotionVid "Titles & text")

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed (frames) | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Kinetic Quote](https://motionvid.ai/templates/kinetic-typography-quote-vWBgEFbRBLLp0nnWk8JE) | Titles & text | Dark paper texture; one condensed uppercase quote in white, centred | Line punches in large, settles to final size with small vertical bob; thin accent underline draws; holds | Condensed uppercase sans · white on near-black, red hairline · no transition (self-contained) | 4.0 s | Quote hooks · storytelling, podcast | `kt-01 word-impact` — ASS `\t` scale 130→100 with overshoot easing; one line per beat (E) |
| [Stat Pop](https://motionvid.ai/templates/percentage-counter-animation-rK6REYdJDoh3XkBcTqZU) | Charts & stats | Blurred room footage; enormous "90%" centred | Number pops in at full size in one frame, stays static | Heavy sans · white on blurred warm footage | 4.0 s | Big statistic · business, educational | `kt-01` (shared), `in-01 count-up-stat` (G) |
| [Blur Word Wheel](https://motionvid.ai/templates/rotating-word-carousel-animation-1LUuFt21JDB2Dl7tXpdo) | Titles & text | Black; a vertical column of words with an arrow pointing at the active word | Column scrolls upward one word per ~0.6 s; off-focus words blurred and dim, active word sharp white | Medium sans · white on black, grey blur · vertical push | 4.0 s | Lists of alternatives · tech, commentary | `kt-02 blur-word-wheel` — graphics layer, gaussian blur per word (E) |
| [Marquee Word Rows](https://motionvid.ai/templates/marquee-text-animation-eXkkLf0AatEGg5ikAjSZ) | Titles & text | Black; five rows of dotted words scrolling in alternate directions | Rows scroll continuously; at ~2.3 s one row stops and its word becomes large lime green | Bold condensed sans · white/dark green/lime on black | 4.0 s | Brand keywords · tech, promo | `kt-03 marquee-rows` — graphics layer, row scroll + accent stop (E) |
| [Cinematic Gradient Text Reveal](https://motionvid.ai/templates/gradient-blur-text-reveal-JcXHpPI9wooNEMeS7pCo) | Titles & text | Black; small sentence with pink-to-purple gradient | Words appear left to right with a soft bloom, blur clears | Regular sans · pink/violet gradient on black · fade-in | 4.0 s | Mood statements · cinematic, documentary | `kt-04 gradient-text-reveal` — graphics layer, gradient fill revealed by animated mask (E) |
| [Magnifying Glass Focus](https://motionvid.ai/templates/magnifying-glass-text-animation-3Ga1lii0VlQ0fFcX9Bse) | Titles & text | Off-white; the word "FOCUS" blurred except inside a magnifier | Magnifier circle travels left to right revealing sharp letters; final frame fully sharp | Heavy sans · black on off-white, black magnifier ring | 4.0 s | Emphasis on one word · educational, commentary | `kt-05 magnifier-focus` — graphics layer, sharp layer masked by a moving circle (E) |
| [Stretch Text](https://motionvid.ai/templates/stretch-text-animation-gdy0uC146o3NtaBvOMjC) | Titles & text | Black; three stacked condensed words, middle word lime | Words stretch vertically and squash in rhythm; letters momentarily distorted | Ultra-condensed uppercase · white/lime on black | 4.0 s | Rhythmic hooks · fitness, gaming | `kt-06 stretch-type` — ASS `\fscy` keyframes per word (E) |
| [Gravity Quote](https://motionvid.ai/templates/gravity-text-quote-animation-4QxHzN9RloBIuRIHDyns) | Titles & text | Dark; serif quote with gold quotation mark | At ~2.5 s the word "curious" falls out of the line, lands below in gold | Serif · cream on charcoal, gold accent | 4.0 s | Literary quotes · storytelling | `kt-07 gravity-quote` — graphics layer, per-word drop with bounce (E) |
| [Scattered Letters](https://motionvid.ai/templates/scattered-letters-text-animation-Smg2J21oNGjAEcokK4lB) | Titles & text | Cream; sentence "Every piece falls into place" | Letters tumble in from random positions, settle into words; "place" turns orange with underline | Bold sans · dark on cream, orange accent | 4.0 s | Reveal statements · intro, educational | `kt-08 scattered-letters` — graphics layer, per-letter interpolation (E) |
| [Split-Flap Departure Board](https://motionvid.ai/templates/split-flap-departure-board-h6Uwj0kjvnUY7fvQiU6x) | Titles & text | Dark board; rows of flap tiles with city names and status colours | Tiles flip through characters to their target; status tiles turn green/yellow/red | Monospace flap font · black tiles, white text, status colours | 4.1 s | Schedules, lists · tech, news, travel | `kt-09 split-flap` — graphics layer, two-half flap rotation per character (E); `tr-04 flap-flip` (X) |
| [Pixel Type](https://motionvid.ai/templates/pixel-8-bit-text-animation-9mHCEBc2cP58N6WbGjDn) | Titles & text | Dark; pink pixel "HELLO 2026" with "PRESS START" | Pixel letters assemble with sparkle pixels; subtle flicker | Pixel bitmap font · pink/white on dark | 4.0 s | Retro/gaming · gaming | `kt-10 pixel-type` (X) |
| [Retro Error Popups](https://motionvid.ai/templates/retro-windows-error-popups-LEexO6eXkyL38ricjo8i) | App & UI | Teal desktop; cascading grey dialog windows with warning icon | Windows fan out in a stack with slight offsets; hold | Retro system UI · grey/teal | 4.0 s | Tech jokes · gaming, tech | `kt-10`, `gm-07 pixel-score` (X) |

## 4. Dynamic caption references

MotionVid has **one true caption template**. The other references show text-highlight techniques
that our caption templates adapt.

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Word by Word Captions](https://motionvid.ai/templates/word-by-word-captions-vRJYjvGRd2673fVx89Mz) | Instagram & TikTok (vertical) | Black; a sentence "in three seconds so your first line has to hit hard" | Words appear one at a time left to right; words change colour (green, orange) as emphasis | Medium sans · white, green and orange on black · no box | 4.0 s | Captions · all talking content | `dc-01 highlight-captions` (T), `dc-04 word-pop-captions` (T) — ASS per-word events from word timestamps |
| [Word Box Highlights](https://motionvid.ai/templates/text-highlight-animation-S8X8wqFBII0NgmFaijKb) | Titles & text | Blurred cafe footage; bold uppercase caption in three lines | Key words receive a solid blue box one after another (SMALL TEAMS, FASTER, ONE PROBLEM) | Bold uppercase sans · white text, blue boxes | 4.0 s | Keyword emphasis · commentary, fitness | `dc-02 boxed-keyword-captions` (T) — ASS `\p` drawing behind text (A) |
| [Typing Text with Highlight](https://motionvid.ai/templates/typing-text-highlight-animation-DuLe0bpsDH48XpdHVU6a) | Titles & text | White; one sentence "Let's choose a style" typed | Characters type at steady speed; final word gets a blue pill when complete | Regular sans · dark text, blue pill | 4.0 s | Tutorial intros · tech | `dc-03 typed-highlight-captions` (E) — ASS reveal by character timing (A) |
| [Typewriter Page](https://motionvid.ai/templates/typewriter-text-animation-bGv5rgv6FG719lNEs56N) | Titles & text | Mint typewriter on dark; paper sheet with typed text | Text types on the paper, then scales to fill the frame | Monospace · dark on cream | 4.0 s | Nostalgic intros · storytelling | `dc-03` (shared) (E) |
| [Chapter List Highlight](https://motionvid.ai/templates/table-of-contents-chapter-list-MdP7K7h4INWSgqFDst5I) | Titles & text | Cream; five chapter lines in a column | Each line in turn turns dark and gets a yellow marker highlight | Small serif · dark on cream, yellow marker | 4.0 s | Chapter lists · documentary, educational | `dc-05 marker-captions`, `dc-08 caption-stack`, `st-01 chapter-list` (E) |
| [Tweet Highlighter](https://motionvid.ai/templates/tweet-highlight-animation-msera9AjlZwe1NuIvLWX) | Instagram & TikTok | Light UI; a social post with long text | Yellow marker sweeps across two lines of the post | UI sans · dark on white, yellow highlight | 7.3 s | Quote emphasis · commentary | `dc-05 marker-captions` (E) |
| [Vox Style Newspaper Article](https://motionvid.ai/templates/vintage-newspaper-headline-animation-d41FDwk5WzelksZrUL6Y) | News | Newspaper "The Evening Chronicle"; zoom on headline | Camera pushes into the article; "historic arms treaty" receives a yellow highlight | Newspaper serif · black on newsprint, yellow highlight | 4.0 s | News/documentary · history | `dc-05 marker-captions`, `st-07 clipping-zoom` (E) |
| [Circled Key Words](https://motionvid.ai/templates/quote-hand-drawn-circles-L9ezVNnktUbDrEIcvFBO) | Titles & text | Cream; serif quote paragraph | Hand-drawn circles and underlines in red and blue draw around phrases in turn | Serif · dark on cream, red/blue ink | 4.0 s | Evidence emphasis · educational | `dc-06 circled-keyword-captions` (E) — graphics layer stroke reveal (G) |
| [Documentary Highlight Text](https://motionvid.ai/templates/hand-drawn-circle-text-highlight-c28UkTBHjNd89F7McUlN) | Titles & text | Black; bold white "Changing the game forever." | Words pop in; blue scribble circle draws around "game" | Bold sans · white on black, blue ink | 4.0 s | Statement emphasis · documentary | `dc-06 circled-keyword-captions` (E) |
| [Marker Cross-Out](https://motionvid.ai/templates/cross-out-text-animation-aZ3AR36JPyBr016mM7ZQ) | Titles & text | Blurred kitchen footage; "Post every day" in white | Red X strokes cross out words one by one, then a green check appears | Medium sans · white, red X, green check | 3.0 s | Myth-busting · commentary, educational | `dc-07 crossout-replace-captions` (X) — ASS vector strokes (A) |
| [Who Gets Rich Off the Poor](https://motionvid.ai/templates/redacted-list-reveal-animation-Z2IWLuyMFXMITqG8GFgp) | Process & timelines | Cream; bold title and a numbered list with black bars | Black bars slide off list items in sequence to reveal names | Bold condensed · dark on cream, black bars | 4.0 s | Reveals · documentary, commentary | `dc-07` (shared), `st-06 reveal-list` (X) — graphics layer (G) |

## 5. Cinematic editing references

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Serif Chapter Title](https://motionvid.ai/templates/cinematic-title-animation-j64X0kd8w030wrw5sCe0) | Titles & text | Dark rippling water; letter-spaced "GENESIS" | Letters fade in with wide tracking, hold, slow fade | Thin serif, wide tracking · pale on dark teal · slow fade | 4.0 s | Chapter titles · cinematic, documentary | `ci-01 cinematic-intro`, `mi-01 centered-type` (E) — ASS fade + FFmpeg push-in (A+V) |
| [Aura Cinematic Brand Reveal](https://motionvid.ai/templates/minimal-logo-animation-qBPCBJv4FWqVC6QZH868) | Logo animations | Blue-grey gradient; "AURA" wordmark and tagline | Wordmark fades in, briefly enlarges, settles; tagline follows | Light sans, wide tracking · white on slate blue | 4.0 s | Cinematic intros · brand | `ci-01 cinematic-intro` (E) |
| [Chapter Ribbon](https://motionvid.ai/templates/chapter-title-card-animation-0FcT76ys6FiPNRh9lV0D) | Titles & text | Lavender background with blurred app icon; black horizontal band | Band extends from centre; "How Lumora Started" types on above it; "CHAPTER 1" label | Medium sans · black band, white text | 4.0 s | Chapter cards · educational, documentary | `ci-02 chapter-card` (E) — graphics layer (G) |
| [Gold Glass Lower Thirds](https://motionvid.ai/templates/gold-glass-lower-thirds-gPrCvooDcG584z4S2v7D) | Lower thirds | Black; small glass card with "Alex Morgan" and role | Card fades in bottom-left; a gold sheen sweeps across it | Serif · gold/white on dark glass | 4.0 s | Speaker titles · documentary | `ci-03 lower-third-cinematic` (E) — graphics layer with alpha card (G) |
| [Name Title](https://motionvid.ai/templates/name-lower-third-animation-XAhniob2pgM29avXEJd9) | Lower thirds | Navy; condensed uppercase "ALEX CARTER", red rule, subtitle | Title scales in slightly and settles | Condensed uppercase · white/red on navy | 4.0 s | Speaker titles · podcast | `ci-03`, `pc-01 speaker-lower-third` (E) |
| [Documentary Quote](https://motionvid.ai/templates/typewriter-effect-quote-jKkigFaQUjVEWNeCIi7M) | Titles & text | Dark; cream paper card | Card slides in; Thoreau quote types in typewriter style | Typewriter monospace · dark on cream | 4.0 s | Quotes · documentary | `ci-04 documentary-quote` (E) — graphics layer (G) |
| [Quote Strike Panel](https://motionvid.ai/templates/quote-text-animation-jrQF8owpYNrTJG8zp211) | Titles & text | White panel on the left over blurred footage | Panel slides in; bold uppercase quote types with red quote marks | Bold condensed uppercase · dark on white, red marks | 4.0 s | Quotes · commentary | `ci-04` (shared) (E) |
| [Newspaper Headline Reveal](https://motionvid.ai/templates/newspaper-headline-animation-FCOtpUATd8tFQASRujlr) | News | Newsprint; serif headline with source line | Headline appears; "Prosecute Comey and Clinton" gets a red highlight box; hairline rules | Newspaper serif · black/red on newsprint | 4.0 s | News statements · commentary, news | `ci-05 headline-reveal` (E) — graphics layer (G) |
| [News Headline Announcement](https://motionvid.ai/templates/news-headline-animation-ybXwfRHBl0Xr8qQCn4eN) | News | Cut-out photo over a blue circle; tweet-style headline with blue counter | Headline words appear in turn; counter number highlighted blue | Editorial serif/sans · blue/white | 4.0 s | News explainers · news | `ci-05` (shared) (E) |
| [Paper Strip Title](https://motionvid.ai/templates/torn-paper-text-title-4Usrm04jABDwQ7bWnD18) | Titles & text | Greyscale photo; white torn-paper strips with text | Strips appear word by word, last strip yellow | Sans · black on white paper, yellow accent | 4.0 s | Titles over footage · vlog, storytelling | `ci-06 paper-strip-title` (E), `tr-03 paper-tear` (X) — graphics layer (G) |
| [Glitch Text](https://motionvid.ai/templates/glitch-text-effect-3jpHTdjAMYBiVLvrw5cE) | Titles & text | Dark; "SIGNAL LOST" with status chips | Text glitches with RGB-split slices, cuts to black, returns as "BACK ONLINE" | Mono/condensed · white, cyan/red offsets | 4.0 s | Tech statements · tech, gaming | `ci-07 glitch-card`, `tr-05 glitch-cut` (X) — graphics layer slice offsets (G) |
| [Vlog Day Counter](https://motionvid.ai/templates/vlog-day-counter-title-card-OF7Tfa0trOsvyJarqjrl) | Charts & stats | Filmstrip border; "DAY 05" and handwritten sub-line | Counter appears; handwritten line draws under it | Heavy sans + script · white on film frame | 4.0 s | Vlog series · vlog, fitness | `ci-08 day-counter` (E) — graphics layer (G) |
| [Paper Cut-out Intro](https://motionvid.ai/templates/paper-cutout-photo-intro-LcXuFlFlJyR8xN3SZ5SX) | YouTube intros | White silhouette of a person becomes a photo cut-out with "THE FISHERMAN" | Silhouette fills with the cut-out; title appears beneath | Condensed uppercase · white/black | 4.0 s | Documentary character intro | Not planned (needs subject segmentation); see `KNOWN_ISSUES.md` later |

## 6. Documentary and storytelling references

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Arrow Timeline](https://motionvid.ai/templates/arrow-timeline-animation-M4ezUl5fZ5GS8I50YK3Z) | Process & timelines | Mountain photo; white chevrons "01…05" with labels | Chevrons extend right one at a time with labels | Small sans · white on photo | 4.0 s | Steps, timelines · educational, documentary | `st-04 timeline-marker`, `ed-01 numbered-steps` (E) — graphics layer (G) |
| [Map Spotlight](https://motionvid.ai/templates/country-map-highlight-animation-rOWjLWTFsLc3qJdWQXcf) | Maps | Satellite map; Italy | Country outline glows gold and fills; label "THE ITALY" with arrow | Sans label · gold glow on satellite | 4.0 s | Location emphasis · documentary, news | `st-03 map-spotlight` (E) — graphics layer with bundled public-domain borders (G) |
| [Location Pin](https://motionvid.ai/templates/location-pin-animation-p4HK89SoJcuutAjw60ns) | Maps | Street map; red pin and a white card "Harbor Arts Center" | Pin drops; card slides in with rating | UI sans · red pin, white card | 4.0 s | Places · travel, local business | `st-03 map-spotlight` (E) |
| [Country Highlight Map](https://motionvid.ai/templates/europe-map-country-highlight-GZCL0nvzCMNvd3ffdzmC) | Maps | Grey Europe; Spain, France, Italy coloured with labels | Countries fill in turn with name chips | Sans chips · orange/purple/green | 4.0 s | Comparisons by country · news | `st-03` (shared) (E) |
| [Frosted List Card](https://motionvid.ai/templates/to-do-list-animation-PAaDFUo9snLfMGGwVlTM) | Process & timelines | Blurred footage; frosted card "TO FIX" with three items | Card slides in; items appear one by one | Sans · white text on frosted glass | 4.0 s | Lists over footage · tutorial | `st-05 source-card`, `ed-03 checklist-card` (E) — graphics layer (G) |
| [Glass Side Panel](https://motionvid.ai/templates/glass-side-panel-text-box-4NyxtuscepWZcd1dYsRq) | Titles & text | Blurred footage; right-side frosted panel with uppercase text | Panel fades in; text appears | Uppercase sans · white on frosted glass | 4.0 s | Side notes · commentary | `st-05 source-card` (E) |
| [Marker Callouts](https://motionvid.ai/templates/newspaper-clipping-red-circle-callout-Ll6no8E0Xp1jlZjfu2Mw) | News | Newspaper clipping; red circles around two phrases | Circles draw around key phrases with small labels | Newspaper · red ink | 4.0 s | Evidence · news, documentary | `st-07 clipping-zoom` (E) — graphics layer (G) |
| [Breaking News Story](https://motionvid.ai/templates/breaking-news-article-card-BJ2Ot7tUd1Wrz3zvC6pc) | News | Newspaper "THE DAILY BRIEF"; headline and Earth photo | Page appears; headline lines reveal | Newspaper serif · black/white | 4.0 s | News openers · news | `st-07 clipping-zoom` (E) |
| [Contrast Arrow](https://motionvid.ai/templates/arrow-text-animation-gyGbb0b4eSPzU4sAMFnm) | Titles & text | Blurred room; "Busy work" and "Deep work" | Curved hand-drawn arrow draws from left label to right label | Medium sans · white, white arrow | 4.0 s | Before/after · educational, productivity | `st-08 contrast-arrow` (E) — graphics layer stroke reveal (G) |
| [Arrow Fan Checklist](https://motionvid.ai/templates/hand-drawn-arrow-animation-ZBqYy04CRHWhd133nBXe) | Process & timelines | Blurred footage; target icon on the left | Arrows fan out from the target to check icons appearing on the right | White hand-drawn arrows, green checks | 4.0 s | Mapping steps · tutorial | `st-08 contrast-arrow` (shared) (E) |

## 7. Gaming and esports

MotionVid has **no gaming or esports category**. The following elements were used as structural
references for the independent gaming designs.

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Notification Stack](https://motionvid.ai/templates/phone-notification-animation-jgIAV0LzYnBMX9Uo0FRz) | App & UI | Phone mockup; notifications stack up | Notifications slide in and stack, older ones shift up | UI sans · white cards | 4.0 s | Feed-style stacking · gaming | `gm-01 kill-feed` (E, independent) — graphics layer (G) |
| [Flight Progress Card](https://motionvid.ai/templates/flight-tracker-card-animation-A3O1JFL8DqiqohrJY41d) | App & UI | Dark card; route arc with plane icon and labels | Plane moves along the arc; times update | UI sans · gold on navy | 4.0 s | Status bars · esports | `gm-02 scoreboard-bar` (E, independent) — graphics layer (G) |
| [Ranked List Highlight](https://motionvid.ai/templates/ranking-video-Jugm2YvzBQ9pzIStqvIm) | Process & timelines | Red background; leaderboard rows with ranks and times | Rows appear; a teal highlight bar moves up to a row | Condensed uppercase · white/teal on red | 4.0 s | Rankings · esports | `gm-02`, `ed-06 top-list` (E) — graphics layer (G) |
| [Stat Card Count-Up](https://motionvid.ai/templates/stat-card-number-counter-2910Y2wrI00nF5GaaXS0) | Charts & stats | Dark card; big "$" then dollar amounts with "+43%" | Number counts up in steps; label changes | Heavy sans · white/lime on dark | 4.0 s | Statistics · gaming, business | `gm-03 stat-card`, `in-01 count-up-stat` (E) — graphics layer (G) |
| [Profile Stats Card](https://motionvid.ai/templates/follower-count-profile-card-LwrJ8kcLeDOzKAgvl8Ax) | Charts & stats | Social profile card; follower count and posts | Follower number counts up; "Following" state changes | UI sans · white/pink gradient | 4.0 s | Profile stats · social, gaming | `gm-03 stat-card` (E) |
| [Quiz Question Timer](https://motionvid.ai/templates/quiz-question-timer-xz0VIRodL42az7uzwQBs) | Process & timelines (vertical) | Dark quiz card with options and a timer ring | Options appear; timer ring drains; correct option turns green | UI sans · white/purple/green | 4.0 s | Timers · gaming, quiz | `gm-05 round-timer` (E) — graphics layer (G) |
| [Drop Countdown Sticker](https://motionvid.ai/templates/drop-countdown-sticker-pmdHSgr7GqSVIPjnlWOf) | Promo & ads (vertical) | Red card; "The Spring Drop" with flip-digit countdown | Digits flip down | Bold sans · white/black on red | 4.0 s | Countdowns · promo, gaming | `gm-05 round-timer` (shared) (E) |
| [Loading Progress Bar](https://motionvid.ai/templates/loading-progress-bar-animation-bgV2ZXAvCqhnjuOEtsVA) | App & UI | White card; progress bar with percentage | Bar fills 37→100 %; card becomes a check mark | UI sans · purple on white | 4.0 s | Progress · tutorial | `gm-06 meter-fill`, `pc-06 progress-bar` (E) — graphics layer (G) |
| [Premium Gauge Progress](https://motionvid.ai/templates/fundraising-goal-gauge-animation-qSw9jHPEQ3mKRMaDg3aC) | Charts & stats | Purple gauge on black with amount | Gauge sweeps; amount counts to $200,000 | Heavy sans · purple/white | 4.0 s | Goals · gaming, fundraising | `gm-06 meter-fill` (E) |
| [Versus Sticker Lists](https://motionvid.ai/templates/this-vs-that-comparison-tiba4e6t9yoV0NXnxpps) | Process & timelines | Blurred footage; sticker labels "Wasters ✗" and "Savers ✓" with items | Items appear under each sticker alternately | Sticker sans · white labels, red X, green check | 4.0 s | Comparisons · educational | `gm-08 versus-card`, `ed-04 versus-lists` (E) — graphics layer (G) |
| [Butterfly Compare Bars](https://motionvid.ai/templates/butterfly-chart-animation-iPQYgQBFMllFmDonB49Q) | Charts & stats | White; two-sided horizontal bars orange/blue | Bars grow from the centre outward | Sans · orange/blue on white | 4.0 s | Two-way comparisons · business | `gm-08 versus-card`, `ed-04`, `in-02 bar-chart` (E) — graphics layer (G) |

## 8. Podcast and talking-head references

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Simple Profile Lower Thirds](https://motionvid.ai/templates/simple-profile-lower-thirds-OLVkHyvce1dUdajDdwkG) | Lower thirds | White pill with avatar, name and role | Pill expands from the avatar; name and role appear | UI sans · dark on white | 4.0 s | Speaker titles · interview | `pc-01 speaker-lower-third` (E) — graphics layer (G) |
| [Simple Handle Lower Thirds](https://motionvid.ai/templates/simple-handle-lower-thirds-udmRpYi0gSbTjvwj4lH4) | Lower thirds | White pill with handle and coloured chip | Pill grows; chip appears | UI sans · white, pink chip | 4.0 s | Speaker handles · social | `pc-02 handle-pill` (E) — graphics layer (G) |
| [Glass Follow Pill](https://motionvid.ai/templates/instagram-lower-third-cOhZSmVN95U8klY02L97) | Lower thirds | Blurred footage; glass pill with icon, handle and Follow button | Pill widens; handle and button appear | UI sans · white on glass, pink accent | 4.0 s | Follow prompts · social | `pc-02 handle-pill` (E) |
| [Audio Visualizer](https://motionvid.ai/templates/audio-visualizer-template-gherPTXXon2ahA2k3Upy) | Instagram & TikTok | Dark; rows of pink/violet bars under "Midnight Drive" | Bars animate in waves; player line moves | UI sans · pink/violet on black | 4.1 s | Audio clips · podcast, music | `pc-03 audiogram` (E) — graphics layer driven by measured audio levels (G) |
| [Podcast Clip Audiogram](https://motionvid.ai/templates/podcast-clip-audiogram-cuLNoWVPBfAwRLyJH9WU) | Instagram & TikTok (vertical) | Vertical podcast card with cover and caption lines | Caption lines change in turn under the cover | Bold sans · red/cream card | 4.0 s | Podcast clips · podcast | `pc-03 audiogram`, `dc-01` (E) |
| [Modern Quote Card](https://motionvid.ai/templates/testimonial-video-B0sLzKrMogXvX7N4Urzc) | Promo & ads | Dark; white card with quote, avatar and stars | Quote types; avatar row and stars appear | Sans · dark on white, gold stars | 4.0 s | Quotes · testimonial, podcast | `pc-04 quote-card` (E) — graphics layer (G) |
| Workflow "Talking-head reel, edited like a fitness creator" | Landing page | Presenter cut-out with numbered call-outs and boxed keywords | (still only) | Bold sans · yellow highlights | n/a | Talking-head edits | `pc-05 punch-in-caption` (T) — FFmpeg punch-in + ASS (V+A) |

## 9. Educational and explainer references

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Premium Process Diagram](https://motionvid.ai/templates/how-it-works-steps-animation-ci74tv1CN4HmkUHGkDOI) | Process & timelines | Cream; four numbered circles on a line with labels | Nodes appear left to right; active node turns orange | Small sans · dark/orange on cream | 4.0 s | How-it-works · tutorial | `ed-01 numbered-steps` (E) — graphics layer (G) |
| [Step by Step Circle Process](https://motionvid.ai/templates/circular-process-cycle-animation-rzUed2lGnmBo3DFvNtL3) | Process & timelines | Dark; arc with numbered nodes | Nodes light in orange along the arc; labels appear | Sans · orange on black | 4.0 s | Cycles, loops · educational | `ed-01 numbered-steps` (shared) (E) |
| [Definition Card](https://motionvid.ai/templates/dictionary-definition-animation-S74OsP1jWLKUI5Q0QiNE) | Titles & text | White; dictionary entry "churn /noun/" | Term types; definition appears with yellow highlight | Serif term + sans · black, yellow highlight | 4.0 s | Definitions · educational | `ed-02 definition-card` (E) — graphics layer (G) |
| [Notes Checklist](https://motionvid.ai/templates/checklist-to-do-animation-LJOWYssC7uqicVajzlK4) | Process & timelines | Paper card "Launch prep" with four items | Items get checked and struck through in turn; last one circled in red | UI sans · dark on paper, red circle | 4.0 s | Steps · tutorial | `ed-03 checklist-card` (E) — graphics layer (G) |
| [Sticky Notes](https://motionvid.ai/templates/sticky-notes-animation-rq5QTnF3nQ1lKGrLZUO5) | Process & timelines | Pastel sticky notes around a yellow "BRAINSTORM" note | Notes scatter in; centre note enlarges | Handwriting-style · pastel palette | 4.1 s | Brainstorm · educational | `ed-05 sticky-notes` (X) — graphics layer (G) |
| [Top 5 Countdown List](https://motionvid.ai/templates/top-5-countdown-list-u3xZ7e0JPVDUnoNkPTuY) | Process & timelines | Cream; "Top 5 places to visit" with numbered rows | Red highlight bar moves down the rows in turn | Sans · dark on cream, red bar | 4.0 s | Listicles · travel, tips | `ed-06 top-list` (E) — graphics layer (G) |
| [Quick Tips List](https://motionvid.ai/templates/quick-tips-list-1I11TOLgL2HO4JVP2Yac) | Process & timelines (vertical) | Vertical cards with tip titles and buttons | Cards slide up one by one | UI sans · dark on light cards | 4.0 s | Tips · social, educational | `ed-06 top-list`, `sm-06 panel-reveal` (E) |

## 10. Social media references

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Hook Title Card](https://motionvid.ai/templates/hook-title-card-Wlp3f81s0Z7QvpZWg0iz) | Instagram & TikTok (vertical) | Vertical; "You're doing videos the slow way" with yellow highlight and CTA | Line appears; "slow way" highlighted; CTA button pops | Bold sans · white, yellow highlight, red button | 4.0 s | Hooks · all short-form | `sm-01 hook-title` (T) — ASS highlight (A) |
| [Subscribe Bar Click](https://motionvid.ai/templates/like-and-subscribe-animation-afMlXx591f2JywaFx5Qn) | Instagram & TikTok | Blurred footage; like, Subscribe and bell buttons | Bar slides up; Subscribe depresses and turns pink; bell rings | UI sans · white/pink | 4.0 s | Subscribe prompts · YouTube | `sm-02 subscribe-cta` (E) — graphics layer (G) |
| [Link in Bio End Card](https://motionvid.ai/templates/link-in-bio-end-card-XeQNZrTxSSi1sdmy4cKo) | YouTube intros (vertical) | Vertical profile card with two buttons | Card appears; buttons pop in | UI sans · white, coloured buttons | 4.0 s | End cards · social | `sm-02 subscribe-cta` (shared) (E) |
| [Comment Reply Bubble](https://motionvid.ai/templates/comment-reply-bubble-9WWhll0CiphzTX8j3RdD) | Instagram & TikTok (vertical) | Vertical; comment bubbles stacking on dark | Comment appears; replies stack beneath | UI sans · white bubbles | 4.0 s | Comment replies · commentary | `sm-03 comment-reply` (E) — graphics layer (G) |
| [Chat Message Reveal](https://motionvid.ai/templates/chat-bubble-animation-Bs1hihyYnVATgDiGEuKA) | Instagram & TikTok | Blurred footage; message bubble types out | Bubble grows as text types; reaction chip appears | UI sans · white bubble, blue chip | 4.0 s | Chat stories · storytelling | `sm-03 comment-reply` (shared) (E) |
| [Story Poll Sticker](https://motionvid.ai/templates/story-poll-sticker-edUhALSOXc2yZnYZKTFK) | Instagram & TikTok (vertical) | Vertical poll with two options and percentages | Percentages change; leading option fills | UI sans · purple/white | 4.0 s | Polls · social | `sm-04 poll-sticker` (E) — graphics layer (G) |
| [3D Milestone Card](https://motionvid.ai/templates/subscriber-count-milestone-Zal1zlp1lj2O6rLQlH1Y) | Instagram & TikTok | Purple; tilted card with count | Count rises to 1,000,000; card flashes gold | Heavy sans · white on violet, gold flash | 4.0 s | Milestones · creator | `sm-05 milestone-counter` (E) — graphics layer (G) |
| [Heart Like Burst](https://motionvid.ai/templates/like-button-animation-9LfWoGjacvgSC7jFJL0y) | Instagram & TikTok | Dark; heart with "12,481" | Counter increments with a burst ring | Heavy sans · white/pink | 4.0 s | Like counters · social | `sm-05 milestone-counter` (shared) (E) |
| [Story Frames](https://motionvid.ai/templates/instagram-story-mockup-mAa4eGb0VUmlEtPsJ8wN) | Instagram & TikTok | Dark; title "A week in the studio" with phone story panels | Panels cycle on the phone; thumbnails appear | Bold sans · white | 4.1 s | Story round-ups · social | `sm-06 panel-reveal` (T) — graphics layer (G) |
| [Phone Carousel](https://motionvid.ai/templates/3d-phone-mockup-animation-sc2mU7vxJIpONrFEbDrd) | App & UI | Three tilted phones with app screens | Phones slide in a carousel | UI sans · purple/white | 4.0 s | App screens · tech | `sm-06 panel-reveal` (shared) (T) |

## 11. Infographic references

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Big Stat Story](https://motionvid.ai/templates/big-stat-story-n9DcxVfeeGLivzAl83Os) | Charts & stats (vertical) | Vertical purple frame; "73%" with ring | Ring fills; number counts; caption below | Heavy sans · white/lime on purple | 4.0 s | One big number · business | `in-01 count-up-stat` (E) — graphics layer (G) |
| [Documentary Bar Chart](https://motionvid.ai/templates/horizontal-bar-chart-animation-YQ1fasc3ClN4hD4gBsdl) | Charts & stats | Cream; brown horizontal bars with percentages | Bars grow in turn; key bar circled by hand | Serif title, sans labels · brown on cream | 4.0 s | Ranked data · documentary | `in-02 bar-chart` (E) — graphics layer (G) |
| [Documentary Data Rings](https://motionvid.ai/templates/circular-progress-comparison-3lZreZUZtCXTmvMAYejo) | Charts & stats | Black; two rings with percentages | Rings sweep while numbers count up | Light sans · white on black | 4.0 s | Shares, comparisons · documentary | `in-03 ring-progress` (E) — graphics layer (G) |
| [Pie Chart Marketing Spend](https://motionvid.ai/templates/donut-pie-chart-animation-36Xx6vWZC9HLoSYDI6YL) | Charts & stats | White; donut with segments and legend | Donut sweeps; legend percentages fill | Sans · blue/black on white | 4.0 s | Budgets, shares · business | `in-03 ring-progress` (shared) (E) |
| [Documentary Line Chart](https://motionvid.ai/templates/documentary-area-chart-animation-wkcIhV4lOcRcjbZERCnF) | Charts & stats | Cream paper; area chart with serif title | Area draws left to right; annotation card appears at peak | Serif · terracotta on cream | 4.0 s | Trends over time · documentary | `in-04 line-chart` (E) — graphics layer (G) |
| [Premium Line Chart](https://motionvid.ai/templates/revenue-line-chart-animation-NVWEbfNQKb77o9mLTLH5) | Charts & stats | Dark; pink gradient line with big amount | Line draws with glowing head; amount counts | Heavy sans · pink on black | 4.0 s | Revenue trends · business | `in-04 line-chart` (shared) (E) |

## 12. Minimalist references

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Simple Centered Lower Thirds](https://motionvid.ai/templates/simple-centered-lower-thirds-FOhBpPd5jLm8GxzT0H3U) | Lower thirds | Name centred between two hairlines | Name fades in; hairlines extend | Serif · white on black | 4.0 s | Speaker titles · cinematic | `mi-01 centered-type` (E) — ASS (A) |
| [Simple Line Lower Thirds](https://motionvid.ai/templates/simple-line-lower-thirds-9fjd9XegI61zKjJcZFs2) | Lower thirds | Vertical line, name, role | Line grows; name and role fade in | Sans · white | 4.0 s | Speaker titles · interview | `mi-02 line-lower-third` (E) — ASS (A) |
| [Documentary Highlight](https://motionvid.ai/templates/elegant-serif-text-animation-J8QqW6BXn3CTfQfi409o) | Titles & text | Terracotta; serif "Great ideas start with one simple question" | Words appear in turn; "simple" italicised | Serif · dark on terracotta | 4.0 s | Editorial statements · documentary | `mi-03 paper-quote` (E) — graphics layer (G) |
| [Editorial Science Intro](https://motionvid.ai/templates/editorial-chapter-title-card-S6eQ0IxwxF9nopFW6Sy4) | Titles & text | Cream; "The Science of Fasting" with chapter number, bullets and photo | Title reveals; bullets appear; photo slides in | Serif title, sans bullets · red number, yellow highlight | 4.0 s | Lesson openers · educational | `mi-03 paper-quote`, `ci-02 chapter-card` (E) |

## 13. Experimental references

| MotionVid name → URL | Cat. | Visual description | Animation sequence observed | Type · colour | Timing | Best use · content | Our implementation |
|---|---|---|---|---|---|---|---|
| [Neon Sign](https://motionvid.ai/templates/neon-sign-animation-a2Rxi8650k7NcPngpVFu) | Titles & text | Dark brick wall; pink neon "LATE SHOW" in a cyan border, script "welcome to the" | Letters flicker on one by one; border hums | Neon tube + script · pink/cyan on dark | 4.0 s | Night-life, entertainment titles | `ex-01 neon-sign` (X) — graphics layer glow (G) |
| [Morphing Blob Title](https://motionvid.ai/templates/morphing-blob-text-animation-gObreFrtULWvA8yXrBP2) | Titles & text | Dark; violet/orange gradient blobs behind "Big ideas" | Blobs morph and drift; title cross-fades to "Take shape" | Rounded sans · white on violet/orange | 4.0 s | Soft tech titles · lifestyle | `ex-02 blob-title` (X) — graphics layer (G) |
| [Spinning Text Cylinder](https://motionvid.ai/templates/3d-spinning-text-animation-5QupmuiwRGYfOuLHemrh) | Titles & text | Blue; text wrapped on a rotating cylinder | Cylinder spins and flattens into a title | Condensed sans · white on blue | 4.0 s | Dynamic intros · entertainment | `ex-03 text-cylinder` (X) — graphics layer (G) |

## 14. Transition-related observations

MotionVid's previews are self-contained elements on their own backgrounds; they do **not**
demonstrate shot-to-shot transitions. Transition behaviour in the tables therefore reads "no
transition (self-contained)" or "fade/push within the element". The eight transitions in
`TEMPLATE_MAP.md` are independent implementations of standard editing techniques, with visual
style borrowed from the elements cited (paper texture, split-flap, glitch, light streak).

## 15. Copyright and independent implementation

- MotionVid is used **only as a visual reference**. No project files, paid templates, source code,
  fonts, music, logos, watermarked material or preview videos are included in this skill.
- Every implementation is an original rendering built with FFmpeg, libass and Pillow from the
  technique description above. None is an official MotionVid template, and none will be described
  as one.
- The downloaded preview videos and the derived contact sheets were kept in a temporary directory
  for research only and are **not** part of the skill or its deliverables.
- Access restrictions were respected: no account, no API or JSON endpoints, no paywall bypass.

## 16. Limitations of this research

1. Animation sequences come from six sampled frames per 4-second preview; easing curves and exact
   durations are estimates.
2. The Countdowns category (9 templates) was not captured; its templates may add useful timer
   references for `gm-05 round-timer`.
3. 129 AI-video previews and 34 sitemap-only URLs were not inspected.
4. Individual template pages were not opened; all data came from the category pages' embedded
   card data (title, URL, poster, preview MP4).
5. Template descriptions in MotionVid's own words were not available for most templates; the
   "visual description" column is the researcher's observation.

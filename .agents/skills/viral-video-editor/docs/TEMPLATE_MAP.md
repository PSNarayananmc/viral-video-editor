# Initial 80-Template Category Map (Phase 1 design)

Status: **proposed, awaiting approval.** Research date: 2026-12-28.
Nothing in this file is implemented yet; every row becomes a template only in Phase 2 (first three) and Phase 3 (the rest).

Each template will be one JSON file in `templates/<category>/<nn>-<name>.json` **plus a
working renderer**. A JSON file without a renderer that produces visibly different frames
does not count as a template (see `PLAN.md`, section "Definition of done for a template").

## Legend

| Code | Meaning |
|---|---|
| **T** | Currently trending: at least two independent public sources dated within 30 days of 2026-12-28 (see `RESEARCH.md`) |
| **E** | Evergreen professional technique (documented for years, still standard practice) |
| **X** | Experimental / stylistic; use sparingly and only when the brief suits it |
| **A** | Rendered as an ASS subtitle layer through libass (text, karaoke timing, `\t`/`\fad`/`\move`/`\clip`) |
| **G** | Rendered as a procedural transparent RGBA graphics layer (Pillow) composited by FFmpeg |
| **V** | FFmpeg video-level treatment (punch-in, reframing, speed, blur, transition) |

"MotionVid reference" names are **exact titles** from the public catalogue; URLs are in
`research/motionvid_catalog.json` (key: title). "Independent" means no MotionVid template was
found for that technique and it was derived from the studied design patterns or other sources.

Distribution required by the brief: 10 / 10 / 8 / 8 / 8 / 8 / 6 / 6 / 6 / 4 / 3 / 3 = **80**.

## Kinetic typography (10) — `templates/kinetic-typography/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| kt-01 | word-impact | One word per beat punches in at full width with a short overshoot, previous word exits by scale | Kinetic Quote; Stat Pop | E | A | All short-form hooks |
| kt-02 | blur-word-wheel | Vertical word carousel; off-focus words blurred and dim, active word sharp and centred | Blur Word Wheel | E | G | Talking head, educational |
| kt-03 | marquee-rows | Rows of scrolling words; one row stops and enlarges its key word in the accent colour | Marquee Word Rows | E | G | Tech, entertainment |
| kt-04 | gradient-text-reveal | Sentence revealed word by word in a two-colour gradient fill on dark | Cinematic Gradient Text Reveal | E | G | Cinematic, documentary |
| kt-05 | magnifier-focus | A magnifier circle travels across a blurred line, revealing sharp text, then the whole line sharpens | Magnifying Glass Focus | E | G | Educational, commentary |
| kt-06 | stretch-type | Condensed uppercase words stretch vertically per syllable in time with speech | Stretch Text | E | A | Fitness, gaming, hooks |
| kt-07 | gravity-quote | Words fall into place from above; the emphasis word drops out and lands in the accent colour | Gravity Quote | E | G | Storytelling, podcast |
| kt-08 | scattered-letters | Scattered letters tumble and assemble into a sentence; key word recolours | Scattered Letters | E | G | Educational, intro |
| kt-09 | split-flap | Airport split-flap tiles flip through characters to form each word | Split-Flap Departure Board | E | G | Tech, news, travel |
| kt-10 | pixel-type | 8-bit pixel font builds with sparkle pixels and a "press start" style sub-line | Pixel Type; Retro Error Popups | X | G | Gaming, retro |

## Dynamic captions (10) — `templates/dynamic-captions/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| dc-01 | highlight-captions | 2–4 words per caption chunk, spoken word highlighted with a single accent box, others white | Word by Word Captions; Word Box Highlights; Typing Text with Highlight | T | A | Talking head, podcast, educational |
| dc-02 | boxed-keyword-captions | Bold uppercase captions; key phrase gets a solid accent box that pops in when spoken | Word Box Highlights | T | A | Commentary, fitness |
| dc-03 | typed-highlight-captions | Captions typed out at speaking speed; the last word before a pause is highlighted | Typing Text with Highlight; Typewriter Page | E | A | Tutorial, tech |
| dc-04 | word-pop-captions | Each word pops (scale 0.8→1 with quick settle) exactly on its timestamp | Word by Word Captions (independent variation) | T | A | All short-form |
| dc-05 | marker-captions | Marker sweep draws under the key phrase while the rest of the caption stays plain | Chapter List Highlight; Tweet Highlighter; Vox Style Newspaper Article | E | A | Documentary, educational |
| dc-06 | circled-keyword-captions | Hand-drawn circle/underline is drawn around the key word in the caption | Circled Key Words; Documentary Highlight Text | E | G | Educational, commentary |
| dc-07 | crossout-replace-captions | A spoken "wrong" word is struck through with a red X and replaced above by the corrected word | Marker Cross-Out; Who Gets Rich Off the Poor | X | A | Educational, commentary |
| dc-08 | caption-stack | Last three caption lines stacked; the newest line is largest, older lines shrink and dim | Chapter List Highlight (independent variation) | E | A | Storytelling, podcast |
| dc-09 | sentiment-colour-captions | Word colour follows a per-word emphasis score (no emojis): calm white, important accent, emotional warm | Word by Word Captions (independent variation) | X | A | Storytelling, entertainment |
| dc-10 | bilingual-captions | Two-line captions: Hindi/Devanagari or Hinglish line over an English line, current word highlighted on both | Independent (no MotionVid reference found) | X | A | Hindi, Hinglish |

## Cinematic editing (8) — `templates/cinematic/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| ci-01 | cinematic-intro | Letter-spaced serif title fades in over a darkened, slightly pushed-in frame; subtitle line follows | Serif Chapter Title; Aura Cinematic Brand Reveal | E | A+V | Cinematic, documentary |
| ci-02 | chapter-card | Thin rule extends, chapter number and title type on, small caption below | Chapter Ribbon; Serif Chapter Title | E | G | Documentary, educational |
| ci-03 | lower-third-cinematic | Glass card lower third with a light sweep; name in serif, role in sans | Gold Glass Lower Thirds; Name Title | E | G | Podcast, documentary |
| ci-04 | documentary-quote | Cream paper card with a typewriter quote and attribution, slight paper shadow | Documentary Quote; Quote Strike Panel | E | G | Documentary, storytelling |
| ci-05 | headline-reveal | Serif headline on newsprint; key phrase receives a red highlight sweep; hairline rules | Newspaper Headline Reveal; News Headline Announcement | E | G | News, commentary |
| ci-06 | paper-strip-title | Torn paper strips with black text appear word by word over the footage; one accent strip | Paper Strip Title | E | G | Storytelling, vlog |
| ci-07 | glitch-card | Text card breaks up with RGB-split glitch, cuts to black, returns with a status chip | Glitch Text | X | G | Tech, gaming |
| ci-08 | day-counter | Filmstrip border, large "DAY 05" counter and handwritten-style sub-line | Vlog Day Counter | E | G | Vlog, fitness |

## Modern transitions (8) — `templates/transitions/`

MotionVid publishes elements, not transitions. These are derived from its element styles and from
standard editing practice; they are implemented without the `xfade` filter so they also work on
Ubuntu 20.04's FFmpeg 4.2.

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| tr-01 | accent-wipe | Accent-coloured band wipes across; outgoing and incoming shots slide with it | Independent (evergreen technique) | E | V+G | All |
| tr-02 | split-slide | Frame splits horizontally; panels slide out revealing the next shot | Independent (evergreen technique) | E | V+G | Tech, educational |
| tr-03 | paper-tear | Torn-paper edge sweeps across with a paper shadow | Paper Strip Title (independent variation) | X | G+V | Storytelling, vlog |
| tr-04 | flap-flip | Rows of split-flap tiles flip to reveal the next shot | Split-Flap Departure Board (independent variation) | X | G+V | News, gaming |
| tr-05 | glitch-cut | Short RGB-split and horizontal slice offsets bridging two shots | Glitch Text (independent variation) | X | G+V | Gaming, tech |
| tr-06 | zoom-through | Fast push into the outgoing shot, cut, pull back out of the next | Workflow "YouTube channel intro" (zoom-through exit) | E | V | All |
| tr-07 | whip-pan | Horizontal motion blur wipe in the cut direction | Independent (evergreen technique) | E | V | Vlog, fitness |
| tr-08 | light-streak | A light streak crosses the frame and flashes into the next shot | Logo Streak Reveal | E | G+V | Cinematic, intro |

## Documentary and storytelling (8) — `templates/storytelling/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| st-01 | chapter-list | Vertical chapter list; each line is marker-highlighted as it is reached | Chapter List Highlight | E | A+G | Documentary, educational |
| st-02 | year-title | Large year or number with a short caption, used as a story turning point | Workflow "Documentary chapter"; Big Stat Story | E | A | Documentary, history |
| st-03 | map-spotlight | Region highlighted with a glowing outline and a location pin with label | Map Spotlight; Location Pin; Country Highlight Map | E | G | Documentary, news |
| st-04 | timeline-marker | Horizontal timeline; marker advances to each dated event with a label | Arrow Timeline | E | G | Documentary, educational |
| st-05 | source-card | Frosted card citing the source of a claim, lower third position | Frosted List Card; Glass Side Panel | E | G | Documentary, educational |
| st-06 | reveal-list | Numbered list where items are hidden by black bars that slide away in turn | Who Gets Rich Off the Poor | X | G | Documentary, commentary |
| st-07 | clipping-zoom | Newspaper clipping pushes in while hand-drawn circles mark key phrases | Marker Callouts; Breaking News Story | E | G | News, documentary |
| st-08 | contrast-arrow | Two labels joined by a hand-drawn arrow that draws itself | Contrast Arrow; Arrow Fan Checklist | E | G | Educational, commentary |

## Gaming and esports (8) — `templates/gaming/`

MotionVid has no gaming category. These are independent designs built from its UI/status
elements and standard broadcast-HUD conventions.

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| gm-01 | kill-feed | HUD-style entry slides in from the right and stacks, fading after a few seconds | Notification Stack (structural reference) | E | G | Gaming |
| gm-02 | scoreboard-bar | Top bar with team names and scores that update at marked moments | Flight Progress Card; Ranked List Highlight | E | G | Esports |
| gm-03 | stat-card | Player statistic card with count-up numbers | Stat Card Count-Up; Profile Stats Card | E | G | Gaming, esports |
| gm-04 | moment-zoom | Punch-in on the action with a ring highlight and a short label | Magnifying Glass Focus (focus idea); Stat Pop | E | V+G | Gaming highlights |
| gm-05 | round-timer | Countdown ring with numeric timer | Quiz Question Timer; Drop Countdown Sticker | E | G | Esports, gaming |
| gm-06 | meter-fill | Horizontal meter fills in steps with a level label | Loading Progress Bar; Premium Gauge Progress | E | G | Gaming |
| gm-07 | pixel-score | Retro pixel score pop with scanline backdrop | Pixel Type; Retro Error Popups | X | G | Retro gaming |
| gm-08 | versus-card | Split screen with two names sliding in and a centre "VS" badge | Versus Sticker Lists; Butterfly Compare Bars | E | G+V | Esports, gaming |

## Podcast and talking head (6) — `templates/podcast/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| pc-01 | speaker-lower-third | Avatar, name and role slide in as a clean card, stay 4 s, fade | Simple Profile Lower Thirds; Name Title | E | G | Podcast, interview |
| pc-02 | handle-pill | Glass pill with the speaker's handle and a follow chip | Glass Follow Pill; Simple Handle Lower Thirds | E | G | Social, podcast |
| pc-03 | audiogram | Waveform bars driven by the real audio level under a quote line | Audio Visualizer; Podcast Clip Audiogram | E | G | Podcast clips |
| pc-04 | quote-card | Quote card with large quotation mark and attribution appears beside the speaker | Modern Quote Card | E | G | Podcast, talking head |
| pc-05 | punch-in-caption | Punch-in zoom on key phrases with boxed-keyword captions | Workflow "Talking-head reel, edited like a fitness creator" | T | V+A | Talking head, fitness |
| pc-06 | progress-bar | Thin progress bar with chapter ticks along the top edge | Loading Progress Bar (structural reference) | E | G | Podcast, educational |

## Educational and explainer (6) — `templates/educational/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| ed-01 | numbered-steps | Numbered nodes appear along a line; the active node enlarges and is recoloured | Premium Process Diagram; Step by Step Circle Process | E | G | Tutorial, explainer |
| ed-02 | definition-card | Dictionary-style card types a term, part of speech and a highlighted definition | Definition Card | E | G | Educational |
| ed-03 | checklist-card | Card with items ticked and struck through as the speaker reaches them | Notes Checklist; Frosted List Card | E | G | Tutorial, productivity |
| ed-04 | versus-lists | Two sticker-labelled columns; items appear alternately with ticks and crosses | Versus Sticker Lists; Butterfly Compare Bars | E | G | Comparison, tech |
| ed-05 | sticky-notes | Pastel notes scatter, then gather around one central accent note | Sticky Notes | X | G | Brainstorm, educational |
| ed-06 | top-list | Numbered list where a highlight bar moves to each entry in turn | Top 5 Countdown List; Quick Tips List | E | G | Listicles, tips |

## Social media and viral layouts (6) — `templates/social-media/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| sm-01 | hook-title | Vertical title card: short hook line with one highlighted phrase over the first frame | Hook Title Card | T | A | All short-form |
| sm-02 | subscribe-cta | Subscribe bar and bell icon animate; the button depresses and changes colour | Subscribe Bar Click; Link in Bio End Card | E | G | YouTube |
| sm-03 | comment-reply | Comment bubble appears, then the reply bubble pops in beneath | Comment Reply Bubble; Chat Message Reveal | E | G | Commentary, social |
| sm-04 | poll-sticker | Poll with two options and animated percentage bars | Story Poll Sticker; Quiz Question Timer | E | G | Social |
| sm-05 | milestone-counter | Card with a count-up to a round number and a confetti-free accent flash | 3D Milestone Card; Heart Like Burst | E | G | Social, creator |
| sm-06 | panel-reveal | Photo panels slide in one by one like a carousel delivered as a reel | Story Frames; Phone Carousel | T | G | Social, listicles |

## Infographics and data visualization (4) — `templates/infographics/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| in-01 | count-up-stat | Large number counts up with a unit and a caption | Stat Card Count-Up; Big Stat Story; Stat Pop | E | G | All |
| in-02 | bar-chart | Horizontal bars grow with labels and percentages | Documentary Bar Chart; Butterfly Compare Bars | E | G | Documentary, business |
| in-03 | ring-progress | Ring or donut sweeps to a percentage with a centre label | Documentary Data Rings; Pie Chart Marketing Spend | E | G | Business, educational |
| in-04 | line-chart | Line draws left to right with an annotation at the peak | Documentary Line Chart; Premium Line Chart | E | G | Finance, documentary |

## Minimalist and aesthetic (3) — `templates/minimalist/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| mi-01 | centered-type | Centred type with hairline rules above and below, slow fade | Simple Centered Lower Thirds; Serif Chapter Title | E | A | Cinematic, aesthetic |
| mi-02 | line-lower-third | Thin vertical line, name and role; no box | Simple Line Lower Thirds | E | A | Interview, documentary |
| mi-03 | paper-quote | Cream paper texture with a serif quote; one italic word emphasised | Documentary Highlight; Editorial Science Intro | E | G | Storytelling, educational |

## Experimental motion graphics (3) — `templates/experimental/`

| ID | Working name | Visibly distinct result | MotionVid reference | Class | Layers | Niches |
|---|---|---|---|---|---|---|
| ex-01 | neon-sign | Neon tube letters flicker on with a soft glow, dark brick backdrop | Neon Sign | X | G | Entertainment, night-life |
| ex-02 | blob-title | Soft gradient blobs morph behind a sans title | Morphing Blob Title | X | G | Tech, lifestyle |
| ex-03 | text-cylinder | Words wrap around a rotating cylinder and settle into a flat title | Spinning Text Cylinder | X | G | Intro, entertainment |

## Three templates proposed for the Phase 2 prototype

| # | Template | Why |
|---|---|---|
| 1 | `kt-01 word-impact` (kinetic typography) | Exercises ASS text timing, scale easing and the graphics layer with the simplest motion; directly comparable to the inspected "Kinetic Quote" reference |
| 2 | `ci-02 chapter-card` (cinematic storytelling) | Exercises the procedural graphics layer (rules, paper/glass card, typing) over real footage |
| 3 | `dc-01 highlight-captions` (dynamic captions) | The most-used template in practice; exercises word timestamps → ASS karaoke timing and the face-safe placement logic |

## Rules applied to every template

- Maximum two font families per video; one primary accent colour per video (set in `config/settings.json`, overridable per edit plan).
- Captions never enter the detected face box or the platform-safe exclusion zones (top 12 %, bottom 18 %, right 12 % of a 9:16 frame).
- Each template has an editorial purpose field; the agent may not place a template where that purpose is not met.
- No emojis, no particles without purpose, no constant zoom, no neon gradients except in `ex-01`/`ex-02`.

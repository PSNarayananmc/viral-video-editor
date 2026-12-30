# Caption styles (dc-01) and caption grouping

`dc-01 Highlight Captions` is the word-timed caption template. It reads timed `words`
(`{w, start, end, emphasis?}`) — normally straight from the transcript — and renders them with
libass. Two things decide how it looks:

## 1. Grouping (`vve/captions.py`, rules adapted from ghost-editor, MIT)

When the design has `paginate: 1` (default) the words are grouped into caption lines by:

* at most `chunk_words` (3) words and `chunk_chars` (18) characters per group;
* always break after a sentence end (`. ! ? …`);
* break after a clause comma once the group has `soft_break_min` (6) characters;
* break at a pause longer than `chunk_pause` (0.6 s);
* never leave a short tail word ("a", "to", "the") alone at the end of a group;
* a group never outstays the next group's first word (no overlapping lines on screen).

If no word carries `emphasis` and `auto_keyword: 1`, **one keyword per group** is chosen with a
cheap importance score (`keyword_score`): long content words win, numbers and sentence-final words
get a bonus, stop words and 1–2 letter words never qualify, `kw_min` (6.5) is the threshold. The
keyword becomes the emphasised word of the group.

## 2. Look — `caption_style` in the content file

| `caption_style` | Look | Reference |
|---|---|---|
| `box` (default) | each word pops in on its own timestamp; the current word sits in a dark rounded box with a light border and turns yellow; keyword/emphasis words are green | MotionVid "Word by Word Captions" |
| `karaoke` | the whole group appears at once in white; a colour fill sweeps through each word exactly while it is spoken | ghost-editor "Karaoke fill" |
| `highlighter` | words fade up as spoken; the one keyword gets a slightly tilted marker swipe with dark ink letters on top | ghost-editor "Highlighter" |
| `neo-minimal` | small lowercase letter-spaced words (trailing punctuation stripped) fade up; the keyword is bold with a hairline underline | ghost-editor "Neo minimal" |
| `line-focus` | lyrics roll: the current line in full white, the next line dimmed below it, every new line slides up into place | ghost-editor "Line focus" |

Example:

```json
{ "template_id": "dc-01", "caption_style": "highlighter",
  "words": [ { "w": "Force", "start": 0.40, "end": 0.80 }, { "w": "equals", "start": 0.80, "end": 1.10 } ] }
```

Colours come from the design palette (`text_color`, `accent_color`, `emphasis_color`, `box_color`,
`box_border`, `ink_color`) and can be overridden per render with `colors: { "accent_color": "#38E1FF" }`.

## 3. Placement — face-aware and inside the platform safe zone

`scripts/plan --action build … --faces faces.json [--platform instagram|tiktok|shorts|all]` sets
`anchor_y` on every caption template's content (`vve/faces.py: caption_anchor`):

1. below the chin (face box bottom + 6 % of the height) when that is still in the lower half;
2. else above the head if the block fits under the top of the safe zone;
3. else as low as the platform safe zone allows — never over the eyes or mouth.

Safe zones (fractions of a 1080×1920 frame kept clear of platform UI): Instagram top 220 px /
bottom 420 px / right 130 px; TikTok 160/480/150; Shorts 140/380/140. Without face data the block
sits at the design's `anchor_y` (0.66). The plan's markdown shows the chosen zone per scene.

## 4. dc-12 Creator Kit Captions — the kit's own look (the default)

`dc-12` is the **default** caption template: the Creator Edit Kit's recipe (`docs/CREATOR_KIT.md`),
rendered per character in Pillow (not libass). Grouping is the same as §1 (max 3 words / 18
chars). On top of that:

- lowercase Inter Display Black; line-height .83; letter-spacing −.025em;
- **one accent word per group** — `emphasis: true`, `*stars*` in the transcript, or auto-picked
  (§1) — set in Instrument Serif Italic at 1.21 em;
- a group that starts with a number renders it as the kit's big numeral (1.62 em);
- ink is the kit's 4-stop shade `#FFFFFF→#F3F3F1→#DCDCD9→#CFCFCC` (dark variant
  `#09090A→#45454C`), with drop shadow `0 .03em .12em rgba(0,0,0,.32)`;
- each character slides in from its line's direction + fades + blurs 0.3 em → sharp as its word
  is spoken (28 frames to settle, 1.8 frames apart, gentle ease); exit is a soft blur-fade,
  line by line;
- a soft black gradient (bottom 900 px, alpha → .55) sits under the captions on footage;
- text stays inside the kit's safe area x 136–920, y 226–1460 of 1080×1920, scaled per aspect.

Content options: `variant light|dark`, `align left|center|right`, `pattern 1–7` (the Caption
Studio's line-motion patterns; default 2), `scrim true|false`, `anchor_y` (§3). Latin script
only — Devanagari raises a clear error; use dc-01 for Hindi.

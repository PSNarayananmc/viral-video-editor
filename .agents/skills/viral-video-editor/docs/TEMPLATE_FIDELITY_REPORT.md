# Template fidelity report — Phase 2 prototypes (2026-12-29)

Evidence: `download/phase2/comparison_<id>.jpg` (MotionVid public preview on top, our 16:9
render at the same timestamps below it, our default 9:16 render at the bottom), the MP4s in
`download/phase2/`, and the frame strips in `download/phase2/frames/`. Reference frames are for
evaluation only and are not part of the skill. Reference previews were measured on 2026-12-28
(1280×720, 30 fps, ~4 s).

No template is an exact match: the original fonts are unknown and not licensed to us, the
references are 16:9 while the default output is 9:16, and the references show pure graphics
while our templates overlay the user's footage.

---

## kt-01 Word Impact — reference: "Kinetic Quote" (+ "Stat Pop" for the rule)

| Aspect | Reference (measured) | Our render | Verdict |
|---|---|---|---|
| Backdrop | near-black crumpled paper with faint creases, slight vignette | procedural paper texture, base `#141210`, vignette, 94 % opaque over footage | matches character; creases are procedural, not the same texture |
| Typography | very bold condensed uppercase, white, tight tracking, two lines centred | Anton (OFL) uppercase, tracking 0.01 em, two lines centred, max width 0.70 W | close; Anton is slightly narrower than the original |
| Line 1 entry | words snap in from a thin vertical sliver, overshooting to ~1.5× then settling (out-expo feel), by ~0.8 s | squash-in from `sx 0.3 / sy 2.8` with `out_expo`, 0.35 s per word, staggered | matches |
| Line 2 entry | drops in at ~1.5× as a large grey ghost that falls and turns white by ~1.9 s | drop from above at 1.5× with `out_cubic`, grey → white | matches (visible at t = 1.4 s in the sheet) |
| Shrink | whole block scales ~1.5 → 1 around 1.9–2.1 s | 1.5 → 1 between 1.45 s and 1.85 s, `in_out_cubic` | ~0.2 s earlier than the reference |
| Rule | thin dark-red horizontal line behind the second line, appears with the shrink | dark-red rule draws behind line 2 from 1.8 s to 2.35 s | matches; ours is fainter at 16:9 |
| Resting size (16:9) | line 1 ≈ 0.59 of frame width | ≈ 0.62 of frame width | matches |

Known differences: font substitution (Anton vs unknown original); 9:16 adaptation keeps the
0.70 W cap so the block looks smaller in a portrait frame (no portrait reference exists);
shrink timing ~0.2 s early (retunable via `shrink_start`/`shrink_end`); the footage shows
through the paper at 6 % (set `backdrop_alpha` to 1.0 for a solid card).

---

## ci-02 Chapter Card — reference: "Chapter Ribbon" (+ "Serif Chapter Title" for the label idea)

| Aspect | Reference (measured) | Our render | Verdict |
|---|---|---|---|
| Backdrop | lavender graph paper, rounded-square soft icon with a ring, slightly rotated | lavender `#D7DFF0` tint, grid (steps ~0.035 W), soft rounded-square icon rotating 1.5°/s at 34 % alpha | matches; icon slightly fainter than the reference |
| Band | black horizontal band at ~0.55 H, sweeps in as a blurred tilted stroke within ~0.3 s, then two thin white segments and a tiny "CHAPTER 1" label | `sweep_band` (thickness 2.6× → 1×, blur → 0, tilt → 0, out_expo 0–0.3 s), white segments, letter-spaced label inside the band | matches |
| Title | geometric sans, regular weight, types on from ~1.0 s, left-aligned above the band, bottom line resting on it | Inter Medium (OFL), size 0.072 × unit, ≤ 2 lines, typing from 0.9 s over 1.2 s, left edge 0.035 W | matches; Inter is a stand-in |
| Footage | none (pure card) | footage blurred (`gblur 28`) and desaturated under an 86 % tint — moving objects remain faintly visible | intentional: the card sits on the user's video; `tint_alpha` 1.0 gives a solid card |
| Timing | band in by 0.8 s, title complete by ~2.0 s | band by 0.3 s, title complete by ~2.1 s | band arrives slightly earlier |

Known differences: font substitution; portrait adaptation places the band at 0.52 H with
`portrait_scale` 1.15 so the icon and title keep their proportion; faint footage show-through;
the reference's title is a single short line, our test titles wrap to two lines (content-driven).

---

## dc-01 Highlight Captions — reference: "Word by Word Captions" (+ "Word Box Highlights", "Typing Text with Highlight")

| Aspect | Reference (measured) | Our render | Verdict |
|---|---|---|---|
| Behaviour | 2–3 words appear as a group; the current word is highlighted with a dark rounded box and a light border; some words are green | chunks of up to 3 words (break on pauses > 0.6 s); current word yellow `#F2D64B` in a dark box `#1B2024` with a light border; `emphasis` words green `#65EFAC`; plain words white | matches |
| Typography | rounded geometric sans, semibold | Poppins SemiBold (OFL) — the closest bundled face | very close |
| Size | cap height ≈ 0.17 of frame height (16:9) | `font_size` 0.13 W, minimum 0.07 W, ≤ 2 lines | close at 16:9 |
| Placement | centred, lower third | centred block, anchor 0.66 H, inside the 9:16 safe area | matches |
| Box | generous padding, clearly rounded, light grey outline | padding 0.12 em × 0.14 em, radius 0.22 em, border `#B8AE96` | ours hugs tighter than the reference |
| Word entry | words pop in | 165 % → 100 % scale with blur → sharp over 160 ms, 60 ms fade | matches; ours scales from the top-left anchor so entering words grow downward |
| Alignment | box around the glyphs | box from Pillow glyph bbox + libass calibration (`vve/calib.py`): Latin and Devanagari boxes sit on their words (`frames/caption_crops.jpg`) | verified visually; one crop caught "यह" 50 ms into its 160 ms entrance (box rests, word still scaling) |

Known differences: font substitution; box padding tighter than the reference (retunable via
`box_pad_x/y`); reference shows no footage; chunking is fixed at 3 words whereas the reference
varies 2–3; Hinglish (mixed script) is shaped per word with the Devanagari face for Devanagari
words and Poppins for Latin — measured in `dc01_hindi_9x16.mp4`, mixed-script content not yet
tested with a real transcript (Phase 4).

---

## Method

Design files store ratios measured from the previews; renderers read them by name. Each
prototype was rendered at 16:9 for a like-for-like comparison and at 9:16 as shipped; frames at
0.2 / 0.8 / 1.4 / 2.0 / 2.6 / 3.4 s were stacked reference-over-render and inspected. Every
retune changed a design parameter, never the content. The procedure is written up for Phase 3
in `references/template-fidelity.md`.

---

## Phase 3 — the remaining 77 templates (2026-12-30)

**Method.** All 92 reference previews referenced by `TEMPLATE_MAP.md` were downloaded from the
public catalogue and measured automatically (`docs/research/preview_measurements.json`: duration,
border colour, light/dark, ink extent per 0.1 s) and reviewed on per-category contact sheets
(`scripts/research/batch_probe.py`). Each design file stores the measured ratios; each renderer
was smoke-tested at four timestamps in 9:16 and inspected on review sheets. This is a **visual
review from contact sheets, not a frame-by-frame comparison** for these 77 — only kt-01, ci-02 and
dc-01 have the full reference-over-render comparison. No template is claimed to be an exact match.

**Shared differences.** OFL stand-in fonts for unknown originals (Anton/Inter/Poppins/Source Serif
4/Courier Prime/VT323/Caveat/JetBrains Mono); 9:16 adaptation with per-template portrait scale;
graphics overlay the user's footage where the reference shows a plain card.

| Group | Reproduced | Known differences to tune in production |
|---|---|---|
| kt-02 blur wheel · kt-03 marquee rows · kt-04 gradient reveal · kt-05 magnifier · kt-06 stretch · kt-07 gravity quote · kt-08 scattered letters · kt-09 split-flap · kt-10 pixel type | all core mechanics (blur/dim stack with arrow; scrolling rows condensing into a giant word; gradient sweep; lens revealing sharp text; elastic letter stretch; accent word dropping with gravity; letter scatter with red underline; flipping status blocks; pixel font with glow/glitch and stars) | kt-03 scroll speed; kt-06 stretch is elastic rather than the reference's snappy bounce; kt-10 glitch has RGB offset but no horizontal slice tearing |
| dc-02 boxed keywords · dc-03 typed highlight · dc-04 word pop · dc-05 marker list · dc-06 circled quote · dc-07 cross-out · dc-08 stack · dc-09 sentiment · dc-10 bilingual | blue keyword boxes + yellow underline; typing with final-word highlight; pop-and-exit; boxed-then-highlighted list; typed serif quote with hand circle/underline; red strike + circled replacement; pushing stack; colour-coded words; bilingual lines with Devanagari shaping | dc-02 box padding; dc-05/06 type size in 16:9; dc-06 circles only on single-line phrases |
| ci-01 cinematic intro · ci-03 lower third · ci-04 documentary quote · ci-05 headline reveal · ci-06 paper strips · ci-07 glitch card · ci-08 day counter | letter-by-letter serif title + tag; gold-bordered lower third; rotated typewriter paper card; sepia newspaper with yellow strips; torn-paper strips with highlight; RGB-split glitch headline with mono status; film-strip day counter with handwriting and timecode | ci-01 background is a tint over footage (reference is water footage); ci-05 newspaper is procedural; ci-06 strips have straight rather than torn edges |
| tr-01…tr-08 | accent wipe, split panels, paper tear, flap rows, glitch bars, zoom rays, whip streaks, light-streak logo reveal | all independent designs except tr-08; overlays only — footage slide/blur is only approximated (tr-07 adds horizontal blur) |
| st-02 gauge · st-03 map · st-04 chevrons · st-05 source card · st-06 reveal list · st-07 clipping · st-08 contrast arrow | speedometer count-up; real country outline (Natural Earth) with glow, fill, pin and label; numbered chevrons; frosted side panel; bar-revealed list; sepia clipping with red arrow/circle; two labels with hand arrow | st-02 number formatting; st-03 satellite texture replaced by flat sea/land; st-07 procedural paper |
| gm-01 kill feed · gm-02 scoreboard · gm-04 stat pop · gm-05 round timer · gm-06 upload card · gm-08 versus | HUD rows fading after `life`; travel card with arc; huge stat pop; ring countdown; progress card with Ready check; sticker lists | independent HUD designs (no reference) except shared renderers (gm-03/in-01, gm-07/kt-10, gm-08/ed-04) |
| pc-01 speaker pill · pc-02 handle pill · pc-03 audiogram · pc-04 quote card · pc-05 punch caption · pc-06 progress | avatar pill; expanding glass pill with Follow; purple-pink waveform with title/timecode; white quote card with avatar/stars; punchy caption groups; thin progress bar | pc-03 waveform is a synthetic envelope, not the real audio (planned: analyse the audio track) |
| ed-01 steps · ed-02 definition · ed-03 checklist · ed-05 sticky notes · ed-06 top list | numbered steps on a line; grid-paper definition card with typed definition and highlight; checklist with Later strike; cork board with sticky notes; ranked list with orange top row | ed-05 handwriting uses Caveat |
| sm-01 hook title · sm-02 subscribe · sm-03 comment · sm-04 poll · sm-05 milestone · sm-06 panels | progress bar + sliding lines; pill + red bar + cursor click; chat bubble with likes and reply; poll sticker; glowing count-up card; sliding panels | sm-03 "bold words" are underlined (reference bolds them) |
| in-01 count-up · in-02 bars · in-03 rings · in-04 line chart | dark stat card; brown bars with note; white rings with leads tag; line chart with area fill, peak tag and source | charts are procedural (no axis ticks beyond 4 gridlines) |
| mi-01/02/03 · ex-01/02/03 | centred serif title with rule; line lower third; terracotta quote with circled word; neon flicker; morphing blobs with text swap; rotating text cylinder settling flat | ex-03 cylinder uses scaled sprites rather than true 3D |

**Evidence:** `download/phase3/preview/*.mp4` (80 preview renders), `download/phase3/final/*.mp4`
(13 final renders), review sheets `/tmp/smoke/*.jpg` during development, reference sheets via
`scripts/research/batch_probe.py`. Reference frames are for evaluation only.

---

## Reference-fit pass (2026-12-30)

After review of the first full library the text geometry was rebuilt from **full-resolution
measurements** of every public preview at its hold frame (`docs/research/reference_geometry.json`:
ink bounding box, background colour, six-colour palette, ink colours; 92 previews, 10 of them
vertical 404×720). Renderers now size and place their main text from those measurements through
`Gfx.ref_w() / fit_width() / fit_block()` (kt-04, kt-07, kt-08, kt-10, dc-03, ci-07, mi-01,
mi-02, ex-03, sm-01, gm-04), so at the reference's 16:9 the type matches the original's width and
position; in 9:16 the same width ratio is kept. Comparison sheets (reference hold frame beside
ours at the same aspect) for all 80 templates are produced by `scripts/research/fit_check.py`
(delivered in `download/fidelity/compare_*.jpg`, not in the repository).

What still differs after this pass: fonts are the closest OFL faces, not the originals (e.g. the
pixel font in kt-10, the condensed face in ci-07); rich footage backgrounds in references are a
tint over the user's footage; secondary elements (frames, corner marks, grain) are simplified.
`OpenDesign`/HyperFrames (HTML + GSAP rendered in headless Chrome) is now in the repository under
`third-party/` as the next engine candidate; this sandbox has no Chrome binary, so the Python
engine remains the one in use.

---

## Fidelity pass 2 — geometry fixes after reviewing all 80 comparisons (2026-12-30)

All eight reference-vs-ours sheets (`scripts/research/fit_sheet.py`; reference frames are research
material and are not in the repository) were reviewed and the deviations rebuilt:

| Templates | What changed | Now |
|---|---|---|
| dc-02 | `fit_block` into a 4-line uppercase block at 0.66 W, no dark bar, blue boxes behind `box` words with white text, yellow underline under `accent` words | matches the 4-line boxed layout of "Word Box Highlights" |
| dc-03, dc-06 | typing slices the wrapped lines (no inter-line spaces) so partial words never split mid-typing | fixed |
| dc-05 / st-01 | serif list sized from the reference (0.046), previous lines dim when the next one starts, one highlighted line at a time | matches "Chapter List Highlight" |
| dc-04, dc-07 | 16:9 and 1:1 added | render at the reference aspect |
| ci-02 | title 0.058 regular weight, 1–2 lines, band at 0.54 H, short default example | matches "Chapter Ribbon" |
| ci-06 | serif strips sized to 0.6 W with red pins | matches "Paper Strip Title" |
| ci-08 | warm brown gradient + glow + orange underline under the script line | matches "Vlog Day Counter" |
| st-03 | real map: Natural Earth **50m** outlines, neighbouring land dimmed, pale sand fill, orange border glow, `#1 ITALY` tag + caption (projection sign bug fixed — north is up) | matches "Map Spotlight" |
| st-04 | chevrons 0.11 H, labels alternate above / below with descriptions | matches "Arrow Timeline" |
| st-05 | frosted side card 0.28 × 0.78 at the right, bold title, items typed one after another | matches "Frosted List Card" |
| st-06 | headline `fit_block` (0.6 W, 2 lines), rows sized to the space left, black wipe reveal | matches "Who Gets Rich Off the Poor" |
| st-07 | tilted clipping card with a 3-line underlined headline and two body columns; red hand ellipse around the highlighted line, red arrow | matches "Marker Callouts" |
| gm-02 | flight card: dotted navy card, status pill, codes + city names, orange arc, depart / remaining / arrive row | matches "Flight Progress Card" |
| in-01 / gm-03 | label on top in accent, three dots, huge value, delta below | matches "Stat Card Count-Up" |
| in-03 | small title, large + small white rings, label/value inside, white pill under the leader | matches "Documentary Data Rings" |
| pc-01 | centred condensed uppercase name + letter-spaced accent role | matches "Simple Profile Lower Thirds" |
| pc-03 | 0.92 W waveform with reflection, title bottom-left, progress bar | matches "Audio Visualizer" |
| pc-04 | quote in the upper card, avatar + name + role + stars along the bottom | matches "Modern Quote Card" |
| ed-01 | dark number discs | matches "Premium Process Diagram" |
| ed-02 | big lowercase term sized from the reference height, phonetics line, definition at 0.62 H, grid only top-right | matches "Definition Card" |
| ed-06 | two columns: dash + title left, white rounded rows right, active row in accent with white disc | matches "Top 5 Countdown List" |
| mi-01, mi-02 | small serif name in the lower third with rule; plain bottom-left name/role | match the "Simple … Lower Thirds" references |
| ex-01, ex-02 | glowing cyan tube frame around pink neon; crisp morphing ellipses | match "Neon Sign" and "Morphing Blob Title" |

Also new in this pass (ideas from ghost-editor, see `docs/OTHER_REFERENCES.md`): sentence/clause/
pause-aware caption grouping with automatic one-keyword-per-group, four extra `caption_style`
looks for dc-01, and face-aware caption placement inside platform safe zones
(`references/caption-styles.md`).

**Still different:** OFL stand-in fonts rather than the originals; footage-backed tints instead of
stock footage; procedural paper, brick and newspaper textures; transitions are overlays only.


---

## Alight Motion pack — li-01…li-06 and dc-11 (2026-12-30)

The owner supplied twelve Alight Motion preset XMLs (`third-party/alight-motion-pack/`). They were
parsed (`vve/amxml.py` → `docs/research/amxml_measurements.json`) and the seven new templates are
independent re-implementations in this repository's engine, not AM renders:

| Preset | Template | What was taken from the XML |
|---|---|---|
| Cinematic Animation | li-01 | bar heights and slide-in/out (cubic-bezier 0,0,0,1 and 0.77,0.46,0.39,0.82), blue gradient (007FFF→008DFF), white + navy long shadows at 270°/90°, warm glow (fae965), per-character slide distance 0.42 W |
| Intro Smooth Animation | li-02 | staggered words, ~80° rotation settling elastic, white long shadow 223°, later words larger |
| Intro Text Animation 1 | li-03 | top/bottom entry with rotation rocking (28.5→9.9→-15.4), side exits, gradient fill, long white shadow 248.5° |
| Intro Text Animation 2 | li-04 | ±106° spin settling elastic (elastic 0.47 1 0 0.29), opposite-side entry, second line delayed |
| Intro Text Animation 3 | li-05 | fast slam (cubic 0.11,0.42,0.08,0.89), rotation -62.6°, shake + swing on impact, white shadow 225°, red glow |
| Text Rise Animation | li-06 | per-character rise 0.18 H with 60° tilt, radial cyan gradient (43ffff→00b7ff), white 229° + navy 45° long shadows, red glow |
| the six subtitle presets | dc-11 | per-word patterns: elastic pop 0→0.94 with baseline pivot; vertical char open; rise 0.2 H + drop-out; rise + zoom (cubic 0.4,0.1,0.04,0.92); overshoot popup (up, settle, drop); slide-in + per-character wave |

**Differences:** the pack's imported fonts (KOMIKAX, Super Waffles, Burbank Big Condensed, Hey
Comic, Wicked Mouse, Dinosaur, Minecraft) are not bundled — OFL stand-ins are used (Anton, Poppins
ExtraBold, VT323). AM's ~1 s keyframe patterns are re-timed onto each template's duration; motion
blur is approximated (no per-frame multi-sampling); wavewarp/shake are simplified to per-character
sine and rotation jitter. Each dc-11 word runs the pattern on its transcript timestamp.

---

## The Creator Edit Kit (2026-12-31) — dc-12, tr-09…tr-11, plan treatment

The owner's Creator Edit Kit is vendored at `kit/` and drives the defaults. Its four template
builds are not re-interpretations — they run the kit's own numbers:

| Kit source | Template / feature | What was taken verbatim |
|---|---|---|
| `typo.css` + `caption-studio.src.html` | **dc-12** | type scale 112 px @1080, line-height .83, letter-spacing −.025em, lowercase; serif accent 1.21 em (Instrument Serif Italic) with −.03 em margin; numerals 1.62 em; the 4-stop gradients (#FFFFFF→#F3F3F1→#DCDCD9→#CFCFCC and #09090A→#45454C); drop shadow 0 .03em .12em @32 %; 28 frames per character, 1.8 frames apart, 0.3 em start blur, gentle ease cubic-bezier(.333,0,.35,1); line-motion patterns 1–7; the 7-pattern table; safe area x 136–920 y 226–1460; block 40 px above the safe bottom; the soft black scrim (bottom 900 px → 55 %) |
| `05 Transitions` MP4s | **tr-09…tr-11** | the kit's own white-overlay videos, decoded and screen-blended (white with the video's luminance as alpha — exact for pure-white-on-black sources) |
| `06 Code/zoom/zoom-punch.js` | plan `zoom` | smootherstep in 0.9 s → hold 1 s → ease out 2 s, amount 8 % (kit range 6–10 %), centred on the detected face |
| `04 LUTs` | plan `grade` | the kit's .cube files applied with `lut3d` (Clean Natural default; Film 500T / Apple-Log conversion for Apple Log footage) |
| `01 SFX` + `02 Music` | plan `audio` | the kit's own WAVs/MP3s, mixed with a sidechain-ducked music bed |

**Differences:** the Caption Studio animates a whole title at once; dc-12 drives the same
per-character motion from transcript word timings (each word's characters start as it is spoken).
The studio's per-line start offsets (patterns' frame numbers) are replaced by the word timing.
Overlapping zoom punches blend with a p-norm in the kit's JS; the FFmpeg zoompan path renders one
punch per scene, supersampled 2× for smoothness. dc-12 is Latin-script only.

# Edit Kit styles, theme and brands (from the owner's Edit Kit)

The owner's **Edit Kit** (Sahil Sharma, MIT; vendored at `third-party/edit-kit/` in the
repository) is a Claude-Code skills collection built on HyperFrames. This skill keeps its own
local engine (no Chrome, no Node) but ports the parts that make it strong: the 11 named
editing styles, the footage-based theme designer, client brand kits and the sound doctrine.
What is NOT ported: the HyperFrames runtime, the /fx build engine, and anything that needs a
browser.

**This is the priority resource: choose a style before choosing templates.**
`plan --action recommend` lists the styles first; `plan --action build` applies a style even
when none is given (its `talking-head` default). Colour priority inside a style:
**brand > theme (from the footage) > preset** — the Creator Kit treatment (captions, zoom,
music, SFX, grade) runs inside whatever style is chosen, and the style's own rules
(e.g. Gadzhi's "smooth zooms, no flash cuts") override the kit's cut-flash default.

## The 11 styles (`config/styles.json`)

`plan --action build --style <id>` applies a style's policy on top of (or instead of) the kit
defaults — palette, grade, zoom amount, cut-flash policy, SFX density and pacing guidance.
`--style` composes with `--brand` (the brand's colours win). Style ids:

| id | style | look in one line |
|---|---|---|
| `creator-explainer` | Creator Explainer | graphite stage, one accent opposite the room light, serif leads + bold sans key words, smooth zooms only |
| `saas` | SaaS / Tech Product | dark glass cards, mint accent, music carries it, SFX on every UI move |
| `motion-explainer` | Motion Graphics Explainer | faceless kinetic, one accent on near-black, a change every 1.2–2 s |
| `vox` | Vox Explainer | paper #F2F0EB, yellow + red, letter-by-letter titles, squiggles, highlighter sweeps |
| `ali-abdaal` | Ali Abdaal Clean | bright, pastel cards, serif titles + Poppins key words, calm |
| `real-estate` | Real Estate | giant word behind the agent, big condensed numbers, checklist chips, red only for negatives |
| `construction` | Construction / Trades | concrete + safety yellow, DAY counter, blueprint lines, measurement lines, hazard wipes |
| `gadzhi` | Gadzhi Cinematic | black + oxblood vignette, chrome type, gold italic key words, price roll counters, grain |
| `bold-impact` | Bold Impact | dark grade, yellow + red, heavy italic caps, zoom on every cut, B/W hit on punchlines |
| `podcast` | Podcast Clip | near black, lime glow numbers, cut on the speaker, name tags, quote cards |
| `finance` | Finance / Money | dark neon, graph draw-on, money counters, % chips (green up / red down) |
| `talking-head` | Clean Talking Head | slight grade, one warm accent, serif lead + accent key word, card every 1–2 sentences |

How the policy maps onto this skill:

- **palette** → every scene's `content.colors` for templates whose design palette has semantic
  keys (`text*`/`ink*` → text, `accent*`/`highlight`/`glow_rgb` → accent, `background`/`bg`/`panel` → bg).
  dc-12 keeps the kit ink (its gradient is the look); explicit colours in a selection always win.
- **grade** → the scene `grade` (default `clean-natural`).
- **zoom** → the punch `amount` on the first scene (styles differ: gadzhi 0.10, ali-abdaal 0.05).
- **transition** → cut policy: `flash-quick` (kit default) or `null` for the styles whose house
  rule is "smooth zooms instead of hard flash cuts" (gadzhi, vox, creator-explainer, …).
- **sfx** → `sparse` (transitions and key reveals only — horizontal) or `dense` (a whoosh on
  every cut — vertical). Pacing (`cut_s`) and the notes go into the storyboard markdown.

The full preset text (sub-looks, signature beats, palettes) is in
`third-party/edit-kit/skills/{reels,youtube}/references/presets.md` — read it when a style
needs to go deeper than the policy above.

## Theme from footage (`vve/theme.py`, `scripts/theme`)

When nobody supplies colours: `scripts/theme --input clip.mp4 --style gadzhi --out theme.json`.
Samples 10 frames and measures light, colour temperature, busyness, dominant colours and the
emptiest 3×3 regions, then picks the accent that contrasts the frame (hue distance plus a
≥ 3:1 contrast check), a lifted caption colour (≥ 4.5:1 on the dark scrim) and a serif + bold
sans pair mapped to this skill's OFL fonts. Show `theme.json` to the user before using it —
the same rule as the storyboard. (Adapted from the Edit Kit's MIT `theme/scripts/analyze.py`.)

## Client brand kits (`references/brand-template.json`)

`plan --action build --brand <name>` reads `$VVE_HOME/brands/<name>/brand.json` (or a direct
path). The brand's `colors` override the style palette everywhere (one video = one brand; never
mix clients, never put a client's brand on the user's own channel). Copy
`references/brand-template.json`, fill it from the client's guidelines, keep it out of the
repository (client data stays private). Brand `rules[]` go into the storyboard markdown.

## Sound doctrine (Edit Kit house mix, in `vve/sound.py`)

| Layer | Level |
|---|---|
| Voice | −14 LUFS, −1.5 dBTP (our normalise), always the loudest |
| SFX | each cue peaks at **−17 dBFS** (measured per file), max one per 0.25 s, cue gain is a trim |
| Music | far under the voice (`gain` 0.35 default) + sidechain duck |

Cue names can be generic Edit Kit cues and resolve to kit sounds via `CUE_MAP`:
`pop click tick counter whoosh swipe wipe hit impact rise riser shimmer swell bell thump clap
kick drop` → Pop Soft, Key Tick, Counter Ticks, Whoosh Fast/Medium, White Flash Hit, Cinematic
Impact, Riser 2s, Air Swell, Notification Bell, Sub Thump, Clap, Kick, Drop Hit.
The sound lands **on the impact frame** — the pop peaks when the card lands, the whoosh peaks
on the cut, not when the animation starts.

## Motion rules ported from the Edit Kit doctrine

- Kinetic typography or key words only for the styles above; boxed karaoke is a different look.
- Text never on the face (our face-aware caption placement already enforces this).
- Smooth zooms on impact lines instead of punch-in jump cuts — unless the style is Bold Impact.
- One dominant direction across a video; never run consecutive seams in opposing directions.
- Motion performs, it doesn't wobble; stillness before the climax.

## Licence

The Edit Kit core is MIT (Sahil Sharma); the extra skills keep their original licences
(`third-party/edit-kit/licenses/`). Vendored as reference; nothing from it executes here.

# The Creator Edit Kit — the skill's default look

The owner's Creator Edit Kit (Drive, 2026-12-31) is vendored **inside the skill** at `kit/`
(106 MB, 1088 files). It is the primary resource: the AI uses it first for every edit, and the
MotionVid catalogue covers everything else. `kit/README.md` maps every folder and licence;
`vve/kit.py` resolves assets at render time; nothing from the kit executes.

## What the kit gives (and where it landed)

| Kit asset | What it is | In this skill |
|---|---|---|
| Caption recipe (`03 Fonts & Captions`, `06 Code/captions`) | lowercase Inter Display Black + ONE italic Instrument Serif accent word; per-character slide + fade + blur 0.3 em → sharp, 28 frames per character, 1.8 frames apart, gentle ease `cubic-bezier(.333 0 .35 1)`; 4-stop gradient ink; drop shadow; soft black scrim; safe area x 136–920, y 226–1460 of 1080×1920 | template **dc-12** (`renderers/dc12_kit_captions.py`), the default caption template |
| White overlays (`05 Transitions`) | 8 MP4s 1080×1920, pure white on black, meant for Screen blend: flashes (0.5 s / 1 s), sheet passes (up/down/left/right), dip-hold 1.5 s, sheet rise + hold | templates **tr-09 / tr-10 / tr-11** + the `transition` cue on plan cuts (`render.py _KitTransition`) |
| Zoom punch (`06 Code/zoom/zoom-punch.js`) | smootherstep in ~0.9 s, hold 1 s, ease out 2 s, 6–10 %, centred on the face; overlapping punches blend with a p-norm 4 | `vve/zoom.py` — plan `zoom` cue, face-centred on the first scene |
| LUTs (`04 LUTs`) | Clean Natural (Rec709 input) · Film 500T (Apple Log input) · Apple Log → Rec709 | plan `grade` scene option, applied with `lut3d` |
| Original synth SFX (`01 SFX/Original Synth SFX`) | 63 WAVs: whooshes, white-flash hits, caption air swells, risers, impacts, UI clicks/pops, drum one-shots | `vve/sound.py` — plan `audio.sfx` cues by name |
| UI SFX (`01 SFX/UI SFX (CC0)`) | 936 CC0 UI sounds in 12 styles (arcade, cinematic, dreamy, glass, …) | `vve/sound.py` cues with `ui` + `name` |
| Music (`02 Music`) | Late Night Build (90 BPM loop) · Launch Day (120 BPM, drop at 0:16) | `vve/sound.py` music bed, ducked under the voice |
| Fonts (`03 Fonts & Captions/Fonts`) | Inter Display Black/ExtraBold/Bold/Medium + variable, Instrument Serif Italic — SIL OFL 1.1 | shipped in the skill's `fonts/`, installed by `install.sh`, wired into `vve/env.py` |

## Kit-first workflow

`scripts/plan --action build` (default) adds the treatment automatically:

- `grade: clean-natural` on **every** scene (Film 500T / Apple-Log conversion for Apple Log footage);
- a face-centred **zoom punch** on the first scene (8 %, centred on the detected face; `0.5/0.42`
  fallback when no face was found);
- **`flash-quick`** (kit white flash) across every cut;
- `audio`: the **Late Night Build** music bed (gain 0.55, ducked under the voice) + an opening
  **Whoosh Fast**.

`--no-kit` opts out entirely; per-scene overrides live in the selections:

```json
[{"template": "dc-12", "start": 0.0, "end": 4.0,
  "grade": "film-500t",
  "zoom": {"t0": 0.5, "amount": 0.10, "cx": 0.44, "cy": 0.30},
  "transition": "sheet-up",
  "reason": "hook"}]
```

`zoom` keys: `t0` (scene-local seconds), `amount` (0.06–0.10), `in_s` 0.9 / `hold_s` 1.0 /
`out_s` 2.0, `cx`/`cy` face centre as frame fractions. `transition` names: `flash-quick`,
`flash-soft`, `sheet-up|down|left|right`, `dip-hold`, `sheet-rise-hold`.

Audio cues (`at` = seconds into the output):

```json
"audio": {
  "music": {"track": "launch-day", "gain": 0.5, "duck_to": 0.15, "fade_in": 0.8, "fade_out": 1.5},
  "sfx": [{"at": 0.0, "name": "whoosh fast", "gain": 0.9},
          {"at": 6.4, "name": "white flash hit"},
          {"at": 9.0, "ui": "glass", "name": "tap"}]
}
```

The mix keeps the original audio, ducks the bed with a sidechain, rings the SFX at their cue
times, limits at −1.5 dBTP and re-normalises to −14 LUFS / −1 dBTP.

## dc-12 — the caption recipe, exactly

The type spec (`kit/06 Code/captions/typo.css`): 112 px on 1080 (0.1037 of width), line-height
.83, letter-spacing −.025em, lowercase; serif accent 1.21 em (Instrument Serif Italic), numerals
1.62 em; fill `#FFFFFF → #F3F3F1 → #DCDCD9 → #CFCFCC` through the glyph (dark variant
`#09090A → #45454C` for light footage, no shadow); drop shadow `0 .03em .12em rgba(0,0,0,.32)`.
Characters enter as their word is spoken (1.8 frames apart), take 28 frames to settle, and leave
with a soft blur-fade, line by line. Seven line-motion patterns from the kit's Caption Studio
(`pattern: 1…7`, default 2: rise, from left, rise, rise). The accent word comes from `*stars*`
in the transcript, an `emphasis: true` word, or is auto-picked per caption group. A group that
starts with a number gets the big-numeral treatment. Content options: `variant light|dark`,
`align left|center|right`, `pattern 1–7`, `scrim true|false`, `anchor_y` (face-aware, from the
plan). Latin script only — Hindi/Hinglish in Devanagari raises a clear error (use dc-01).

## Rules

- Kit licence (its readme): everything except the fonts and UI SFX is original and free to use in
  videos; fonts SIL OFL; UI SFX CC0. **Do not resell the kit.**
- `Get These Too.txt` lists third-party songs/packs that are NOT part of the kit — never add them
  to this repository or the renders.
- Use `film-500t` / `apple-log-rec709` only with Apple Log footage (`clean-natural` for normal
  Rec709 phone/camera clips).

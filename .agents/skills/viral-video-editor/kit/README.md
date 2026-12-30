# Creator Edit Kit (owner-provided, "use this first")

The owner's edit kit (Drive, 2026-12-31), vendored **inside the skill** so every render can use it
without a network. The kit defines the skill's default look; the templates stay for everything it
does not cover.

| Folder | Contents | Licence |
|---|---|---|
| `01 SFX/Original Synth SFX/` | 63 original sounds: whooshes, white-flash hits, caption air swells, risers, impacts, UI clicks, drums (WAV 48 kHz / 24-bit) | original, free to use in videos (kit readme) |
| `01 SFX/UI SFX (CC0)/` | 936 UI sounds in 12 styles | CC0 (LICENSE inside) |
| `02 Music (original, royalty-free)/` | Late Night Build (90 BPM loop) · Launch Day (120 BPM, drop at 0:16) | original, free to use in videos |
| `03 Fonts & Captions/` | Inter Display (Black/ExtraBold/Bold/Medium + variable) and Instrument Serif Italic, `typo.css`, the Caption Studio | SIL OFL (licence files inside `Fonts/`) |
| `04 LUTs/` | Clean Natural (Rec709) · Film 500T (Apple Log input) · Apple Log → Rec709 (.cube) | original |
| `05 Transitions (white overlays)/` | white flash (quick/soft), white sheet passes (up/down/left/right), sheet rise + hold, white dip (MP4 1080×1920) | original |
| `06 Code (for developers)/` | the Node + ffmpeg generators: sound-engine, white overlays, caption studio source, zoom-punch curve | original |

Kit rules (from the readme): don't resell the kit; `Get These Too.txt` lists third-party songs and
packs that are **not** included and must be added in the platform's own music library — never in
this repository.

How the skill uses it (all implemented — see `docs/CREATOR_KIT.md` and the "Creator Edit Kit"
section of `SKILL.md`):

| Kit asset | In the skill |
|---|---|
| Caption recipe (typo.css + Caption Studio) | template **dc-12 Creator Kit Captions** — the default caption template |
| White overlays (flashes, sheets, dip) | templates **tr-09 / tr-10 / tr-11** (screen-blended) and the `transition` cue on every plan cut |
| Zoom punch curve | `vve/zoom.py` — face-centred punch on the first scene of every plan |
| LUTs | `grade` scene option (`clean-natural` default; `film-500t` / `apple-log-rec709` for Apple Log footage) |
| Original synth SFX + music | `vve/sound.py` — `audio` section of the plan (music bed ducked under the voice, SFX cues) |
| Fonts (Inter Display, Instrument Serif) | shipped in the skill's `fonts/` and installed by `install.sh` |

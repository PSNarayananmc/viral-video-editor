# Code (for developers)

Everything in the kit was made with this code. Needs Node 18+ and ffmpeg on your PATH.

| Folder | What it does | Run |
|---|---|---|
| `sound-engine/` | Tiny deterministic synth (no samples): whooshes, swells, risers, impacts, UI ticks, drums, pads | `node render-sfx.mjs <out-dir>` · `node render-beats.mjs <out-dir>` |
| `transitions/` | White flash / sheet-pass / sheet-rise overlays, 1080×1920 @30 fps, motion-blurred | `node render-white-overlays.mjs <out-dir>` |
| `captions/` | `typo.css` caption type + the Caption Studio source (fonts get embedded as base64 at `__INTER__` / `__SERIF__`) | open the built `Caption Studio.html` |
| `zoom/` | The smooth punch-in curve as JS, plus an After Effects Scale expression | — |

Edit the parameters in each script to make your own variations.

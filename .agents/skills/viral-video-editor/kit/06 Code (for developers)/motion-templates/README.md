# Motion templates (code)

Three reel engines, code only (bring your own footage, cut-out masks and audio). Each `film.html` draws one frame for any time t,
and `render.mjs` screenshots every frame with headless Chrome and encodes the video.

| Template | What it is |
|---|---|
| `talking-head-fx/` | Talking head 9:16: subject reveal on white, white-mask cuts, white flash cut-out, whip pans, smooth face zooms, animated captions, full-screen infographics |
| `png-props-motion/` | Talking head + PNG cut-out props rising behind the head, grey-sheet motion stages, ink blobs, dashed boxes, profile card |
| `broll-montage/` | B-roll montage cut to music: beat-synced cuts, white flashes, text behind the subject |

Setup: `npm install` in a template, put footage frames in `assets/talk/` and masks in `assets/mask/` (paths are in `film.html`),
edit the cue lists (TITLES / PUNCH / info) at the top of `film.html`, then `node render.mjs`.
Needs Node 18+, ffmpeg and Google Chrome. Sound: `audio/mix.mjs` (points at sample files you supply).

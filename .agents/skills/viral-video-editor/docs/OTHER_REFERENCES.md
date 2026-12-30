# Other references studied (besides MotionVid)

The 80 templates are modelled on the public MotionVid catalogue (`docs/MOTIONVID_RESEARCH.md`,
`docs/TEMPLATE_MAP.md`). The sites below were studied for workflow and design ideas only. **No asset
(preview video, still, font, music, LUT, Lottie/JSON file) from any of them is copied into this
skill**; everything here is an independent implementation with OFL fonts.

| Site | What it offers (as published) | Licence | What we took | What we did not take |
|---|---|---|---|---|
| the owner's Alight Motion pack (`third-party/alight-motion-pack/`, Drive folder, 2026-12-30) | Twelve AM preset XMLs: five long-form intros, six subtitle animations, one text-rise preset | owner-provided, not an open-source licence | li-01…li-06 and dc-11 are re-implemented from the measured specs (`docs/research/amxml_measurements.json`, `scripts/amxml`) | the XMLs themselves are vendored as reference only; fonts inside them are not redistributed |
| [ghost-editor](https://github.com/kurbaitaev/ghost-editor) (GitHub, cloned 2026-12-30) | An open-source Claude skill that cuts a talking-head phone recording into a 1080×1920 reel in 21 styles (Clean OS, Seoul list, Caption News, Kinetic doc, Swiss Grid, Data Story, Hologram HUD, …), rendered as HyperFrames (HTML + GSAP) compositions | MIT (`LICENSE`, (c) 2026 kurbaitaev); the repository also carries a `.public-edition` marker, so it is **studied and credited, not redistributed** here | (1) caption grouping rules — sentence / clause / pause aware, never a short tail word alone, balanced two-line groups; (2) a cheap keyword score to pick one keyword per caption group when none is marked; (3) four caption looks re-implemented in ASS for dc-01: `karaoke`, `highlighter`, `neo-minimal`, `line-focus`; (4) the caption placement rule — below the chin, else above the head, else as low as the platform allows — and the platform safe-zone figures (`vve/faces.py`). See `references/caption-styles.md` | The HyperFrames runtime (no Chrome here; the Python engine stays), recipes, music/SFX/meme/LUT libraries, all of its code |
| [easymotion.io](https://easymotion.io/ai-motion-templates) (page fetched 2026-12-30) | 240+ browser-editable motion templates (maps/routes, charts, titles & lower thirds, chat screens, search animations, quizzes, counters, UI mockups, logo reveals, social ads); exports MP4 or transparent MOV at up to 4K/60 | Free tier: personal, non-commercial; paid plans for commercial use | Confirmation that the "social buttons / search / map route / counter" families are in demand; our gm-02 (flight card), sm-02 (subscribe), in-0x (charts) and st-03 (map) cover the same jobs | Nothing downloaded; no assets |
| [lottielab.com/templates](https://www.lottielab.com/templates) (page fetched 2026-12-30) | ~190 free Lottie templates (bento blocks, data animations, logo reveals, phone mockups, profile cards, statistics widgets) | Described as free; the page itself states no licence — their Terms and brand guidelines apply (several are brand-logo animations) | Design vocabulary only (bento/stat-card layouts echo in in-01 and pc-04) | Nothing downloaded; no Lottie files |
| [uppbeat.io/motion-graphics](https://uppbeat.io/motion-graphics) (page blocked by a bot check; public licence pages read via search, 2026-12-30) | Pre-rendered animations, graphic templates and LUTs, "human-made and fully rights-cleared" | Uppbeat's own licences (free with attribution / paid plans; a commercial licence for client work) | Nothing beyond noting the catalogue exists | Nothing downloaded — the pages are behind a Vercel security checkpoint that we do not bypass |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) + HyperFrames | 171 design skills and the HyperFrames renderer (vendored under `third-party/`) | Apache-2.0 / MIT per folder | Conventions for skill layout; candidate engine | Not executed (no Chrome in this sandbox) |

## Why nothing is copied

The brief forbids redistributing third-party assets, paid templates, unlicensed fonts, music or
logos. MotionVid's designs are therefore rebuilt from measurements of the public previews
(`docs/research/reference_geometry.json`), and the ideas above are re-implemented in this
repository's own code (Pillow sprites, ASS/libass, FFmpeg filters).

# Edit-plan schema (`edit-plan.json`)

The storyboard the user approves before any final render.

```json
{
  "version": 1,
  "source": "/path/to/upload.mp4",
  "aspect": "9:16",                       // 9:16 · 16:9 · 1:1
  "fps": 30,
  "scenes": [
    {
      "id": "s1",
      "template": "dc-12",                 // a template id from templates/ (docs/TEMPLATE_CATALOG.md)
      "template_name": "Creator Kit Captions",
      "start": 0.5,                        // source seconds
      "end": 5.5,
      "content": { "words": [ { "w": "And", "start": 0.0, "end": 0.2 } ] },   // validated against the design's content_schema
      "reason": "kit captions on the opening line",                          // shown to the user
      "caption_anchor": { "anchor_y": 0.66, "reason": "no faces detected in this scene" },
      "grade": "clean-natural",            // Creator Edit Kit LUT (clean-natural · film-500t · apple-log-rec709)
      "zoom": { "t0": 0.0, "amount": 0.08, "cx": 0.5, "cy": 0.42 },           // kit zoom punch (optional, scene-local t0)
      "transition": "flash-quick"           // kit white overlay drawn over the scene start = the cut before it (optional)
    }
  ],
  "audio": {                               // Creator Edit Kit sound (optional, final renders only)
    "music": { "track": "late-night-build", "gain": 0.35, "duck_to": 0.18, "fade_in": 0.8, "fade_out": 1.2 },
    "sfx": [ { "at": 0.0, "name": "whoosh", "gain": 0.8 } ]   // each cue peaks at -17 dBFS; names may be kit files or generic cues
  },
  "style": { "id": "gadzhi", "name": "Gadzhi Cinematic", "brand": null, "theme": false },  // set by --style / --brand / --theme
  "approval": { "approved": false, "hash": "<sha256 of scenes>" }
}
```

- `scenes[].start/end` are **source** times; word times inside `content` are **clip-relative**
  (the builder subtracts the scene start).
- `content` follows each design's `content_schema`. Caption templates take `words`
  (`text`/`w`, `start`, `end`, optional `emphasis`); text templates take `text`, `lines`,
  `quote`/`author`, `title`/`items`, `name`/`role`, `value`/`label`, etc. The builder fills what
  it can from the transcript and refuses templates whose content cannot be derived (it never
  invents text) — supply `content` for those in `selections.json`.
- **Style / brand / theme** (`docs/EDIT_KIT.md`) — the priority path: `--style <id>` applies one
  of the 11 Edit Kit style presets (palette into scene `content.colors` for templates with
  semantic palette keys, grade, zoom amount, cut-flash policy, SFX density, pacing notes); with
  no `--style`, `--brand` or `--theme`, the build defaults to the `talking-head` style so a
  style policy always applies. `--theme theme.json` (from `scripts/theme`) overrides the preset
  colours; `--brand <name>` loads a client brand kit from `$VVE_HOME/brands/<name>/brand.json`
  (template: `references/brand-template.json`) and its colours override everything. Generic SFX cue names (`pop click tick counter whoosh swipe
  wipe hit impact rise riser shimmer swell bell thump clap kick drop`) resolve to kit sounds.
- **Kit treatment** (`docs/CREATOR_KIT.md`): `plan --action build` adds `grade` to every scene, a
  face-centred `zoom` punch on the first scene, a `flash-quick` `transition` on every cut, and the
  `audio` music bed + opening whoosh. `--no-kit` skips all of it; selections may set `grade`,
  `zoom` and `transition` per scene. `transition` names: `flash-quick` `flash-soft`
  `sheet-up|down|left|right` `dip-hold` `sheet-rise-hold`. The overlay covers the first moments
  of the scene it belongs to (the cut sits at the scene boundary).
- **Approval:** `plan --action approve` sets `approved: true` and the scene hash. Any change to
  the scenes invalidates the approval (`hash` mismatch → exit 4). `render --plan --preview` works
  without approval.
- Output of `render --plan`: one clip per scene rendered over the source (grade → zoom → template
  filters, then the template's graphics + a kit white overlay when `transition` is set),
  concatenated in order, then the kit music/SFX mix (final renders only) and one audio
  normalisation (−14 LUFS / −1 dBTP), then verified. Standalone tr-* templates can still be
  rendered over a join with `--start/--end` for any non-plan case.

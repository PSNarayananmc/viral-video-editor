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
      "template": "dc-01",                 // a template id from templates/ (docs/TEMPLATE_CATALOG.md)
      "template_name": "Highlight Captions",
      "start": 0.5,                        // source seconds
      "end": 5.5,
      "content": { "words": [ { "w": "And", "start": 0.0, "end": 0.2 } ] },   // validated against the design's content_schema
      "reason": "word-timed captions on the opening line",                  // shown to the user
      "caption_anchor": { "anchor_y": 0.66, "reason": "no faces detected in this scene" }
    }
  ],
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
- **Approval:** `plan --action approve` sets `approved: true` and the scene hash. Any change to
  the scenes invalidates the approval (`hash` mismatch → exit 4). `render --plan --preview` works
  without approval.
- Output of `render --plan`: one clip per scene rendered over the source, concatenated in order
  with hard cuts, audio normalised once (−14 LUFS / −1 dBTP), then verified. Transitions (tr-*)
  are standalone overlays: render one over the join with `--start join-0.6 --end join+0.6` when a
  scene pair needs one, and tell the user that plan renders use cuts by default.

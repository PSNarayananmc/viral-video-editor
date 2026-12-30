# Research and regeneration tools

These scripts produced the measurements, comparison sheets and README assets. They expect the
workspace layout used while building the skill (`.agents/skills/` at the root, renders under
`download/phase3/preview/`, reference previews under `/tmp/ref/`, fonts under `/tmp/vve-home/` —
see `env_tmp.sh`). They are not needed to use the skill.

| Script | Purpose |
|---|---|
| `env_tmp.sh` | throw-away font/map environment in `/tmp/vve-home` (system python + ffmpeg; copies the Creator Edit Kit fonts from the skill) |
| `batch_probe.py`, `reference_probe.py`, `contact_sheets.py` | download public MotionVid previews and measure them (`docs/research/*.json`) |
| `fetch_all_refs.py`, `fetch_previews.py` | fetch every public preview video for frame inspection (research only, never committed) |
| `render_all.py` | render all 91 templates at 16:9 and 9:16 with the example content |
| `fit_sheet.py`, `fit_check.py`, `ref_sheet.py` | reference-vs-ours comparison sheets |
| `make_assets.py <repo>` | per-template stills + GIFs (`templates/previews/`), `templates/index.json`, galleries, hero, demos, pipeline diagram |
| `make_readme.py <repo>` | regenerate `README.md` from `templates/index.json` |

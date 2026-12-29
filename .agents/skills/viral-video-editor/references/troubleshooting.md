# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `exit 3` / "not installed" | `install.sh` not run or `$VVE_HOME` moved | run `install.sh`; check `~/.local/share/viral-video-editor/{venv,bin,fonts}` |
| `No module named vve` | launched the venv python without `PYTHONPATH` | always use the `scripts/*` wrappers (they source `scripts/_vve`) |
| `ffmpeg failed … Filter not found: xfade` | system FFmpeg 4.2 is being used (Ubuntu 20.04) instead of the bundled build | `install.sh` installs the static build in `$VVE_HOME/bin`; set `VVE_FFMPEG`/`VVE_FFPROBE` if you keep it elsewhere; xfade-based transitions fall back to cuts |
| fonts render as boxes / wrong family | `FONTCONFIG_FILE` not set | the wrappers set it to `$VVE_HOME/fonts.conf`; run `doctor` to confirm font resolution |
| caption boxes drift from words (dc-01) | libass calibration cached for other fonts/build | `python -m vve.calib` (via `$VVE_HOME/venv/bin/python -m vve.calib`) refreshes `$VVE_HOME/cache/ass_calibration.json` |
| text clipped or tiny | content far longer than the template expects | shorten the text or pick a list/caption template; sizes never go below the design minimum — the renderer raises instead of clipping |
| `not approved` (exit 4) | final render of an unapproved or changed plan | show the storyboard, get approval, `plan --action approve`, re-render; use `--preview` meanwhile |
| transcribe: model download fails | no access to huggingface.co (rate limit / offline) | retry later, or set `VVE_WHISPER_MODEL` to a local folder containing `model.bin`, `config.json`, `tokenizer.json`, `vocabulary.txt` |
| transcribe: Hindi words mis-spelled | model size too small | use `--model medium` for Hindi/Hinglish; always review `uncertain-words.md` |
| faces: "Haar fallback" | YuNet model missing (`$VVE_HOME/models`) | re-run `install.sh` (downloads the 230 KB model) |
| render is slow | graphics-heavy templates (ci-02, proof) on 2 vCPU | use `--preview` for iteration; final renders once |
| plan render has hard cuts | plan renderer concatenates scenes | add a transition overlay (`tr-*`) over joins when needed; see `edit-plan-schema.md` |
| `map data not downloaded` | Natural Earth fetch failed | st-03 falls back to a generic shape; re-run `install.sh` with network |

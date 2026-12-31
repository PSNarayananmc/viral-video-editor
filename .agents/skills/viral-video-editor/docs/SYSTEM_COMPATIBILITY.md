# System compatibility, dependency and renderer feasibility report

## Which systems does this skill support?

| System | Status |
|---|---|
| **Linux x86-64** | **Supported.** `install.sh` automates everything (Python 3.11 per-user via uv, per-user static FFmpeg with libass, fonts). Tested on Debian 13 in this project's sandbox; Ubuntu 20.04+ is the designed baseline. Nothing touches system packages. |
| **macOS** | **Not automated, untested.** The engine (Python 3.11, FFmpeg+libass, Pillow, faster-whisper) runs on macOS, but `install.sh` refuses politely: install FFmpeg (`brew install ffmpeg`) and Python 3.11 yourself, `pip install -r requirements.txt`, copy the skill's `fonts/` into `$VVE_HOME/fonts`, and point `VVE_FFMPEG`/`VVE_FFPROBE` at your binaries (or leave them on PATH). Expect some path handling to need fixes — reports welcome. |
| **Windows** | **Not automated, untested.** Use WSL2 with Ubuntu 20.04+ (then the installer works inside it), or install manually: `winget install ffmpeg`, Python 3.11 from python.org, `pip install -r requirements.txt`, set `VVE_HOME`/`VVE_FFMPEG`/`VVE_FFPROBE`. |

Everything renders on the CPU; no GPU is assumed.

Phase 1 report, 2026-12-28. Everything marked **observed** was measured on the development
sandbox on that date. Nothing has been tested on Ubuntu 20.04 yet (see section 6).

## 1. Target vs. development machine

| | Target (brief) | Development sandbox (observed) |
|---|---|---|
| OS | Ubuntu 20.04 LTS | **Debian GNU/Linux 13 (trixie)** — not Ubuntu |
| Kernel | 5.4 (Ubuntu 20.04 GA) | 5.10.134 (Alibaba Cloud host kernel) |
| glibc | 2.31 | 2.41 |
| CPU | — | Intel Xeon, **2 vCPUs**, AVX2 + AVX-512, no AVX-512-dependent code planned |
| RAM | — | 7.9 GiB (cgroup limit 8 GiB), no swap |
| GPU | not assumed | **None** (no `nvidia-smi`, no `/dev/dri`) |
| Disk | — | 8.0 GB free of 9.9 GB |
| Python | 3.11 via `uv` | 3.12.16 (venv on PATH) and 3.13 (system); **no 3.11 installed**; `uv 0.14.0` present and lists `cpython-3.11.18` as downloadable |
| FFmpeg | static build with libass, HarfBuzz, libx264 | 7.1.6 (Debian build) with `--enable-libass --enable-libfreetype --enable-libfontconfig --enable-libharfbuzz --enable-libfribidi --enable-libx264` |
| FFprobe | — | 7.1.6 |
| Fonts | — | 208 fonts (DejaVu, Liberation, Nimbus, Noto CJK, FreeSans…). **No Noto Sans Devanagari**; Devanagari falls back to FreeSans/FreeSerif only |
| Container tools | — | none (`docker`, `podman` missing) → an Ubuntu 20.04 container cannot be run here |

Consequence: all compatibility work is **designed for the Ubuntu 20.04 baseline** (glibc 2.31,
Python 3.8 system, FFmpeg 4.2.7) but can only be **verified on the target machine** with the
`doctor` script and the Phase 6 test matrix. Results obtained here are reported as
"Debian 13 / FFmpeg 7.1.6".

## 2. Dependency report

| Dependency | Version / pin | Ubuntu 20.04 compatibility basis | Status |
|---|---|---|---|
| Python | 3.11.x installed by `uv` into the user directory (never replaces system Python 3.8) | uv's standalone CPython builds are self-contained; `uv python list` shows 3.11.18 available | Designed for; to verify with `doctor` |
| FFmpeg | per-user **BtbN static build** (linux64-gpl, ≥ 7.x) with libass + HarfBuzz + libx264 | Project states Linux builds target glibc ≥ 2.28 / kernel ≥ 4.18 → OK for glibc 2.31 | Designed for; download + `ffmpeg -buildconf` check in `install.sh`/`doctor` |
| FFmpeg fallback | system `ffmpeg` **4.2.7** (focal-updates, verified via Launchpad) | Lacks `xfade` (added in 4.3) → transitions are implemented with `overlay` + animated alpha, which works on 4.2 | Fallback path; libass presence on 4.2.7 to be checked by `doctor` (could not fetch the package page) |
| Remotion | **excluded** (brief: glibc requirements exceed 20.04) | — | Not used |
| Pillow | latest with cp311 manylinux wheels (13.0.0 observed; manylinux_2_27/2_28) | glibc 2.31 ≥ 2.28 → OK | Observed on PyPI |
| numpy | **≤ 2.4.6** (2.4.6 is the newest release with cp311 wheels; 2.5.x has none) | manylinux_2_27/2_28 → OK | Observed on PyPI |
| scipy | **≤ 1.17.1** (1.18.x has no cp311 wheels) | manylinux_2_27/2_28 → OK | Observed on PyPI |
| opencv-python-headless | any (abi3 wheels, cp37-abi3) | manylinux_2_17/2_28 → OK | Observed on PyPI |
| ctranslate2 | 4.9.5 (cp311 wheels) | manylinux_2_27/2_28 → OK | Observed on PyPI |
| faster-whisper | 1.2.1 (pure Python) | depends on ctranslate2 | Observed on PyPI |
| soundfile, fonttools, pysubs2 | current | pure Python or bundled libraries | Observed on PyPI |
| Fonts (bundled, OFL) | Noto Sans Devanagari (Hindi/Hinglish), one display sans (e.g. Inter or Manrope), one condensed display face, one serif | Downloaded per-user at install; recorded in `LICENSES.md` | Planned for Phase 2; not downloaded yet |
| Map borders | Natural Earth 110m public-domain geometry, simplified and bundled | Data, no code | Planned (st-03) |
| Whisper models | `tiny`/`base` (~75–150 MB), `small` (~500 MB), `medium` (~1.5 GB), `large-v3` (~3 GB) — chosen by RAM/VRAM, never above budget | Download from Hugging Face at first use | See network note below |

Network observations from the sandbox: PyPI and github.com reachable; `huggingface.co`
returned HTTP 429 and `api.github.com` 403 (rate limits for anonymous requests) during the
inspection; johnvansickle.com unreachable. **Risk:** model downloads may need retries or a
user-provided cache.

### Transcription model selection (planned)

| Condition | Model | Rationale |
|---|---|---|
| English only, < 4 GB free RAM | `base.en` or `small.en` (int8) | Small footprint; faster-whisper's README measures `small` int8 on CPU at ~1.5 GB RAM for 13 min of audio |
| English, ≥ 8 GB RAM | `small.en`/`medium.en` by a time budget setting | `medium` ≈ 5 GB in float16 on GPU (OpenAI table); int8 CPU is lower but slow on 2 cores |
| Hindi / Hinglish | `small` minimum, `medium` preferred, `large-v3` only with ≥ 3 GB free VRAM or ≥ 8 GB RAM and patience | Multilingual accuracy; Hinglish code-switching remains an error risk → uncertain words flagged for user review |
| GPU with ≥ 3 GB VRAM | `large-v3` int8 | README: 2,926 MB VRAM int8 for large-v2 |

Word timestamps via `word_timestamps=True`; Silero VAD (`vad_filter=True`) to avoid hallucinated
text in silence; `avg_logprob`/`no_speech_prob` thresholds mark uncertain words.

## 3. Rendering technology evaluation

| Technology | Role considered | Verdict |
|---|---|---|
| **FFmpeg** | decode, scale/reframe, overlays, transitions, audio, loudness, encode | **Use** (core). libass and libx264 confirmed in the build. |
| **ASS / libass** | animated text and captions: karaoke word timing (`\k`), `\t` transforms, `\fad`, `\move`, `\clip`, vector drawing (`\p`) | **Use** (layer A). HarfBuzz shaping confirmed for Devanagari in a probe. Limitation: no gradients/perspective → those go to layer G. |
| **Pillow (procedural RGBA frames)** | shapes, cards, charts, masks, gradients, hand-drawn strokes, split-flap, pixel art; piped as raw RGBA into FFmpeg `overlay` | **Use** (layer G). Probe: ~12 ms/frame generation, ~50 fps end-to-end for a two-layer 1080×1920 pipeline on 2 vCPUs. |
| **SVG → raster (cairosvg / resvg / rsvg)** | alternative vector layer | **Not now.** cairosvg is present here (2.8.2) but adds a system cairo dependency on 20.04; Pillow covers the planned templates. Re-evaluate if a template needs complex paths. |
| **Cairo (pycairo)** | alternative 2D renderer | Not needed for the 80 designs. |
| **ImageMagick** | frame processing | Not used (slow per-frame process spawn; licensing/build variance). |
| **Python animation libraries (moviepy, manim)** | timeline abstraction | Not used: moviepy adds an abstraction layer with limited control; manim is aimed at math scenes. The skill uses a small deterministic keyframe/easing module of its own. |
| **Remotion / headless Chromium** | HTML/CSS motion graphics | **Excluded** per brief (glibc requirement above Ubuntu 20.04). |
| **Skia / moderngl (GPU)** | advanced effects | Not used: no GPU assumed; adds heavy wheels. |

## 4. Renderer architecture (to be built in Phase 2)

```
source video ─► FFmpeg decode ─► V-layer (reframe, punch-in, speed, blur) ─┐
                                                                            ├─► overlay (G) ─► ass (A) ─► FFmpeg encode (H.264) ─► MP4
Pillow procedural RGBA frames (G-layer, raw pipe) ─────────────────────────┘
ASS file generated from template JSON + word timestamps (A-layer) ───────────┘
audio ─► loudnorm (two-pass, −14 LUFS) ─► AAC ──────────────────────────────┘
```

- **A-layer (ASS)**: generated by `scripts/render` from the edit plan; text metrics measured with
  Pillow so lines are wrapped and sized before libass renders them (prevents clipping).
- **G-layer**: each template JSON names a renderer class; renderer classes are composed from
  primitives (easing curves, keyframe tracks, text layout, rounded cards, strokes, masks). Frames are
  streamed as raw RGBA to FFmpeg, never written to disk as PNG sequences.
- **V-layer**: punch-in/reframe via `scale`+`crop` with time expressions; transitions via
  `overlay` + animated alpha (no `xfade` dependency).
- Preview mode renders at 540×960 with `ultrafast`; final at 1080×1920, CRF 18–20, `yuv420p`,
  `+faststart`, AAC 192 kb/s.

## 5. Probes executed on the development sandbox (observed)

| Probe | Command shape | Result |
|---|---|---|
| ASS rendering with `\pos`, `\fad`, `\t` scale, colour override, Latin + Devanagari | `ffmpeg -f lavfi -i color=1080x1920 -vf ass=file.ass -c:v libx264` | Valid 1080×1920 H.264, 120 frames; text and highlight rendered; Devanagari shaped correctly with FreeSans fallback; long test lines clipped (expected: no wrapping in the test) — 1.1 s for 4 s of video |
| `zoompan` + `xfade` + `drawtext` graph | two synthetic inputs | Valid 1080×1920, 150 frames; wipe visible mid-transition — 2.4 s for 5 s of video |
| RGBA overlay pipeline | Pillow frames → `overlay` → libx264 veryfast | Valid output; ~49.6 fps end-to-end (150 frames in 3.0 s); Pillow ~11.9 ms/frame |
| `loudnorm` measurement | synthetic sine | `input_i −21.75 LUFS` measured → filter available for the −14 LUFS target |
| Filter availability | `ffmpeg -filters` | ass, subtitles, drawtext, overlay, zoompan, xfade, blend, fade, gblur, alphaextract/alphamerge, colorkey, geq, crop, scale, rotate, perspective, loudnorm, ebur128, silencedetect, blackdetect, freezedetect present |

These are **capability probes**, not the Phase 2 five-second renderer proof. No template has been
rendered yet.

## 6. Ubuntu 20.04 compatibility assessment

| Component | Basis | Status |
|---|---|---|
| uv-managed Python 3.11 | uv download; standalone build | Designed for; unverified on target |
| Pillow / numpy ≤2.4.6 / scipy ≤1.17.1 / ctranslate2 wheels | manylinux ≥ 2.27/2.28 ≤ glibc 2.31 | Designed for; unverified on target |
| BtbN static FFmpeg | project-stated glibc ≥ 2.28 | Designed for; unverified on target |
| System FFmpeg 4.2.7 fallback | Launchpad version confirmed; feature set to be probed by `doctor` | Partially verified (version only) |
| libass + HarfBuzz on target | Ubuntu builds FFmpeg with libass; must be confirmed by `doctor` | Unverified |
| Devanagari shaping in libass on target | depends on target's libass/HarfBuzz build | Unverified (works on Debian build) |
| No GPU acceleration assumed | design uses CPU only (`int8` Whisper, CPU x264) | By design |
| No system packages replaced | everything under `~/.local/share/viral-video-editor` (or `VVE_HOME`) | By design |

## 7. Risks

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| R1 | Development sandbox ≠ Ubuntu 20.04; no container available | A dependency may fail on the real target | `doctor` validates every requirement at runtime; Phase 6 includes a target-machine checklist for the user |
| R2 | 2 vCPUs, no GPU | Transcription and rendering slower than user expects | Preview at 540×960; `small` model default; progress output; time estimates in storyboard |
| R3 | 8 GB free disk | Models + temp frames can exhaust disk | Stream frames (no PNG sequences); preflight disk check in `doctor`/`render` |
| R4 | Hinglish accuracy | Wrong words in captions | Uncertain-word report, user verification step, never auto-"correcting" names |
| R5 | Model download blocked/rate-limited (HTTP 429 seen) | Transcription impossible | Retry with backoff; accept a local model path; clear error |
| R6 | FFmpeg 4.2 lacks `xfade` | Transitions silently missing on fallback builds | Transitions built on `overlay`; `doctor` reports feature set; `render` refuses templates needing absent filters |
| R7 | Text clipping (seen in probe) | Unprofessional output | Measure and wrap text before rendering; `verify` checks bounding boxes |
| R8 | Captions over the face | Violates brief | Face detection (OpenCV Haar cascade, CPU) + safe-zone layout in `plan`; `verify` re-checks |
| R9 | Fonts not licensed for bundling | Legal | Only OFL fonts; list in `LICENSES.md` |
| R10 | Subject cut-out ("Paper Cut-out Intro" style) | Template not feasible without segmentation | Excluded from the 80; documented |

#!/usr/bin/env bash
# viral-video-editor — per-user installer (Ubuntu 20.04 LTS baseline).
#
# Installs NOTHING globally and replaces no system package:
#   $VVE_HOME/venv   Python 3.11 environment created by `uv`
#   $VVE_HOME/fonts  OFL-licensed fonts (see docs/LICENSES.md)
#   $VVE_HOME/bin    static FFmpeg + FFprobe (BtbN build, glibc >= 2.28)
# Default VVE_HOME: ~/.local/share/viral-video-editor
#
# Usage: install.sh [--skip-ffmpeg] [--skip-fonts] [--dry-run]
set -euo pipefail

VVE_HOME="${VVE_HOME:-$HOME/.local/share/viral-video-editor}"
SKIP_FFMPEG=false; SKIP_FONTS=false; DRY=false
while (($#)); do case "$1" in
  --skip-ffmpeg) SKIP_FFMPEG=true; shift;;
  --skip-fonts) SKIP_FONTS=true; shift;;
  --dry-run) DRY=true; shift;;
  -h|--help) sed -n '2,12p' "$0"; exit 0;;
  *) echo "unknown option: $1" >&2; exit 2;;
esac; done

FFMPEG_URL="https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n9.1-latest-linux64-gpl-9.1.tar.xz"
INTER_URL="https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip"
GF="https://raw.githubusercontent.com/google/fonts/main/ofl"

log() { printf '[vve] %s\n' "$*"; }
die() { printf '[vve] ERROR: %s\n' "$*" >&2; exit 1; }

log "VVE_HOME=$VVE_HOME"
if $DRY; then log "dry run: no changes made"; exit 0; fi

# ---- Supported systems --------------------------------------------------------
# Linux x86-64 is the supported and automated path (tested on Debian 13; Ubuntu 20.04+ is the
# designed baseline). macOS and Windows are NOT automated yet — the engine itself (Python 3.11,
# FFmpeg with libass, Pillow, faster-whisper) runs on all three, but this installer only
# automates Linux, so on macOS/Windows install the tools by hand and let the scripts use them:
case "$(uname -s)" in
  Linux*) : ;;
  Darwin*)
    die "macOS is not automated yet. Manual setup: 'brew install ffmpeg' (needs libass), then
     install Python 3.11 (brew or uv), 'pip install -r requirements.txt', and copy the skill's
     fonts/ into \$VVE_HOME/fonts. The scripts pick up system ffmpeg via PATH or VVE_FFMPEG.
     See docs/SYSTEM_COMPATIBILITY.md — untested, expect path handling to need fixes." ;;
  *)
    die "Windows is not automated yet. Use WSL2 with Ubuntu 20.04+ (then run this installer
     inside it), or install manually: 'winget install ffmpeg', Python 3.11 from python.org,
     'pip install -r requirements.txt', copy fonts/ into %LOCALAPPDATA%/viral-video-editor/fonts
     and set VVE_FFMPEG/VVE_FFPROBE. See docs/SYSTEM_COMPATIBILITY.md — untested." ;;
esac

mkdir -p "$VVE_HOME"/{bin,fonts,tmp,cache}

# ---- Python 3.11 via uv -----------------------------------------------------
command -v uv >/dev/null 2>&1 || die "uv is required (curl -LsSf https://astral.sh/uv/install.sh | sh)"
if ! uv python find 3.11 >/dev/null 2>&1; then log "installing Python 3.11 with uv"; uv python install 3.11; fi
if [ ! -x "$VVE_HOME/venv/bin/python" ]; then log "creating virtual environment"; uv venv --python 3.11 "$VVE_HOME/venv" >/dev/null; fi
log "installing Python packages"
uv pip install --python "$VVE_HOME/venv/bin/python" -q -r "$(dirname "$0")/requirements.txt"
"$VVE_HOME/venv/bin/python" -c 'import sys; assert sys.version_info[:2]==(3,11), sys.version; print("[vve] Python", sys.version.split()[0])'

# ---- Fonts (SIL Open Font License 1.1) --------------------------------------
# The Creator Edit Kit fonts (Inter Display + Instrument Serif) ship inside the skill
# (fonts/, SIL OFL 1.1 — see kit/README.md) and are copied, not downloaded.
if ! $SKIP_FONTS; then
  for f in "$VVE_HOME/fonts/InterDisplay-Black.ttf" "$VVE_HOME/fonts/InterDisplay-ExtraBold.ttf" \
           "$VVE_HOME/fonts/InterDisplay-Bold.ttf" "$VVE_HOME/fonts/InterDisplay-Medium.ttf" \
           "$VVE_HOME/fonts/InstrumentSerif-Italic.ttf"; do
    b=$(basename "$f")
    if [ ! -f "$VVE_HOME/fonts/$b" ] && [ -f "$(dirname "$0")/fonts/$b" ]; then
      log "font: $b (Creator Edit Kit, bundled)"
      cp "$(dirname "$0")/fonts/$b" "$VVE_HOME/fonts/$b"
    fi
  done

  get() { # get <url> <dest>
    log "font: $(basename "$2")"
    curl -fsSL --retry 3 -m 300 "$1" -o "$2.part" && mv "$2.part" "$2" || die "download failed: $1"
  }
  get "$GF/anton/Anton-Regular.ttf"                 "$VVE_HOME/fonts/Anton-Regular.ttf"
  get "$GF/poppins/Poppins-SemiBold.ttf"           "$VVE_HOME/fonts/Poppins-SemiBold.ttf"
  get "$GF/poppins/Poppins-Bold.ttf"               "$VVE_HOME/fonts/Poppins-Bold.ttf"
  get "$GF/poppins/Poppins-ExtraBold.ttf"          "$VVE_HOME/fonts/Poppins-ExtraBold.ttf"
  get "$GF/notosansdevanagari/NotoSansDevanagari%5Bwdth,wght%5D.ttf" "$VVE_HOME/fonts/NotoSansDevanagari-VF.ttf"
  get "$GF/sourceserif4/SourceSerif4%5Bopsz,wght%5D.ttf"      "$VVE_HOME/fonts/SourceSerif4-VF.ttf"
  get "$GF/sourceserif4/SourceSerif4-Italic%5Bopsz,wght%5D.ttf" "$VVE_HOME/fonts/SourceSerif4-Italic-VF.ttf"
  get "$GF/courierprime/CourierPrime-Regular.ttf"       "$VVE_HOME/fonts/CourierPrime-Regular.ttf"
  get "$GF/courierprime/CourierPrime-Bold.ttf"          "$VVE_HOME/fonts/CourierPrime-Bold.ttf"
  get "$GF/vt323/VT323-Regular.ttf"                     "$VVE_HOME/fonts/VT323-Regular.ttf"
  get "$GF/caveat/Caveat%5Bwght%5D.ttf"                 "$VVE_HOME/fonts/Caveat-VF.ttf"
  get "$GF/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf"   "$VVE_HOME/fonts/JetBrainsMono-VF.ttf"
  if [ ! -f "$VVE_HOME/fonts/Inter-SemiBold.ttf" ]; then
    log "font: Inter 4.1 (static TTFs)"
    curl -fsSL --retry 3 -m 600 "$INTER_URL" -o "$VVE_HOME/tmp/inter.zip" || die "download failed: $INTER_URL"
    unzip -q -o -j "$VVE_HOME/tmp/inter.zip" 'extras/ttf/Inter-Regular.ttf' 'extras/ttf/Inter-Medium.ttf' 'extras/ttf/Inter-SemiBold.ttf' 'extras/ttf/Inter-Bold.ttf' -d "$VVE_HOME/fonts/" || die "could not extract Inter"
    rm -f "$VVE_HOME/tmp/inter.zip"
  fi
  cat > "$VVE_HOME/fonts.conf" <<EOF
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <dir>$VVE_HOME/fonts</dir>
  <cachedir>$VVE_HOME/cache/fontconfig</cachedir>
</fontconfig>
EOF
fi

# ---- Static FFmpeg (per-user; system FFmpeg untouched) -----------------------
# Natural Earth 1:110m country outlines (public domain) for the map-spotlight template
mkdir -p "$VVE_HOME/data"
if [ ! -f "$VVE_HOME/data/countries.geojson" ]; then
  get "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson" "$VVE_HOME/data/countries.geojson" || echo "[vve] warn: map data not downloaded (st-03 falls back to a generic shape)"
fi

# YuNet face detector (OpenCV Zoo, Apache-2.0) for face-aware caption placement
mkdir -p "$VVE_HOME/models"
if [ ! -f "$VVE_HOME/models/face_detection_yunet_2023mar.onnx" ]; then
  get "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx" "$VVE_HOME/models/face_detection_yunet_2023mar.onnx" || echo "[vve] warn: face model not downloaded (Haar fallback will be used)"
fi

if ! $SKIP_FFMPEG && [ ! -x "$VVE_HOME/bin/ffmpeg" ]; then
  log "downloading static FFmpeg (~100 MB)"
  if [ ! -f "$VVE_HOME/tmp/ffmpeg.tar.xz" ]; then curl -fsSL --retry 3 -m 1800 "$FFMPEG_URL" -o "$VVE_HOME/tmp/ffmpeg.tar.xz" || die "download failed: $FFMPEG_URL"; fi
  tar -xJf "$VVE_HOME/tmp/ffmpeg.tar.xz" -C "$VVE_HOME/tmp" || die "could not extract FFmpeg"
  d=$(find "$VVE_HOME/tmp" -maxdepth 3 -type f -name ffmpeg -printf '%h\n' | head -1)
  [ -n "$d" ] || die "ffmpeg binary not found in archive"
  mv "$d/ffmpeg" "$d/ffprobe" "$VVE_HOME/bin/" && rm -rf "$VVE_HOME/tmp/"ffmpeg-* "$VVE_HOME/tmp/ffmpeg.tar.xz"
fi
log "installation finished. Run: $(dirname "$0")/scripts/doctor"

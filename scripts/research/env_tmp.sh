#!/usr/bin/env bash
# Recreate the throw-away render environment in /tmp after a sandbox recycle.
# Per-user layout mirrors install.sh (fonts are OFL; see docs/LICENSES.md). System python/ffmpeg are used.
set -euo pipefail
H=/tmp/vve-home; mkdir -p "$H"/{fonts,tmp,cache,data}
GF="https://raw.githubusercontent.com/google/fonts/main/ofl"
get() { [ -s "$2" ] || curl -fsSL --retry 3 -m 120 "$1" -o "$2" || echo "warn: $1"; }
get "$GF/anton/Anton-Regular.ttf" "$H/fonts/Anton-Regular.ttf" &
get "$GF/poppins/Poppins-SemiBold.ttf" "$H/fonts/Poppins-SemiBold.ttf" &
get "$GF/poppins/Poppins-Bold.ttf" "$H/fonts/Poppins-Bold.ttf" &
get "$GF/poppins/Poppins-ExtraBold.ttf" "$H/fonts/Poppins-ExtraBold.ttf" &
get "$GF/notosansdevanagari/NotoSansDevanagari%5Bwdth,wght%5D.ttf" "$H/fonts/NotoSansDevanagari-VF.ttf" &
get "$GF/sourceserif4/SourceSerif4%5Bopsz,wght%5D.ttf" "$H/fonts/SourceSerif4-VF.ttf" &
get "$GF/sourceserif4/SourceSerif4-Italic%5Bopsz,wght%5D.ttf" "$H/fonts/SourceSerif4-Italic-VF.ttf" &
get "$GF/courierprime/CourierPrime-Regular.ttf" "$H/fonts/CourierPrime-Regular.ttf" &
get "$GF/courierprime/CourierPrime-Bold.ttf" "$H/fonts/CourierPrime-Bold.ttf" &
get "$GF/vt323/VT323-Regular.ttf" "$H/fonts/VT323-Regular.ttf" &
get "$GF/caveat/Caveat%5Bwght%5D.ttf" "$H/fonts/Caveat-VF.ttf" &
get "$GF/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf" "$H/fonts/JetBrainsMono-VF.ttf" &
get "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson" "$H/data/countries.geojson" &
wait
# Creator Edit Kit fonts ship inside the skill (OFL) — copy instead of downloading
SK="/home/z/projects/draft-dc07f604-25c8-4dd7-b4a3-0b5ce1d3ed98/.agents/skills/viral-video-editor"
for f in InterDisplay-Black.ttf InterDisplay-ExtraBold.ttf InterDisplay-Bold.ttf InterDisplay-Medium.ttf InstrumentSerif-Italic.ttf; do
  [ -f "$H/fonts/$f" ] || cp "$SK/fonts/$f" "$H/fonts/$f" || echo "warn: kit font $f"
done
if [ ! -s "$H/fonts/Inter-SemiBold.ttf" ]; then
  mkdir -p "$H/tmp/inter-x"; curl -fsSL --retry 3 -m 300 https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip -o "$H/tmp/inter-x/inter.zip"
  unzip -q -o -j "$H/tmp/inter-x/inter.zip" 'extras/ttf/Inter-Regular.ttf' 'extras/ttf/Inter-Medium.ttf' 'extras/ttf/Inter-SemiBold.ttf' 'extras/ttf/Inter-Bold.ttf' -d "$H/fonts/"
  rm -rf "$H/tmp/inter-x"
fi
cat > "$H/fonts.conf" <<EOF
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <dir>$H/fonts</dir>
  <cachedir>$H/cache/fontconfig</cachedir>
</fontconfig>
EOF
ls "$H/fonts" | wc -l; ls -la "$H/data"

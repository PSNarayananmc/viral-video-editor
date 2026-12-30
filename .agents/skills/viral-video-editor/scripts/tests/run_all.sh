#!/usr/bin/env bash
# Full library test: preview render of every template (94) with its example content, a final-quality
# render for one template per category, and verification of each final. Usage: run_all.sh <out-dir>
set -euo pipefail
OUT="${1:?usage: run_all.sh <out-dir>}"; SK="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
R="$SK/scripts/render"; V="$SK/scripts/verify"; mkdir -p "$OUT/preview" "$OUT/final" "$OUT/stats" "$OUT/verify"
FF="${VVE_FFMPEG:-$HOME/.local/share/viral-video-editor/bin/ffmpeg}"; command -v "$FF" >/dev/null || FF=ffmpeg
FIX="$OUT/fixture.mp4"
[ -f "$FIX" ] || "$FF" -v error -y -f lavfi -i "gradients=s=1080x1920:r=30:d=8:c0=0x3a5a8f:c1=0x102040:x0=100:y0=100:x1=900:y1=1700:speed=0.02" -f lavfi -i "sine=frequency=220:duration=8" -map 0:v -map 1:a -t 8 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac "$FIX"
pass=0; fail=0
for d in "$SK"/templates/*/*.json; do
  case "$d" in *schema.json|*index.json|*.content.*) continue;; esac
  id=$(python3 -I -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$d"); ex="$SK/templates/examples/$id.content.json"
  [ -f "$ex" ] || { echo "SKIP $id (no example content)"; continue; }
  if "$R" --template "$d" --content "$ex" --input "$FIX" --output "$OUT/preview/$id.mp4" --preview --stats "$OUT/stats/$id.json" >/dev/null 2>"$OUT/stats/$id.err"; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $id: $(tail -1 "$OUT/stats/$id.err")"; fi
done
for id in kt-03 dc-02 dc-11 dc-12 kt-11 ci-07 st-06 gm-05 pc-03 ed-05 ed-09 sm-05 in-04 mi-03 ex-01 tr-08 tr-09 li-01; do
  d=$(grep -l "\"id\": \"$id\"" "$SK"/templates/*/*.json | head -1); ex="$SK/templates/examples/$id.content.json"
  "$R" --template "$d" --content "$ex" --input "$FIX" --output "$OUT/final/$id.mp4" --stats "$OUT/stats/final_$id.json" >/dev/null 2>&1 || echo "FAIL final $id"
  "$V" --input "$OUT/final/$id.mp4" --out "$OUT/verify/$id.json" >/dev/null 2>&1 || echo "VERIFY FAIL $id"
done
echo "== preview: $pass passed, $fail failed; finals: $(ls "$OUT/final" | wc -l); verify ok: $(grep -l '"ok": true' "$OUT"/verify/*.json | wc -l)/$(ls "$OUT/verify" | wc -l)"

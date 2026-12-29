#!/usr/bin/env bash
# Phase 2 prototype test runner. Renders every content variant of the three prototype
# templates on synthetic footage, plus 16:9 like-for-like renders for reference comparison,
# a preview render, a Devanagari render and the five-second renderer proof.
# Usage: run_phase2.sh <output-dir>     (needs install.sh to have been run)
set -euo pipefail
OUT="${1:?usage: run_phase2.sh <output-dir>}"
SK="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
R="$SK/scripts/render"; T="$SK/templates"; X="$SK/templates/examples"
mkdir -p "$OUT/stats" "$OUT/frames"
FF="${VVE_FFMPEG:-$HOME/.local/share/viral-video-editor/bin/ffmpeg}"; command -v "$FF" >/dev/null || FF=ffmpeg
S9="$OUT/fixture_9x16.mp4"; S16="$OUT/fixture_16x9.mp4"

# ---- synthetic fixtures (two colour fields with a hard cut, moving boxes, a quiet tone) ----
[ -f "$S9" ] || "$FF" -v error -y -f lavfi -i "gradients=s=1080x1920:r=30:d=6:c0=0x1F3A5F:c1=0x0B1020:x0=100:y0=100:x1=900:y1=1700:speed=0.02" -f lavfi -i "gradients=s=1080x1920:r=30:d=6:c0=0x6B2D2D:c1=0x2A0F0F:x0=800:y0=200:x1=200:y1=1600:speed=0.02" -f lavfi -i "sine=frequency=220:duration=12" -filter_complex "[0:v]drawbox=x=mod(t*160\,1200):y=500:w=220:h=220:color=white@0.6:t=fill[a];[1:v]drawbox=x=mod(t*120\,1000):y=1300:w=160:h=160:color=yellow@0.6:t=fill[b];[a][b]concat=n=2:v=1:a=0[v];[2:a]volume=0.1,pan=stereo|c0=c0|c1=c0[s]" -map "[v]" -map "[s]" -t 12 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac "$S9"
[ -f "$S16" ] || "$FF" -v error -y -f lavfi -i "gradients=s=1280x720:r=30:d=6:c0=0x2F5A3F:c1=0x0F2A14:speed=0.02" -f lavfi -i "gradients=s=1280x720:r=30:d=6:c0=0x5A3A6B:c1=0x1A0F2A:speed=0.02" -f lavfi -i "sine=frequency=220:duration=12" -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]volume=0.1[a]" -map "[v]" -map "[a]" -t 12 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac "$S16"

run() { # run <name> <template> <content> <input> [extra render args]
  local name="$1" tpl="$2" cnt="$3" in="$4"; shift 4
  echo "== $name"; "$R" --template "$tpl" --content "$cnt" --input "$in" --output "$OUT/$name.mp4" --stats "$OUT/stats/$name.json" "$@" 2>&1 | tail -1
}
KT="$T/kinetic-typography/01-word-impact.json"; CI="$T/cinematic/02-chapter-card.json"; DC="$T/dynamic-captions/01-highlight-captions.json"
run kt01_gaming_9x16   "$KT" "$X/kt-01.content.gaming.json"  "$S9"
run kt01_physics_9x16  "$KT" "$X/kt-01.content.physics.json" "$S9"
run kt01_short_9x16    "$KT" "$X/kt-01.content.short.json"   "$S9"
run kt01_long_9x16     "$KT" "$X/kt-01.content.long.json"    "$S9"
run kt01_gaming_16x9   "$KT" "$X/kt-01.content.gaming.json"  "$S16" --aspect 16:9
run kt01_gaming_1x1    "$KT" "$X/kt-01.content.gaming.json"  "$S16" --aspect 1:1
run ci02_tutorial_9x16 "$CI" "$X/ci-02.content.tutorial.json" "$S9" --start 6
run ci02_short_9x16    "$CI" "$X/ci-02.content.short.json"    "$S9" --start 6
run ci02_long_9x16     "$CI" "$X/ci-02.content.long.json"     "$S9" --start 6
run ci02_tutorial_16x9 "$CI" "$X/ci-02.content.tutorial.json" "$S16" --aspect 16:9 --start 6
run dc01_physics_9x16  "$DC" "$X/dc-01.content.physics.json"  "$S9"
run dc01_gaming_9x16   "$DC" "$X/dc-01.content.gaming.json"   "$S9"
run dc01_hindi_9x16    "$DC" "$X/dc-01.content.hindi.json"    "$S9"
run dc01_physics_16x9  "$DC" "$X/dc-01.content.physics.json"  "$S16" --aspect 16:9
run kt01_preview       "$KT" "$X/kt-01.content.gaming.json"  "$S9" --preview
"$R" --help >/dev/null; "$SK/scripts/_vve" proof --output "$OUT/renderer_proof.mp4" --content "$X/dc-01.content.physics.json" --stats "$OUT/stats/renderer_proof.json" | tail -1

# ---- frame strips for inspection (8 frames each) ----
for f in kt01_gaming_9x16 kt01_gaming_16x9 ci02_tutorial_9x16 ci02_tutorial_16x9 dc01_physics_9x16 dc01_hindi_9x16 renderer_proof; do
  "$FF" -v error -y -i "$OUT/$f.mp4" -vf "select='not(mod(n\,15))',scale=-2:360,tile=8x1:padding=4:color=gray" -frames:v 1 -fps_mode passthrough "$OUT/frames/$f.strip.jpg"
done
"$FF" -v error -y -i "$OUT/kt01_preview.mp4" -vf "select='eq(n\,100)',scale=-2:640" -frames:v 1 -fps_mode passthrough "$OUT/frames/kt01_preview.frame.jpg"
echo "== done: $(ls "$OUT"/*.mp4 | wc -l) videos"

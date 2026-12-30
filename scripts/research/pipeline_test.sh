#!/usr/bin/env bash
# End-to-end pipeline check with the temp environment: faces (synthetic lower-third face) → plan build
# (platform safe zone, face-aware caption anchor) → render before approval (expect exit 4) → approve →
# final render → verify → deliver. Usage: pipeline_test.sh <out-dir>
set -uo pipefail
OUT="${1:?usage: pipeline_test.sh <out-dir>}"; W="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SK="$W/.agents/skills/viral-video-editor"; S="$SK/scripts"; rm -rf "$OUT"; mkdir -p "$OUT/out"
cat > "$OUT/faces.json" <<'EOF'
{"source": "fixture", "detector": "synthetic test", "step": 0.5, "boxes": [{"t": 0.5, "x0": 0.3, "y0": 0.5, "x1": 0.7, "y1": 0.92}, {"t": 1.0, "x0": 0.3, "y0": 0.5, "x1": 0.7, "y1": 0.92}, {"t": 1.5, "x0": 0.3, "y0": 0.5, "x1": 0.7, "y1": 0.92}, {"t": 2.0, "x0": 0.3, "y0": 0.5, "x1": 0.7, "y1": 0.92}, {"t": 2.5, "x0": 0.3, "y0": 0.5, "x1": 0.7, "y1": 0.92}, {"t": 3.0, "x0": 0.3, "y0": 0.5, "x1": 0.7, "y1": 0.92}], "experimental": true}
EOF
cat > "$OUT/selections.json" <<'EOF'
[{"template": "dc-01", "start": 0.5, "end": 4.0, "reason": "word-timed captions on the hook", "content": {"caption_style": "karaoke"}},
 {"template": "kt-01", "start": 4.0, "end": 7.5, "reason": "kinetic headline for the punchline", "content": {"line1": "Ship it.", "line2": "Then listen."}}]
EOF
bash "$S/plan" --action build --input "$W/download/phase3/fixture.mp4" --transcript "$W/download/examples/pipeline-transcript-fixture.json" --selections "$OUT/selections.json" --out "$OUT/out/edit-plan.json" --faces "$OUT/faces.json" --platform instagram; echo "build exit $?"
python3 -c "import json,sys; p=json.load(open(sys.argv[1])); [print(s['id'], s['template'], s.get('caption_anchor'), 'anchor_y in content:', s['content'].get('anchor_y')) for s in p['scenes']]" "$OUT/out/edit-plan.json"
bash "$S/render" --plan "$OUT/out/edit-plan.json" --output "$OUT/out/final.mp4"; echo "render-before-approval exit $? (expected 4)"
bash "$S/plan" --action approve --plan "$OUT/out/edit-plan.json"; echo "approve exit $?"
bash "$S/render" --plan "$OUT/out/edit-plan.json" --output "$OUT/out/final.mp4" 2>&1 | tail -3; echo "render exit $?"
bash "$S/verify" --input "$OUT/out/final.mp4" --out "$OUT/out/verify.json"; echo "verify exit $?"
bash "$S/plan" --action deliver --plan "$OUT/out/edit-plan.json" --final "$OUT/out/final.mp4" --out "$OUT/deliver" 2>&1 | tail -2; echo "deliver exit $?"
ls "$OUT/deliver"/* 2>/dev/null | head; sed -n 1,12p "$OUT/out/edit-plan.md"

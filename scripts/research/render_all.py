"""Render every template (example content, fixture footage) at 16:9 and 9:16 as previews.
Writes download/phase3/preview/<id>_<aspect>.mp4 and download/phase3/stats/render_all.json. Run in background."""
import glob, json, os, subprocess, sys, time
from pathlib import Path
W = Path(__file__).resolve().parents[2]; SK = W / ".agents/skills/viral-video-editor"; OUT = W / "download/phase3/preview"; OUT.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, VVE_HOME="/tmp/vve-home", VVE_FFMPEG="/usr/bin/ffmpeg", VVE_FFPROBE="/usr/bin/ffprobe", FONTCONFIG_FILE="/tmp/vve-home/fonts.conf", PYTHONPATH=str(SK / "scripts") + ":/home/z/.venv/lib/python3.12/site-packages")
rows = []
for d in sorted(p for p in glob.glob(str(SK / "templates/*/*.json")) if not p.endswith("schema.json") and ".content." not in p):
    design = json.load(open(d)); tid = design["id"]
    exs = sorted(glob.glob(str(SK / "templates/examples" / f"{tid}.content*.json")))
    aspects = ["16:9", "9:16"] + (["1:1"] if len(sys.argv) > 1 and sys.argv[1] == "all" else [])
    for asp in aspects:
        if asp not in design.get("aspects", ["9:16"]):
            continue
        mp4 = OUT / f"{tid}_{asp.replace(':', 'x')}.mp4"
        t0 = time.time()
        r = subprocess.run([sys.executable, "-m", "vve", "render", "--template", d, "--content", exs[0], "--input", str(W / "download/phase3/fixture.mp4"), "--output", str(mp4), "--preview", "--aspect", asp], cwd=str(SK / "scripts"), env=env, capture_output=True, text=True)
        rows.append({"id": tid, "aspect": asp, "ok": r.returncode == 0, "s": round(time.time() - t0, 1), "err": (r.stderr.strip()[-200:] if r.returncode else "")})
        print(tid, asp, "ok" if r.returncode == 0 else "FAIL " + r.stderr.strip()[-160:], flush=True)
(W / "download/phase3/stats").mkdir(parents=True, exist_ok=True)
json.dump(rows, open(W / "download/phase3/stats/render_all.json", "w"), indent=1)
print("done", sum(r["ok"] for r in rows), "/", len(rows))

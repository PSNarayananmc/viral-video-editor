"""Render a template with its example content at an aspect and build a frame strip for review.
Usage: ours_strip.py <id> [aspect] [f1,f2,...]   -> /tmp/ours/<id>_<aspect>.jpg (prints the path)."""
import glob, io, json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W = Path(__file__).resolve().parents[2]; SK = W / ".agents/skills/viral-video-editor"; OUT = Path("/tmp/ours"); OUT.mkdir(exist_ok=True)
env = dict(os.environ, VVE_HOME="/tmp/vve-home", VVE_FFMPEG="/usr/bin/ffmpeg", VVE_FFPROBE="/usr/bin/ffprobe", FONTCONFIG_FILE="/tmp/vve-home/fonts.conf", PYTHONPATH=str(SK / "scripts"))
tid = sys.argv[1]; aspect = sys.argv[2] if len(sys.argv) > 2 else "16:9"; fr = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "0.3,0.55,0.78,0.95").split(",")]
design = next(p for p in glob.glob(str(SK / "templates/*/*.json")) if not p.endswith("schema.json") and ".content." not in p and json.load(open(p))["id"] == tid)
exs = sorted(glob.glob(str(SK / "templates/examples" / f"{tid}.content*.json")))
mp4 = OUT / f"{tid}_{aspect.replace(':', 'x')}.mp4"
r = subprocess.run([sys.executable, "-m", "vve", "render", "--template", design, "--content", exs[0], "--input", str(W / "download/phase3/fixture.mp4"), "--output", str(mp4), "--preview", "--aspect", aspect], cwd=str(SK / "scripts"), env=env, capture_output=True, text=True)
if r.returncode:
    print("RENDER FAILED", r.stderr[-600:]); sys.exit(1)
dur = float(subprocess.run(["/usr/bin/ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.strip() or 4)
ims = []
for f in fr:
    o = subprocess.run(["/usr/bin/ffmpeg", "-v", "error", "-ss", f"{dur * f:.3f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=400:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    ims.append(Image.open(io.BytesIO(o)).convert("RGB"))
strip = Image.new("RGB", (sum(i.width for i in ims) + 6 * (len(ims) - 1), ims[0].height + 18), (30, 30, 30))
x = 0
for i in ims:
    strip.paste(i, (x, 18)); x += i.width + 6
ImageDraw.Draw(strip).text((4, 2), f"{tid} {aspect} dur={dur:.1f}s frames={fr}", fill=(255, 255, 0), font=ImageFont.truetype("/tmp/vve-home/fonts/Poppins-SemiBold.ttf", 13))
strip.save(OUT / f"{tid}_{aspect.replace(':', 'x')}.jpg", quality=88)
print(OUT / f"{tid}_{aspect.replace(':', 'x')}.jpg")

"""Contact sheet of reference previews at chosen times (research only). Usage: ref_sheet.py out.jpg "Title" ..."""
import io, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
SK = Path(__file__).resolve().parents[2] / ".agents/skills/viral-video-editor"
CAT = {t["title"].strip().lower(): t for t in json.load(open(SK / "docs/research/motionvid_catalog.json"))["templates"]}
def dur(p): return float(subprocess.run(["/usr/bin/ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip() or 4)
def grab(path, t, w=440):
    o = subprocess.run(["/usr/bin/ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(o)).convert("RGB")
font = ImageFont.truetype("/tmp/vve-home/fonts/Poppins-SemiBold.ttf", 14)
out, titles = sys.argv[1], sys.argv[2:]
rows = []
for title in titles:
    t = CAT.get(title.lower()) or next(c for k, c in CAT.items() if title.lower() in k)
    p = Path("/tmp/ref") / f"{t['id']}.mp4"
    d = dur(p)
    fr = [grab(p, d * f) for f in (0.45, 0.78)]
    rows.append((t["title"], fr))
W = 900; H = sum(max(f.height for f in fr) + 26 for _, fr in rows) + 10
im = Image.new("RGB", (W, H), (30, 30, 30)); dr = ImageDraw.Draw(im); y = 4
for title, fr in rows:
    dr.text((6, y), title, fill=(255, 255, 0), font=font); y += 22
    x = 4
    for f in fr:
        im.paste(f, (x, y)); x += f.width + 8
    y += max(f.height for f in fr) + 4
im.save(out, quality=88); print(out, im.size)

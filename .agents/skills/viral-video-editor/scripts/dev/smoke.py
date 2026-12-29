"""Render templates in preview mode over a fixture and tile 4 frames each for review.
Usage: smoke.py <sheet.jpg> <id> [<id> ...]   (run with the skill venv python)"""
import subprocess, sys, io, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
SK = Path(__file__).resolve().parents[2]; OUT = Path("/tmp/smoke"); OUT.mkdir(exist_ok=True)
FF = str(Path.home() / ".local/share/viral-video-editor/bin/ffmpeg"); PY = str(Path.home() / ".local/share/viral-video-editor/venv/bin/python")
FIX = OUT / "fixture.mp4"
if not FIX.exists():
    subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "gradients=s=1080x1920:r=30:d=8:c0=0x3a5a8f:c1=0x102040:x0=100:y0=100:x1=900:y1=1700:speed=0.02", "-f", "lavfi", "-i", "sine=frequency=220:duration=8",
                    "-vf", "drawbox=x=mod(t*160\\,1200):y=900:w=220:h=220:color=white@0.5:t=fill", "-map", "0:v", "-map", "1:a", "-t", "8", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", str(FIX)], check=True)
sheet, ids = sys.argv[1], sys.argv[2:]
designs = {json.load(open(p))["id"]: (p, json.load(open(p))) for p in (SK / "templates").glob("*/*.json") if p.name != "schema.json" and ".content." not in p.name}
CW, CH, LH = 240, 135 + 135 + 8, 18
rows = []
for tid in ids:
    d, design = designs[tid]; ex = SK / "templates/examples" / f"{tid}.content.json"
    mp4 = OUT / f"{tid}.mp4"
    r = subprocess.run([PY, "-m", "vve", "render", "--template", str(d), "--content", str(ex), "--input", str(FIX), "--output", str(mp4), "--preview"],
                       cwd=str(SK / "scripts"), capture_output=True, text=True, env={"VVE_HOME": str(Path.home() / ".local/share/viral-video-editor"), "FONTCONFIG_FILE": str(Path.home() / ".local/share/viral-video-editor/fonts.conf"), "PATH": "/usr/bin:/bin", "PYTHONPATH": str(SK / "scripts"), "VVE_SKILL_DIR": str(SK)})
    tiles = []
    if r.returncode == 0:
        for t in (0.3, 1.0, 1.8, 3.2):
            o = subprocess.run([FF, "-v", "error", "-ss", str(t), "-i", str(mp4), "-frames:v", "1", "-vf", "scale=-2:270", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
            tiles.append(Image.open(io.BytesIO(o)).convert("RGB") if o else Image.new("RGB", (152, 270), (255, 0, 255)))
    else:
        tiles = [Image.new("RGB", (152, 270), (255, 0, 255))] * 4
        print(f"[{tid}] FAILED: {(r.stderr or r.stdout).strip().splitlines()[-1][:300]}")
    rows.append((tid, tiles))
W = 4 * 160 + 150
img = Image.new("RGB", (W, LH + len(rows) * (CH + 4)), (30, 30, 30)); dr = ImageDraw.Draw(img)
f = ImageFont.truetype(str(Path.home() / ".local/share/viral-video-editor/fonts/Poppins-SemiBold.ttf"), 13)
for i, (tid, tiles) in enumerate(rows):
    y = LH + i * (CH + 4); dr.text((4, y + 2), f"{tid} {design['name']}", fill=(255, 255, 0), font=f)
    for j, tl in enumerate(tiles):
        w = 152 if tl.width <= 160 else 240
        img.paste(tl.resize((w, int(w * tl.height / tl.width))), (150 + j * (w + 6), y + LH))
img.save(sheet, quality=85); print("sheet", sheet, img.size)

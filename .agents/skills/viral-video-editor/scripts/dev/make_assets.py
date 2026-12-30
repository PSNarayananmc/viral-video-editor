"""Build README assets from our own renders (no reference frames): hero banner, gallery sheets,
animated GIF demos. Usage: make_assets.py <assets-dir>   (run with the skill venv python)"""
import glob
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = Path(__file__).resolve().parents[2]
SK = W / ".agents/skills/viral-video-editor"
PV = W / "download/phase3/preview"
FIN = {p.stem: p for p in (W / "download/phase3/final").glob("*.mp4")}
FIN.update({p.stem: p for p in (W / "download/phase2").glob("*.mp4")})
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
H = Path.home() / ".local/share/viral-video-editor"
FF, FP = "/usr/bin/ffmpeg", "/usr/bin/ffprobe"
FD = Path("/tmp/vve-home/fonts") if Path("/tmp/vve-home/fonts/Anton-Regular.ttf").exists() else (Path("/tmp/fonts") if Path("/tmp/fonts/Anton-Regular.ttf").exists() else H / "fonts")
FONT = {"display": str(FD / "Anton-Regular.ttf"), "semi": str(FD / "Poppins-SemiBold.ttf"), "bold": str(FD / "Poppins-Bold.ttf"), "med": str(FD / "Inter-Medium.ttf")}


def fnt(kind, size):
    return ImageFont.truetype(FONT[kind], size)


def grab(path, t, w):
    o = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(o)).convert("RGB") if o else Image.new("RGB", (w, int(w * 16 / 9)), (40, 40, 40))


def duration(path):
    return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip() or 4)


designs = []
for p in glob.glob(str(SK / "templates/*/*.json")):
    if p.endswith("schema.json") or ".content." in p:
        continue
    designs.append(json.load(open(p)))
designs.sort(key=lambda d: (d["category"], d["id"]))
ORDER = ["kinetic-typography", "dynamic-captions", "cinematic", "transitions", "documentary-storytelling", "gaming-esports", "podcast", "educational", "social-media", "infographics", "minimalist", "experimental"]
SHOT_T = {"dc-01": 2.6, "dc-02": 3.6, "dc-08": 1.6, "dc-09": 1.4, "dc-10": 1.0, "pc-02": 2.5, "pc-04": 4.0, "pc-06": 2.0, "sm-02": 2.6, "sm-03": 3.5, "sm-04": 1.5,
          "sm-05": 4.0, "sm-06": 3.5, "tr-01": 0.25, "tr-02": 0.9, "tr-03": 0.2, "tr-04": 0.1, "tr-05": 0.2, "tr-06": 0.25, "tr-07": 0.15, "tr-08": 2.0,
          "ci-01": 3.5, "ci-04": 4.0, "ci-06": 3.5, "kt-02": 1.0, "kt-04": 3.6, "kt-05": 3.5, "kt-07": 3.5, "in-03": 3.2, "in-04": 4.5, "st-07": 4.0, "ed-02": 4.0,
          "gm-01": 2.0, "gm-06": 1.8, "ex-03": 3.5}
SHOTS = {}  # id -> still (hold state)
for d in designs:
    src = FIN.get(d["id"]) or (PV / f"{d['id']}.mp4")
    if not src.exists():
        continue
    dur = duration(src)
    SHOTS[d["id"]] = grab(src, SHOT_T.get(d["id"], dur * (0.7 if dur > 2 else 0.35)), 360)

# ---- per-category gallery sheets (9:16 tiles with id + name) ----
for cat in ORDER:
    rows = [d for d in designs if d["category"] == cat and d["id"] in SHOTS]
    if not rows:
        continue
    TW, TH, PAD, LBL = 216, 384, 10, 26
    cols = min(5, len(rows)); rws = (len(rows) + cols - 1) // cols
    sheet = Image.new("RGB", (PAD + cols * (TW + PAD), PAD + rws * (TH + LBL + PAD)), (24, 24, 28))
    dr = ImageDraw.Draw(sheet)
    for i, d in enumerate(rows):
        x = PAD + (i % cols) * (TW + PAD); y = PAD + (i // cols) * (TH + LBL + PAD)
        sheet.paste(SHOTS[d["id"]].resize((TW, TH), 1), (x, y + LBL))
        dr.text((x, y + 4), f"{d['id']}  {d['name']}", fill=(255, 255, 255), font=fnt("semi", 14))
    sheet.save(OUT / f"gallery-{cat}.jpg", quality=86)

# ---- overview: every template, 10 per row ----
ids = [d for d in designs if d["id"] in SHOTS]
TW, TH, PAD, LBL = 120, 213, 6, 18
cols = 10; rws = (len(ids) + cols - 1) // cols
sheet = Image.new("RGB", (PAD + cols * (TW + PAD), PAD + rws * (TH + LBL + PAD)), (24, 24, 28))
dr = ImageDraw.Draw(sheet)
for i, d in enumerate(ids):
    x = PAD + (i % cols) * (TW + PAD); y = PAD + (i // cols) * (TH + LBL + PAD)
    sheet.paste(SHOTS[d["id"]].resize((TW, TH), 1), (x, y + LBL))
    dr.text((x, y + 2), d["id"], fill=(242, 214, 75), font=fnt("semi", 13))
sheet.save(OUT / "gallery-all.jpg", quality=86)

# ---- hero banner 1280x640 ----
hero = Image.new("RGB", (1280, 640), (14, 14, 18))
hx = ImageDraw.Draw(hero)
for i in range(640):
    hx.line([(0, i), (1280, i)], fill=(14 + int(8 * i / 640), 14 + int(6 * i / 640), 18 + int(14 * i / 640)))
hx.text((56, 130), "VIRAL VIDEO", fill=(242, 214, 75), font=fnt("display", 78))
hx.text((56, 210), "EDITOR", fill=(255, 255, 255), font=fnt("display", 78))
hx.text((58, 330), "80 motion-graphics templates", fill=(255, 255, 255), font=fnt("semi", 28))
hx.text((58, 372), "storyboard → approval → local render", fill=(200, 200, 210), font=fnt("med", 23))
hx.text((58, 410), "captions in English · Hindi · Hinglish", fill=(200, 200, 210), font=fnt("med", 23))
hx.text((58, 448), "FFmpeg · libass · Pillow · faster-whisper", fill=(140, 140, 150), font=fnt("med", 21))
for i, (k, dy) in enumerate((("kt-10", 0), ("ci-08", 40), ("ex-01", 80))):
    fr = SHOTS[k].resize((225, 400), 2)
    x = 600 + i * 225; y = 80 + dy
    card = Image.new("RGBA", (245, 420), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([10, 10, 235, 410], radius=22, fill=(0, 0, 0, 150))
    card.paste(fr, (10, 10))
    mask = Image.new("L", card.size, 0); ImageDraw.Draw(mask).rounded_rectangle([10, 10, 235, 410], radius=22, fill=255)
    card.putalpha(mask); hero.paste(card, (x, y), card)
hero.save(OUT / "hero.png")

# ---- animated GIF demos from final-quality renders ----
def gif(src, name, w=360, fps=10, t0=0.0, length=None):
    dur = duration(src); length = length or dur
    pal = OUT / f"{name}.palette.png"
    vf = f"fps={fps},scale={w}:-2:flags=lanczos"
    subprocess.run([FF, "-v", "error", "-y", "-ss", str(t0), "-t", str(length), "-i", str(src), "-vf", vf + ",palettegen=max_colors=128:stats_mode=diff", pal], check=True)
    subprocess.run([FF, "-v", "error", "-y", "-ss", str(t0), "-t", str(length), "-i", str(src), "-i", str(pal), "-lavfi", vf + "[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4", "-loop", "0", str(OUT / f"{name}.gif")], check=True)
    pal.unlink()


for src, name in (("kt01_gaming_9x16", "demo-word-impact"), ("ci02_tutorial_9x16", "demo-chapter-card"), ("renderer_proof", "demo-pipeline-proof"), ("ci-08", "demo-day-counter"), ("kt-10", "demo-pixel-type")):
    if src in FIN and FIN[src].exists():
        gif(FIN[src], name, 360 if src != "renderer_proof" else 300)
for p in sorted(OUT.iterdir()):
    print(f"{p.name:40s} {p.stat().st_size / 1e6:5.2f} MB")

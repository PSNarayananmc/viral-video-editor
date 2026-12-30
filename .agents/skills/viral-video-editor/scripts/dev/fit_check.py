"""Render templates at their reference's aspect and stack reference hold-frame vs ours. Usage: fit_check.py <out.jpg> <id> ..."""
import glob, io, json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W = Path(__file__).resolve().parents[2]; SK = W / ".agents/skills/viral-video-editor"; OUT = Path("/tmp/fit"); OUT.mkdir(exist_ok=True)
FF = "/usr/bin/ffmpeg"; FP = "/usr/bin/ffprobe"
G = json.load(open(SK / "docs/research/reference_geometry.json")); MEAS = json.load(open(SK / "docs/research/preview_measurements.json"))
designs = {json.load(open(p))["id"]: p for p in glob.glob(str(SK / "templates/*/*.json")) if not p.endswith("schema.json") and ".content." not in p}
env = dict(os.environ, VVE_HOME="/tmp/vve-home", VVE_FFMPEG=FF, VVE_FFPROBE=FP, FONTCONFIG_FILE="/tmp/vve-home/fonts.conf", PYTHONPATH=str(SK / "scripts"))
font = ImageFont.truetype("/tmp/vve-home/fonts/Poppins-SemiBold.ttf", 15)
def grab(path, t, w=None):
    vf = f"scale={w}:-2" if w else "null"
    o = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(o)).convert("RGB") if o else None
def dur(p): return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip() or 4)
sheet, ids = sys.argv[1], sys.argv[2:]; tiles = []
for tid in ids:
    d = designs[tid]; design = json.load(open(d)); ex = SK / "templates/examples" / (f"{tid}.content.json" if (SK / "templates/examples" / f"{tid}.content.json").exists() else glob.glob(str(SK / "templates/examples" / f"{tid}.content.*.json"))[0].split("/")[-1])
    titles = {t.lower() for t in design["reference"]["titles"]}; ref = next((v for v in G.values() if v.get("title", "").lower() in titles), None)
    vertical = bool(ref and ref["size"][0] < ref["size"][1])
    mp4 = OUT / f"{tid}.mp4"
    r = subprocess.run([sys.executable, "-m", "vve", "render", "--template", str(d), "--content", str(ex), "--input", str(W / "download/phase3/fixture.mp4"), "--output", str(mp4), "--preview", "--aspect", "9:16" if vertical else "16:9"], cwd=str(SK / "scripts"), env=env, capture_output=True, text=True)
    ours = grab(mp4, dur(mp4) * 0.78) if r.returncode == 0 else None
    refimg = None
    if ref:
        rp = Path("/tmp/ref") / (ref["url"].rstrip("/").split("-")[-1] + ".mp4")
        if rp.exists(): refimg = grab(rp, dur(rp) * 0.78)
    H = 300
    a = refimg.resize((int(refimg.width * H / refimg.height), H)) if refimg else Image.new("RGB", (40, H), (255, 0, 255))
    b = ours.resize((int(ours.width * H / ours.height), H)) if ours else Image.new("RGB", (40, H), (255, 0, 255))
    tiles.append((tid, design["name"], a, b, r.stderr.strip()[-120:] if r.returncode else ""))
Wd = max(t[2].width + t[3].width + 40 for t in tiles) + 10; Hd = sum(t[2].height + 30 for t in tiles) + 10
img = Image.new("RGB", (Wd, Hd), (30, 30, 30)); dr = ImageDraw.Draw(img); y = 5
for tid, name, a, b, err in tiles:
    dr.text((6, y), f"{tid} {name}   reference →", fill=(255, 255, 0), font=font); dr.text((16 + a.width, y + 90), "→", fill=(255, 255, 255), font=font)
    img.paste(a, (6, y + 24)); img.paste(b, (26 + a.width, y + 24))
    if err: dr.text((26 + a.width + b.width, y + 24), err, fill=(255, 120, 120), font=font)
    y += a.height + 30
img.save(sheet, quality=86); print("sheet", sheet, img.size)

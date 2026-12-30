"""Side-by-side sheets: MotionVid reference hold frame (research only, never committed) beside OUR preview at
the same aspect. Uses download/phase3/preview/<id>_<16x9|9x16>.mp4 and /tmp/ref/<catalog-id>.mp4.
Usage: fit_sheet.py <out-dir>   -> compare_1.jpg … compare_8.jpg (10 templates each)."""
import glob, io, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W = Path(__file__).resolve().parents[2]; SK = W / ".agents/skills/viral-video-editor"; OUT = Path(__import__("sys").argv[1]); OUT.mkdir(parents=True, exist_ok=True)
PV = W / "download/phase3/preview"; REF = Path("/tmp/ref")
G = json.load(open(SK / "docs/research/reference_geometry.json"))
CAT = {t["title"].strip().lower(): t for t in json.load(open(SK / "docs/research/motionvid_catalog.json"))["templates"]}
SHOT_T = {"dc-01": 2.6, "dc-02": 3.6, "dc-08": 1.6, "dc-09": 1.4, "dc-10": 1.0, "pc-02": 2.5, "pc-04": 4.0, "pc-06": 2.0, "sm-02": 2.6, "sm-03": 3.5, "sm-04": 1.5, "sm-05": 4.0, "sm-06": 3.5,
          "tr-01": 0.25, "tr-02": 0.9, "tr-03": 0.2, "tr-04": 0.1, "tr-05": 0.2, "tr-06": 0.25, "tr-07": 0.15, "tr-08": 2.0, "ci-01": 3.5, "ci-04": 4.0, "ci-06": 3.5, "kt-02": 1.0, "kt-04": 3.6, "kt-05": 3.5,
          "kt-07": 3.5, "in-03": 3.2, "in-04": 4.5, "st-07": 4.0, "ed-02": 4.0, "ed-06": 1.2, "gm-01": 2.0, "gm-06": 1.8, "ex-03": 3.5}
font = ImageFont.truetype("/tmp/vve-home/fonts/Poppins-SemiBold.ttf", 14)
def grab(path, t, w=None):
    vf = f"scale={w}:-2" if w else "null"
    o = subprocess.run(["/usr/bin/ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(o)).convert("RGB") if o else None
def dur(p): return float(subprocess.run(["/usr/bin/ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip() or 4)
ORDER = ["kt", "dc", "ci", "tr", "st", "gm", "pc", "ed", "sm", "in", "mi", "ex", "li"]
designs = []
for p in glob.glob(str(SK / "templates/*/*.json")):
    if p.endswith("schema.json") or ".content." in p: continue
    designs.append(json.load(open(p)))
designs.sort(key=lambda d: (ORDER.index(d["id"][:2]), d["id"]))
rows = []
for d in designs:
    tid = d["id"]
    titles = {t.lower() for t in d["reference"]["titles"]}
    ref = next((v for v in G.values() if v.get("title", "").lower() in titles), None)
    refimg = None
    if ref:
        cat = CAT.get(ref["title"].lower())
        rp = REF / f"{cat['id']}.mp4" if cat else None
        if rp and rp.exists():
            refimg = grab(rp, dur(rp) * 0.78)
    asp = "9x16" if (ref and ref["size"][0] < ref["size"][1]) else "16x9"
    src = PV / f"{tid}_{asp}.mp4"
    if not src.exists(): src = PV / f"{tid}_9x16.mp4"; asp = "9x16"
    ours = grab(src, min(dur(src) - 0.05, SHOT_T.get(tid, dur(src) * 0.78))) if src.exists() else None
    H = 250
    a = refimg.resize((int(refimg.width * H / refimg.height), H)) if refimg else Image.new("RGB", (300, H), (40, 40, 40))
    b = ours.resize((int(ours.width * H / ours.height), H)) if ours else Image.new("RGB", (300, H), (255, 0, 255))
    label = ref["title"] if ref else (("Alight Motion preset: " + d["reference"]["titles"][0]) if str(d["reference"].get("site", "")).startswith("Alight") else "independent design (no reference)")
    rows.append((tid, d["name"], label, a, b))
per = 10
for n in range(0, len(rows), per):
    chunk = rows[n:n + per]
    Wd = max(r[3].width + r[4].width + 60 for r in chunk) + 10; Hd = sum(30 + r[3].height + 10 for r in chunk) + 10
    img = Image.new("RGB", (Wd, Hd), (30, 30, 30)); dr = ImageDraw.Draw(img); y = 5
    for tid, name, rtitle, a, b in chunk:
        dr.text((6, y), f"{tid} {name}   —   MotionVid reference: {rtitle}   |   ours (same aspect)", fill=(255, 255, 0), font=font)
        img.paste(a, (6, y + 24)); img.paste(b, (26 + a.width, y + 24)); y += 30 + a.height + 10
    img.save(OUT / f"compare_{n // per + 1}.jpg", quality=86)
    print(OUT / f"compare_{n // per + 1}.jpg", img.size)

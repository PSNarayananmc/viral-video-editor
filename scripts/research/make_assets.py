"""Build the repository's visual assets from OUR OWN preview renders (never from reference frames):
  templates/previews/<id>.jpg + <id>.gif   one still + one animated preview per template (what the
                                            agent looks at when it picks a template)
  templates/index.json                      id -> name, category, description, reference, preview files
  assets/hero.png, gallery-<category>.jpg, gallery-all.jpg, demo-*.gif, pipeline.svg
Usage: make_assets.py <repo-dir>   (system python + /usr/bin/ffmpeg; fonts in /tmp/vve-home)"""
import glob
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = Path(__file__).resolve().parents[2]
SK = W / ".agents/skills/viral-video-editor"
PV = W / "download/phase3/preview"
REPO = Path(sys.argv[1])
ASSETS = REPO / "assets"; PREV = SK / "templates/previews"
ASSETS.mkdir(parents=True, exist_ok=True); PREV.mkdir(parents=True, exist_ok=True)
FF, FP = "/usr/bin/ffmpeg", "/usr/bin/ffprobe"
FD = Path("/tmp/vve-home/fonts")
FONT = {"display": str(FD / "Anton-Regular.ttf"), "semi": str(FD / "Poppins-SemiBold.ttf"), "bold": str(FD / "Poppins-Bold.ttf"), "med": str(FD / "Inter-Medium.ttf")}
ORDER = ["kinetic-typography", "dynamic-captions", "cinematic", "transitions", "documentary-storytelling", "gaming-esports", "podcast", "educational", "social-media", "infographics", "minimalist", "experimental", "long-form-intros"]
CAT_TITLE = {"kinetic-typography": "Kinetic typography", "dynamic-captions": "Dynamic captions", "cinematic": "Cinematic", "transitions": "Transitions", "documentary-storytelling": "Documentary & storytelling",
             "gaming-esports": "Gaming & esports", "podcast": "Podcast", "educational": "Educational", "social-media": "Social media", "infographics": "Infographics", "minimalist": "Minimalist", "experimental": "Experimental", "long-form-intros": "Long-form intros (Alight Motion pack)"}
# frame that shows the finished state best (seconds); default = 78 % of the duration
SHOT_T = {"dc-01": 2.6, "dc-02": 3.6, "dc-08": 1.6, "dc-09": 1.4, "dc-10": 1.0, "pc-02": 2.5, "pc-04": 4.0, "pc-06": 2.0, "sm-02": 2.6, "sm-03": 3.5, "sm-04": 1.5,
          "sm-05": 4.0, "sm-06": 3.5, "tr-01": 0.25, "tr-02": 0.9, "tr-03": 0.2, "tr-04": 0.1, "tr-05": 0.2, "tr-06": 0.25, "tr-07": 0.15, "tr-08": 2.0,
          "ci-01": 3.5, "ci-04": 4.0, "ci-06": 3.5, "kt-01": 3.8, "kt-02": 1.0, "kt-04": 3.6, "kt-05": 3.5, "kt-07": 3.5, "in-03": 3.2, "in-04": 4.5, "st-07": 4.0, "ed-02": 4.0, "ed-06": 2.4,
          "gm-01": 2.0, "gm-06": 1.8, "ex-03": 3.5, "li-01": 2.5, "li-02": 3.0, "li-03": 2.6, "li-04": 2.9, "li-05": 2.0, "li-06": 2.0, "dc-11": 1.8,
          "dc-12": 4.6, "tr-09": 0.12, "tr-10": 0.27, "tr-11": 0.7}


def fnt(kind, size):
    return ImageFont.truetype(FONT[kind], size)


def grab(path, t, w=None):
    vf = f"scale={w}:-2" if w else "null"
    o = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(o)).convert("RGB") if o else Image.new("RGB", (640, 360), (40, 40, 40))


def duration(path):
    return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip() or 4)


def gif(src, dest, w=320, fps=10):
    vf = f"fps={fps},scale={w}:-2:flags=lanczos"
    pal = dest.with_suffix(".palette.png")
    subprocess.run([FF, "-v", "error", "-y", "-i", str(src), "-vf", vf + ",palettegen=max_colors=96:stats_mode=diff", str(pal)], check=True)
    subprocess.run([FF, "-v", "error", "-y", "-i", str(src), "-i", str(pal), "-lavfi", vf + "[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle", "-loop", "0", str(dest)], check=True)
    pal.unlink()


designs = []
for p in glob.glob(str(SK / "templates/*/*.json")):
    if p.endswith("schema.json") or ".content." in p:
        continue
    d = json.load(open(p)); d["_path"] = "templates/" + p.split("templates/")[-1]
    designs.append(d)
designs.sort(key=lambda d: (ORDER.index(d["category"]) if d["category"] in ORDER else 99, d["id"]))

# ---- per-template still + gif + index ----
index, SHOTS, GEO = [], {}, {}
for d in designs:
    tid = d["id"]
    src = PV / f"{tid}_16x9.mp4"
    asp = "16:9"
    if not src.exists():
        src = PV / f"{tid}_9x16.mp4"; asp = "9:16"
    if not src.exists():
        print("missing preview", tid); continue
    dur = duration(src)
    t = min(dur - 0.05, SHOT_T.get(tid, dur * 0.78))
    still = grab(src, t)
    w = 640 if asp == "16:9" else 360
    still = still.resize((w, int(w * still.height / still.width)), 1)
    still.save(PREV / f"{tid}.jpg", quality=84)
    gif(src, PREV / f"{tid}.gif")
    SHOTS[tid] = (grab(src, t, 320 if asp == "16:9" else 180), asp)
    GEO[tid] = asp
    index.append({"id": tid, "name": d["name"], "category": d["category"], "description": d["description"], "niches": d.get("niches", []),
                  "aspects": d.get("aspects", ["9:16"]), "preview_aspect": asp, "still": f"templates/previews/{tid}.jpg", "gif": f"templates/previews/{tid}.gif",
                  "design": d["_path"], "content_fields": [k for k in d["content_schema"].get("properties", {}) if k not in ("template_id", "topic", "language", "colors")],
                  "reference": d.get("reference", {})})
json.dump(index, open(SK / "templates/index.json", "w"), indent=1, ensure_ascii=False)
print("index", len(index))

# ---- per-category gallery sheets (16:9 tiles, id + name) ----
for cat in ORDER:
    rows = [d for d in designs if d["category"] == cat and d["id"] in SHOTS]
    if not rows:
        continue
    TW, TH, PAD, LBL = 400, 225, 14, 30
    cols = min(4, len(rows)); rws = (len(rows) + cols - 1) // cols
    sheet = Image.new("RGB", (PAD + cols * (TW + PAD), 56 + rws * (TH + LBL + PAD)), (22, 22, 27))
    dr = ImageDraw.Draw(sheet)
    dr.text((PAD, 14), f"{CAT_TITLE.get(cat, cat)}  ·  {len(rows)} templates", fill=(255, 255, 255), font=fnt("semi", 26))
    for i, d in enumerate(rows):
        x = PAD + (i % cols) * (TW + PAD); y = 56 + (i // cols) * (TH + LBL + PAD)
        im, asp = SHOTS[d["id"]]
        im = im.resize((TW, TH), 1) if asp == "16:9" else im.resize((int(TH * 9 / 16), TH), 1)
        sheet.paste(im, (x + (TW - im.width) // 2, y + LBL))
        dr.text((x, y + 4), f"{d['id']}  {d['name']}", fill=(242, 214, 75), font=fnt("semi", 16))
    sheet.save(ASSETS / f"gallery-{cat}.jpg", quality=86, optimize=True)

ids = [d for d in designs if d["id"] in SHOTS]
TW, TH, PAD, LBL = 200, 113, 8, 20
cols = 8; rws = (len(ids) + cols - 1) // cols
sheet = Image.new("RGB", (PAD + cols * (TW + PAD), PAD + rws * (TH + LBL + PAD)), (22, 22, 27))
dr = ImageDraw.Draw(sheet)
for i, d in enumerate(ids):
    x = PAD + (i % cols) * (TW + PAD); y = PAD + (i // cols) * (TH + LBL + PAD)
    im, asp = SHOTS[d["id"]]
    sheet.paste(im.resize((TW, TH), 1), (x, y + LBL))
    dr.text((x, y + 1), f"{d['id']} {d['name']}", fill=(242, 214, 75), font=fnt("semi", 12))
sheet.save(ASSETS / "gallery-all.jpg", quality=86, optimize=True)

# ---- hero banner 1600x800: title (left) + a collage of our own frames (right) ----
hero = Image.new("RGB", (1600, 800), (12, 12, 16))
hx = ImageDraw.Draw(hero)
for i in range(800):
    hx.line([(0, i), (1600, i)], fill=(12 + int(10 * i / 800), 12 + int(8 * i / 800), 16 + int(20 * i / 800)))
hx.text((70, 150), "VIRAL VIDEO", fill=(242, 214, 75), font=fnt("display", 92))
hx.text((70, 250), "EDITOR", fill=(255, 255, 255), font=fnt("display", 92))
hx.text((74, 400), "91 motion-graphics templates,", fill=(255, 255, 255), font=fnt("semi", 28))
hx.text((74, 440), "MotionVid catalogue + owner's AM pack + Creator Edit Kit", fill=(255, 255, 255), font=fnt("semi", 28))
hx.text((74, 494), "transcribe → storyboard → approval → local render → verify", fill=(205, 205, 215), font=fnt("med", 23))
hx.text((74, 532), "captions in English · Hindi · Hinglish", fill=(205, 205, 215), font=fnt("med", 23))
hx.text((74, 570), "FFmpeg · libass · Pillow · faster-whisper — no cloud AI", fill=(150, 150, 160), font=fnt("med", 21))
hx.text((74, 640), "antigravity · claude code · codex skill", fill=(120, 120, 130), font=fnt("med", 21))
hx.text((74, 672), ".agents/skills/viral-video-editor", fill=(120, 120, 130), font=fnt("med", 21))
CW, CH = 380, 214
for k, x, y, rot in (("dc-12", 780, 60, -4), ("gm-02", 1110, 250, 3), ("li-01", 760, 430, -2), ("tr-09", 1130, 530, 4), ("st-03", 900, 230, 2)):
    if k not in SHOTS:
        continue
    fr, asp = SHOTS[k]
    fr = fr.resize((CW, CH), 2) if asp == "16:9" else fr.resize((int(CH * 9 / 16), CH), 2)
    card = Image.new("RGBA", (fr.width + 24, fr.height + 24), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=18, fill=(255, 255, 255, 235))
    card.paste(fr, (12, 12))
    card = card.rotate(rot, resample=Image.BICUBIC, expand=True)
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0)); ImageDraw.Draw(shadow).rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=18, fill=(0, 0, 0, 120))
    hero.paste(shadow.filter(ImageFilter.GaussianBlur(16)), (x + 6, y + 14), shadow)
    hero.paste(card, (x, y), card)
hero.save(ASSETS / "hero.png", optimize=True)

# ---- demo gifs (our renders) ----
for tid, name in (("dc-12", "demo-kit-captions"), ("tr-09", "demo-white-flash"), ("kt-01", "demo-word-impact"), ("dc-01", "demo-captions"), ("ci-02", "demo-chapter-card"), ("gm-02", "demo-flight-card"), ("st-03", "demo-map")):
    src = PV / f"{tid}_16x9.mp4"
    if src.exists():
        gif(src, ASSETS / f"{name}.gif", 420, 12)

# ---- pipeline diagram (SVG, hand-written) ----
steps = [("1", "Transcribe", "faster-whisper\nword timestamps"), ("2", "Analyse", "pace · pauses\nkeywords · hooks"), ("3", "Faces", "YuNet boxes\nsafe zones"), ("4", "Pick templates", "look at the\npreviews"), ("5", "Storyboard", "edit-plan.json\n+ markdown"),
         ("6", "Approve", "user says yes\n(hash sealed)"), ("7", "Render", "ASS · Pillow · FFmpeg\nper scene"), ("8", "Verify", "codec · drift\nloudness"), ("9", "Deliver", "output/<video>/\nmp4 + srt + plan")]
sw, sh, gap = 150, 120, 22
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{len(steps) * (sw + gap) + gap}" height="210" viewBox="0 0 {len(steps) * (sw + gap) + gap} 210">',
       '<rect width="100%" height="100%" rx="18" fill="#15151b"/>']
for i, (n, title, sub) in enumerate(steps):
    x = gap + i * (sw + gap)
    fill = "#2a2410" if n == "6" else "#1f1f28"; stroke = "#f2d64b" if n == "6" else "#34344a"
    svg.append(f'<rect x="{x}" y="40" width="{sw}" height="{sh}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    svg.append(f'<circle cx="{x + 24}" cy="{64}" r="15" fill="#f2d64b"/><text x="{x + 24}" y="{70}" font-family="Inter, Arial, sans-serif" font-size="15" font-weight="700" fill="#111" text-anchor="middle">{n}</text>')
    svg.append(f'<text x="{x + 46}" y="{70}" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="600" fill="#fff">{title}</text>')
    for j, line in enumerate(sub.split("\n")):
        svg.append(f'<text x="{x + 16}" y="{104 + j * 20}" font-family="Inter, Arial, sans-serif" font-size="13" fill="#b9b9c6">{line}</text>')
    if i < len(steps) - 1:
        svg.append(f'<path d="M{x + sw + 3} 100 H{x + sw + gap - 6} l-6 -5 m6 5 l-6 5" stroke="#6a6a80" stroke-width="2" fill="none"/>')
svg.append('</svg>')
(ASSETS / "pipeline.svg").write_text("\n".join(svg))

total = 0
for p in sorted(ASSETS.iterdir()):
    total += p.stat().st_size; print(f"{p.name:44s} {p.stat().st_size / 1e6:6.2f} MB")
print("previews:", len(list(PREV.glob('*.jpg'))), "jpg,", len(list(PREV.glob('*.gif'))), "gif,", round(sum(q.stat().st_size for q in PREV.glob('*.gif')) / 1e6, 1), "MB gif")

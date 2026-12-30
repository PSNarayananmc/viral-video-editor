"""Download the public preview of every reference in TEMPLATE_MAP.md and build per-category
contact sheets + automatic measurements (background colour, light/dark, ink extent over time).

Previews are untrusted data: they go to /tmp/ref (own directory) and are only decoded by ffmpeg.
Usage: batch_probe.py [--only id,id]   (run with the skill venv python)
"""
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SK = ROOT / ".agents/skills/viral-video-editor"
CAT = json.load(open(SK / "docs/research/motionvid_catalog.json"))["templates"]
BY_TITLE = {t["title"].strip().lower(): t for t in CAT}
ROWS = []
for line in open(SK / "docs/TEMPLATE_MAP.md"):
    m = re.match(r"\| (kt|dc|ci|tr|st|gm|pc|ed|sm|in|mi|ex)-(\d\d) \| ([a-z0-9-]+) \| (.*?) \| (.*?) \| [ETX] \|", line)
    if m:
        ROWS.append({"id": f"{m[1]}-{m[2]}", "name": m[3], "desc": m[4], "refs": [r.strip() for r in m[5].split(";") if r.strip()]})
FF = str(Path.home() / ".local/share/viral-video-editor/bin/ffmpeg") if (Path.home() / ".local/share/viral-video-editor/bin/ffmpeg").exists() else "/usr/bin/ffmpeg"
REF = Path("/tmp/ref"); REF.mkdir(exist_ok=True)
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None


def fetch(title):
    t = BY_TITLE.get(title.lower())
    if not t:
        cands = [c for k, c in BY_TITLE.items() if title.lower() in k]
        t = cands[0] if cands else None
    if not t or not t.get("preview_video_url"):
        return None
    p = REF / f"{t['id']}.mp4"
    if not p.exists():
        req = urllib.request.Request(t["preview_video_url"], headers={"User-Agent": "Mozilla/5.0 (research; contact: local)"})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    t["local"] = str(p)
    return t


def frames(path, n=6, w=200):
    dur = float(subprocess.run([str(Path(FF).with_name("ffprobe")), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip() or 4)
    ts = [dur * (i + 0.5) / n for i in range(n)]
    out = []
    for t in ts:
        r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                           capture_output=True)
        try:
            out.append((t, Image.open(__import__("io").BytesIO(r.stdout)).convert("RGB")))
        except Exception:
            out.append((t, Image.new("RGB", (w, int(w * 9 / 16)), (255, 0, 255))))
    return dur, out


def measure(path):
    """Per 0.1 s: ink bbox of pixels that differ strongly from the border colour."""
    w = 160
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-vf", f"fps=10,scale={w}:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    h = 128 if len(raw) % (w * 128 * 3) == 0 and len(raw) // (w * 3 * 128) > 0 else None
    sizes = [(hh) for hh in (90, 128, 160, 284) if len(raw) % (w * hh * 3) == 0]
    if not sizes:
        return {}
    h = sizes[0]
    n = len(raw) // (w * h * 3)
    samples = []
    for f in range(n):
        im = Image.frombytes("RGB", (w, h), raw[f * w * h * 3:(f + 1) * w * h * 3])
        px = im.load()
        border = [px[x, y] for x in range(0, w, 8) for y in (1, h - 2)] + [px[x, y] for y in range(0, h, 8) for x in (1, w - 2)]
        bg = tuple(sorted(c[i] for c in border)[len(border) // 2] for i in range(3))
        xs, ys = [], []
        for y in range(0, h, 2):
            for x in range(0, w, 2):
                p = px[x, y]
                if abs(p[0] - bg[0]) + abs(p[1] - bg[1]) + abs(p[2] - bg[2]) > 150:
                    xs.append(x); ys.append(y)
        bbox = [min(xs) / w, min(ys) / h, max(xs) / w, max(ys) / h] if xs else None
        samples.append({"t": round(f / 10, 1), "bg": bg, "ink": round(len(xs) / (w * h / 4), 3), "bbox": [round(v, 2) for v in bbox] if bbox else None})
    return {"bg_mid": samples[len(samples) // 2]["bg"], "light": sum(samples[len(samples) // 2]["bg"]) / 3 > 128, "samples": samples}


import glob as _g
_fontfile = next(iter(_g.glob('/tmp/vve-home/fonts/Poppins-SemiBold.ttf') + _g.glob(str(Path.home() / '.local/share/viral-video-editor/fonts/Poppins*SemiBold*.ttf'))), None)
font = ImageFont.truetype(_fontfile, 12) if _fontfile else ImageFont.load_default()
out_path = SK / "docs/research/preview_measurements.json"
MEAS = json.load(open(out_path)) if out_path.exists() else {}
by_cat = {}
missing = []
for r in ROWS:
    if ONLY and r["id"] not in ONLY:
        continue
    refs = []
    for title in r["refs"]:
        if title.lower().startswith("independent"):
            continue
        t = fetch(title)
        if t:
            refs.append(t)
        else:
            missing.append((r["id"], title))
    r["refs_resolved"] = refs
    by_cat.setdefault(r["id"].split("-")[0], []).append(r)
    for t in refs:
        if t["id"] not in MEAS or "--only" in sys.argv:
            MEAS[t["id"]] = {"title": t["title"], "url": t["url"], "duration": frames(t["local"], 1)[0], **measure(t["local"])}
json.dump(MEAS, open(out_path, "w"), indent=0)
print("measured", len(MEAS), "previews; unresolved references:", missing)

sheet_dir = Path("/tmp/sheets"); sheet_dir.mkdir(exist_ok=True)
for cat, rows in by_cat.items():
    W, CW, CH, LH = 1260, 200, 113, 16
    sheet = Image.new("RGB", (W, LH + len(rows) * (CH + 4)), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(rows):
        y = LH + i * (CH + 4)
        label = f'{r["id"]} {r["name"]} — ' + (" / ".join(t["title"] for t in r["refs_resolved"]) or "no reference")
        d.text((4, y + 2), label[:110], fill=(255, 255, 0), font=font)
        for j, t in enumerate(r["refs_resolved"][:1] if len(r["refs_resolved"]) > 1 and len(rows) > 8 else r["refs_resolved"][:2]):
            _, fr = frames(t["local"], 6 if j == 0 else 3, CW if j == 0 else CW // 2)
            for k, (_, im) in enumerate(fr):
                sheet.paste(im, (k * (CW + 2) + j * 0, y + LH)) if j == 0 else sheet.paste(im.resize((CW // 2, int(CW // 2 * 9 / 16))), (k * (CW // 2 + 2) + 6 * (CW + 2), y + LH))
    sheet.save(sheet_dir / f"{cat}.jpg", quality=85)
print("sheets:", sorted(p.name for p in sheet_dir.glob("*.jpg")))


# ---- full-resolution geometry at the hold frame: ink bbox, background colour, palette ----
def geometry(path):
    import io
    dur = frames(path, 1)[0]
    r = subprocess.run([FF, "-v", "error", "-ss", f"{dur * 0.78:.3f}", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
    w, h = im.size
    small = im.resize((320, int(320 * h / w)))
    px = small.load()
    border = [px[x, y] for x in range(0, small.width, 4) for y in (0, 1, small.height - 2, small.height - 1)] + [px[x, y] for y in range(0, small.height, 4) for x in (0, 1, small.width - 2, small.width - 1)]
    bg = tuple(sorted(c[i] for c in border)[len(border) // 2] for i in range(3))
    q = im.quantize(colors=6, method=2).convert("RGB")
    counts = {}
    for c in q.getdata():
        counts[c] = counts.get(c, 0) + 1
    pal = sorted(counts.items(), key=lambda kv: -kv[1])
    xs, ys = [], []
    for y in range(0, small.height, 2):
        for x in range(0, small.width, 2):
            p = px[x, y]
            if abs(p[0] - bg[0]) + abs(p[1] - bg[1]) + abs(p[2] - bg[2]) > 160:
                xs.append(x); ys.append(y)
    bbox = [round(min(xs) / small.width, 4), round(min(ys) / small.height, 4), round(max(xs) / small.width, 4), round(max(ys) / small.height, 4)] if xs else None
    ink_rgb = None
    if xs:
        im2 = im.resize((small.width, small.height)).load()
        samp = [im2[x, y] for y in range(0, small.height, 2) for x in range(0, small.width, 2) if abs(im2[x, y][0] - bg[0]) + abs(im2[x, y][1] - bg[1]) + abs(im2[x, y][2] - bg[2]) > 160]
        bright = max(samp, key=lambda c: sum(c)); dark = min(samp, key=lambda c: sum(c))
        ink_rgb = {"bright": "#%02X%02X%02X" % bright, "dark": "#%02X%02X%02X" % dark}
    return {"size": [w, h], "hold_t": round(dur * 0.78, 2), "bg": "#%02X%02X%02X" % bg,
            "palette": ["#%02X%02X%02X" % c for c, _ in pal], "ink_bbox": bbox, "ink_share": round(len(xs) / (small.width * small.height / 4), 4), "ink": ink_rgb}


GEOM = SK / "docs/research/reference_geometry.json"
g = json.load(open(GEOM)) if GEOM.exists() else {}
for r in ROWS:
    for t in r.get("refs_resolved", []):
        if t["id"] not in g:
            g[t["id"]] = {"title": t["title"], "url": t["url"], **geometry(t["local"])}
json.dump(g, open(GEOM, "w"), indent=0, ensure_ascii=False)
print("geometry", len(g))

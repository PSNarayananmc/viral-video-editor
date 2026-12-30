#!/usr/bin/env python3
"""Research helper: build labelled contact sheets (N frames per template) from
downloaded public preview videos, then tile them into per-category montages
so the animation sequence of each reference can be inspected visually.

Requires: ffmpeg/ffprobe on PATH, Pillow.
Output: <out>/sheets/<id>.jpg (one row of frames), <out>/montages/<category>-NN.jpg
"""
import argparse
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

FRAMES = 6
CELL_H = 112          # frame cell height
LABEL_W = 230         # label column width
ROWS = 8              # templates per montage


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "ffmpeg failed")
    return r.stdout


def probe(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
               "stream=width,height,r_frame_rate:format=duration", "-of", "json", path])
    j = json.loads(out)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(j["format"]["duration"]), float(num) / float(den)


def sheet_row(path, dest, dur):
    fps = FRAMES / max(dur, 0.2)
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf",
         f"fps={fps:.5f},scale=-2:{CELL_H},pad=iw+4:ih:0:0:black,tile={FRAMES}x1:padding=2:color=black",
         "-frames:v", "1", "-q:v", "3", dest])


def main():
    p = argparse.ArgumentParser(description="Build contact-sheet montages from preview videos.")
    p.add_argument("--previews", required=True, help="directory containing manifest.json")
    p.add_argument("--out", required=True)
    p.add_argument("--categories", default="", help="comma list (default all)")
    a = p.parse_args()
    man = json.load(open(os.path.join(a.previews, "manifest.json"), encoding="utf-8"))
    want = {c.strip() for c in a.categories.split(",") if c.strip()}
    sd = os.path.join(a.out, "sheets"); md = os.path.join(a.out, "montages")
    os.makedirs(sd, exist_ok=True); os.makedirs(md, exist_ok=True)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    by_cat, meta = {}, {}
    for m in man:
        if not m["status"] or m["status"].startswith("failed"):
            continue
        cat = sorted(m["categories"])[0] if m["categories"] else "uncategorized"
        if want and cat not in want:
            continue
        row = os.path.join(sd, m["id"] + ".jpg")
        try:
            w, h, dur, fps = probe(m["file"])
            if not os.path.exists(row):
                sheet_row(m["file"], row, dur)
            meta[m["id"]] = {"w": w, "h": h, "dur": round(dur, 2), "fps": round(fps, 2), "title": m["title"],
                             "href": m["href"], "categories": m["categories"]}
        except Exception as e:
            print("  skip", m["title"], "->", e)
            continue
        by_cat.setdefault(cat, []).append(m["id"])
    report = {}
    for cat, ids in by_cat.items():
        ids.sort(key=lambda i: meta[i]["title"])
        cellw = (CELL_H * 16 // 9 + 6) * FRAMES
        for n in range(0, len(ids), ROWS):
            chunk = ids[n:n + ROWS]
            img = Image.new("RGB", (LABEL_W + cellw, (CELL_H + 6) * len(chunk)), (24, 24, 24))
            dr = ImageDraw.Draw(img)
            for r, tid in enumerate(chunk):
                mt = meta[tid]
                y = r * (CELL_H + 6)
                dr.text((6, y + 8), f"{mt['title'][:34]}", fill=(255, 255, 255), font=font)
                dr.text((6, y + 26), f"{mt['w']}x{mt['h']} {mt['dur']}s", fill=(170, 170, 170), font=font)
                dr.text((6, y + 44), f"#{n + r + 1} {tid[:6]}", fill=(140, 140, 140), font=font)
                try:
                    im = Image.open(os.path.join(sd, tid + ".jpg")).convert("RGB")
                    img.paste(im, (LABEL_W, y))
                except Exception as e:
                    dr.text((LABEL_W + 10, y + 40), f"sheet error: {e}", fill=(255, 120, 120), font=font)
            name = f"{cat}-{n // ROWS + 1:02d}.jpg"
            img.save(os.path.join(md, name), quality=82)
            report.setdefault(cat, []).append({"montage": name, "ids": chunk})
        print(f"{cat:22s} {len(ids):3d} templates -> {math.ceil(len(ids)/ROWS)} montage(s)")
    json.dump({"meta": meta, "montages": report}, open(os.path.join(a.out, "sheets_index.json"), "w"), indent=1)
    print(f"total templates with sheets: {len(meta)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

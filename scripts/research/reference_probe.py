#!/usr/bin/env python3
"""Research helper: precise probe of public MotionVid preview videos.

For each template id: download the public preview MP4, decode every frame at
reduced width, measure per-frame change (animation events), sample the final
frame's dominant colours, and write a dense labelled contact sheet.

Output (per id): <out>/<id>.mp4, <out>/<id>.sheet.jpg, <out>/<id>.json
Research use only; previews and sheets are never shipped with the skill.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def decode(path, width):
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", path],
                                      capture_output=True, text=True).stdout)
    st = probe["streams"][0]
    num, den = map(int, st["r_frame_rate"].split("/"))
    fps = num / den
    h = int(round(int(st["height"]) * width / int(st["width"])))
    h -= h % 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={width}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(raw) // (width * h * 3)
    frames = np.frombuffer(raw[: n * width * h * 3], dtype=np.uint8).reshape(n, h, width, 3)
    return frames, fps, float(probe["format"]["duration"]), (int(st["width"]), int(st["height"]))


def main():
    p = argparse.ArgumentParser(description="Probe MotionVid preview videos (frames, timing, colours).")
    p.add_argument("--catalog", required=True)
    p.add_argument("--ids", required=True, help="comma-separated template ids")
    p.add_argument("--out", required=True)
    p.add_argument("--width", type=int, default=640)
    a = p.parse_args()
    cat = {t["id"]: t for t in json.load(open(a.catalog, encoding="utf-8"))["templates"]}
    os.makedirs(a.out, exist_ok=True)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    for tid in [x.strip() for x in a.ids.split(",") if x.strip()]:
        t = cat.get(tid)
        if not t:
            print("unknown id", tid, file=sys.stderr)
            return 2
        mp4 = os.path.join(a.out, tid + ".mp4")
        if not os.path.exists(mp4):
            req = urllib.request.Request(t["preview_video_url"], headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r, open(mp4, "wb") as f:
                f.write(r.read())
        frames, fps, dur, size = decode(mp4, a.width)
        diff = [0.0] + [float(np.abs(frames[i].astype(np.int16) - frames[i - 1]).mean()) for i in range(1, len(frames))]
        events = [round(i / fps, 3) for i, d in enumerate(diff) if d > 2.0]
        last_change = max([i for i, d in enumerate(diff) if d > 0.5] or [0])
        final = Image.fromarray(frames[-1]).convert("RGB").quantize(colors=8, method=Image.Quantize.MEDIANCUT)
        pal = final.getpalette()[:24]
        counts = sorted(final.getcolors(), reverse=True)
        palette = [{"hex": "#%02X%02X%02X" % tuple(pal[i * 3:i * 3 + 3]), "share": round(100 * c / (a.width * frames.shape[1]), 1)} for c, i in counts]
        # dense sheet: 12 evenly spaced frames
        idx = np.linspace(0, len(frames) - 1, 12).astype(int)
        cw, ch = 480, int(480 * frames.shape[1] / a.width)
        sheet = Image.new("RGB", (cw * 4, (ch + 22) * 3), (18, 18, 18))
        dr = ImageDraw.Draw(sheet)
        for k, i in enumerate(idx):
            x, y = (k % 4) * cw, (k // 4) * (ch + 22)
            sheet.paste(Image.fromarray(frames[i]).resize((cw, ch)), (x, y + 22))
            dr.text((x + 6, y + 3), f"t={i / fps:.2f}s", fill=(255, 255, 255), font=font)
        dr.text((cw * 2 + 20, 3), t["title"], fill=(255, 230, 120), font=font)
        sheet.save(os.path.join(a.out, tid + ".sheet.jpg"), quality=88)
        res = {"id": tid, "title": t["title"], "url": t["url"], "size": size, "fps": fps, "duration": dur, "frames": int(len(frames)),
               "final_palette": palette, "event_times_s": events, "last_change_s": round(last_change / fps, 3),
               "per_frame_diff": [round(d, 2) for d in diff]}
        json.dump(res, open(os.path.join(a.out, tid + ".json"), "w"), indent=1)
        print(f"{t['title'][:34]:34s} {size} {fps:g}fps {dur:.2f}s events@{events[:14]} last_change={last_change / fps:.2f}s palette={[c['hex'] for c in palette[:5]]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

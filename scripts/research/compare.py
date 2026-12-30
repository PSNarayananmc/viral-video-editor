"""Build reference-vs-render comparison sheets for the Phase 2 prototype templates.

Row 1: frames of the MotionVid public preview (evaluation only, never shipped).
Row 2: frames of our render at the same timestamps (16:9 like-for-like).
Row 3: frames of our default 9:16 render.

Usage: compare.py <out-dir> <frame-dir>   (needs the skill venv: run with _vve's python)
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FF = str(Path.home() / ".local/share/viral-video-editor/bin/ffmpeg")
OUT, FR = Path(sys.argv[1]), Path(sys.argv[2])
PAIRS = {  # id: (reference preview, like-for-like 16:9 render, default 9:16 render)
    "kt01": ("/tmp/ref/vWBgEFbRBLLp0nnWk8JE.mp4", "kt01_gaming_16x9.mp4", "kt01_gaming_9x16.mp4"),
    "ci02": ("/tmp/ref/0FcT76ys6FiPNRh9lV0D.mp4", "ci02_tutorial_16x9.mp4", "ci02_tutorial_9x16.mp4"),
    "dc01": ("/tmp/ref/vRJYjvGRd2673fVx89Mz.mp4", "dc01_physics_16x9.mp4", "dc01_physics_9x16.mp4"),
}
TIMES = [0.2, 0.8, 1.4, 2.0, 2.6, 3.4]
W16, W9 = 320, 180  # cell widths


def grab(video, t, w):
    p = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={w}:-2",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True)
    import io
    return Image.open(io.BytesIO(p.stdout)).convert("RGB")


for tid, (ref, r16, r9) in PAIRS.items():
    cells = [[grab(ref, t, W16) for t in TIMES], [grab(OUT / r16, t, W16) for t in TIMES], [grab(OUT / r9, t, W9) for t in TIMES]]
    h16, h9 = cells[0][0].height, cells[2][0].height
    pad, label_w = 6, 150
    W = label_w + len(TIMES) * (W16 + pad) + pad
    H = pad + h16 + pad + h16 + pad + h9 + pad
    sheet = Image.new("RGB", (W, H), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("/home/z/.local/share/viral-video-editor/fonts/Poppins-SemiBold.ttf", 15)
    fs = ImageFont.truetype("/home/z/.local/share/viral-video-editor/fonts/Poppins-SemiBold.ttf", 12)
    for row, (imgs, y, w) in enumerate(((cells[0], pad, W16), (cells[1], pad + h16 + pad, W16), (cells[2], pad + h16 + pad + h16 + pad, W9))):
        label = ["MotionVid preview (reference, 16:9)", "viral-video-editor render (16:9)", "viral-video-editor render (9:16 default)"][row]
        d.text((pad, y + 4), label, fill=(255, 255, 255), font=f)
        for i, im in enumerate(imgs):
            x = label_w + pad + i * (W16 + pad) + (W16 - w) // 2
            sheet.paste(im, (x, y))
            d.text((x, y + im.height - 16), f"t={TIMES[i]:.1f}s", fill=(255, 255, 0), font=fs)
    sheet.save(OUT / f"comparison_{tid}.jpg", quality=88)
    print("wrote", OUT / f"comparison_{tid}.jpg")

# caption crops: zoomed regions of the 9:16 caption render for box-fitting inspection
crops = [("dc01_physics_9x16.mp4", 2.4, "physics t=2.4"), ("dc01_physics_9x16.mp4", 3.2, "physics t=3.2"),
         ("dc01_hindi_9x16.mp4", 1.3, "hindi t=1.3"), ("dc01_hindi_9x16.mp4", 2.6, "hindi t=2.6")]
tiles = []
for video, t, _ in crops:
    im = grab(OUT / video, t, 540)
    tiles.append(im.crop((0, int(im.height * 0.55), im.width, int(im.height * 0.85))))
cw, ch = tiles[0].size
sheet = Image.new("RGB", (2 * cw + 18, 2 * ch + 18), (40, 40, 40))
for i, im in enumerate(tiles):
    sheet.paste(im, (6 + (i % 2) * (cw + 6), 6 + (i // 2) * (ch + 6)))
sheet.save(FR / "caption_crops.jpg", quality=88)
print("wrote", FR / "caption_crops.jpg")

import json
import os
import subprocess
from playwright.sync_api import sync_playwright

FRAMES_DIR = r"d:\MINECRAFT 3D ANIMATION\refs\speed_v2_frames"
RMS_JSON = r"d:\MINECRAFT 3D ANIMATION\refs\speed_audio\rms.json"
VO_MP3 = r"d:\MINECRAFT 3D ANIMATION\Assets\IShowSpeed Challenged a Villager to a 1v1!.mp3"
OUT_MP4 = r"d:\MINECRAFT 3D ANIMATION\IShowSpeed_VillagerNews_V2_FINAL.mp4"
os.makedirs(FRAMES_DIR, exist_ok=True)

data = json.load(open(RMS_JSON))
FPS = 24
TOTAL = data["frames"]  # 1103 frames (45.95s)

print(f"Rendering {TOTAL} frames of IShowSpeed x Villager News...")
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={"width": 540, "height": 960})
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script("window.__EXPORT_MODE = true;")
    page.goto("http://localhost:8765/ishowspeed_v2.html")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1500)
    page.evaluate(f"window.__RMS = {json.dumps(data['rms'])};")
    for i in range(TOTAL):
        t = i / FPS
        page.evaluate(f"window.__renderFrame({t:.5f})")
        page.locator("#stage").screenshot(path=os.path.join(FRAMES_DIR, f"f_{i:04d}.png"))
        if i % 120 == 0:
            print(f"  frame {i}/{TOTAL} (t={t:.2f}s)")
    b.close()

print("Page errors:", errors)

cmd = [
    "ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", os.path.join(FRAMES_DIR, "f_%04d.png"),
    "-i", VO_MP3,
    "-map", "0:v", "-map", "1:a",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
    "-c:a", "aac", "-b:a", "192k", "-shortest",
    OUT_MP4,
]
subprocess.run(cmd, check=True)
print("EXPORTED:", OUT_MP4, "size=", os.path.getsize(OUT_MP4), "bytes")

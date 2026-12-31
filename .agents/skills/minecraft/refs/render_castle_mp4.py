import json
import os
import subprocess
from playwright.sync_api import sync_playwright

FRAMES_DIR = r"d:\MINECRAFT 3D ANIMATION\refs\castle_frames"
AUDIO_DIR = r"d:\MINECRAFT 3D ANIMATION\refs\castle_audio"
OUT_MP4 = r"d:\MINECRAFT 3D ANIMATION\castle_demo_10s.mp4"
os.makedirs(FRAMES_DIR, exist_ok=True)

with open(os.path.join(AUDIO_DIR, "lip_sync.json")) as f:
    lip = json.load(f)

FPS = 24
TOTAL = 240

print(f"Rendering {TOTAL} frames of Castle Demo with exact 24fps lip-sync...")
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={"width": 540, "height": 960})
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script("window.__EXPORT_MODE = true;")
    page.goto("http://localhost:8765/castle_demo.html")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1200)
    # Inject exact per-frame RMS lip-sync envelope!
    page.evaluate(f"window.__LIP_SYNC = {json.dumps(lip['env'])};")
    for i in range(TOTAL):
        t = i / FPS
        page.evaluate(f"window.__renderFrame({t:.5f})")
        page.locator("#stage").screenshot(path=os.path.join(FRAMES_DIR, f"f_{i:04d}.png"))
        if i % 48 == 0:
            print(f"  frame {i}/{TOTAL} (t={t:.2f}s)")
    b.close()

print("Page errors:", errors)

cmd = [
    "ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", os.path.join(FRAMES_DIR, "f_%04d.png"),
    "-i", os.path.join(AUDIO_DIR, "c_0.mp3"),
    "-i", os.path.join(AUDIO_DIR, "c_1.mp3"),
    "-i", os.path.join(AUDIO_DIR, "c_2.mp3"),
    "-i", os.path.join(AUDIO_DIR, "c_3.mp3"),
    "-filter_complex",
    "[1:a]adelay=100|100[a1];"
    "[2:a]adelay=3000|3000[a2];"
    "[3:a]adelay=5900|5900[a3];"
    "[4:a]adelay=8200|8200[a4];"
    "[a1][a2][a3][a4]amix=inputs=4:duration=longest:dropout_transition=0,volume=2.0,apad=whole_dur=10[aout]",
    "-map", "0:v", "-map", "[aout]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
    "-c:a", "aac", "-b:a", "192k", "-t", "10",
    OUT_MP4,
]
subprocess.run(cmd, check=True)
print("EXPORTED:", OUT_MP4, "size=", os.path.getsize(OUT_MP4), "bytes")

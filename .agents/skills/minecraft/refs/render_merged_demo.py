import base64, functools, http.server, os, subprocess, threading, time
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from playwright.sync_api import sync_playwright

ROOT = r"d:\MINECRAFT 3D ANIMATION"
OUT_MP4 = r"d:\MINECRAFT 3D ANIMATION\Living_World_Demo_4K60.mp4"
WAV = r"d:\MINECRAFT 3D ANIMATION\refs\living_world_audio.wav"
W, H, FPS, DUR = 2160, 3840, 60, 10.0
TOTAL = int(FPS * DUR)

# Subtle ambient breeze + soft footsteps + 1 single subtle whoosh (SFX restraint rule!)
SR = 44100; N = int(SR * DUR); rng = np.random.default_rng(7)
def bp(s, lo, hi): return sosfilt(butter(3, [lo/(SR/2), hi/(SR/2)], btype="band", output="sos"), s)
aud = bp(rng.standard_normal(N), 240, 1100) * 0.015
for ts in np.arange(0.2, 5.4, 0.5):
    i0 = int(ts * SR); d = int(0.08 * SR); tt = np.linspace(0, 0.08, d)
    step = (bp(rng.standard_normal(d), 450, 2600) * 0.6 + np.sin(2*np.pi*120*tt) * 0.4) * np.exp(-tt * 42) * 0.16
    aud[i0:min(N, i0+d)] += step[:min(d, N-i0)]
# One single subtle camera whoosh during doorway swoop (5.2s)
i0 = int(5.2 * SR); d = int(0.32 * SR); tt = np.linspace(0, 0.32, d)
whoosh = bp(rng.standard_normal(d), 260, 2000) * np.sin(np.pi * tt / 0.32) * 0.14
aud[i0:i0+d] += whoosh
wavfile.write(WAV, SR, (np.clip(aud, -0.9, 0.9) * 32767).astype(np.int16))

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

ff = [
    "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
    "-i", WAV, "-map", "0:v", "-map", "1:a",
    "-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "19", "-b:v", "0",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT_MP4
]
proc = subprocess.Popen(ff, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
t0 = time.time(); errs = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"])
    page = b.new_page(viewport={"width": 540, "height": 960})
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.add_init_script(f"window.__EXPORT_MODE=true; window.__RENDER_W={W}; window.__RENDER_H={H};")
    page.goto(f"http://127.0.0.1:{port}/living_world_demo_4k60.html")
    page.wait_for_function("window.__READY === true", timeout=30000)
    for i in range(TOTAL):
        t = i / FPS
        durl = page.evaluate(f"window.__grabJpeg({t:.6f}, 0.94)")
        proc.stdin.write(base64.b64decode(durl.split(",", 1)[1]))
        if (i + 1) % 120 == 0 or i + 1 == TOTAL:
            print(f"  frame {i+1}/{TOTAL} ({(i+1)/(time.time()-t0):.2f} fps)", flush=True)
    b.close()
proc.stdin.close(); proc.stderr.read(); proc.wait(); httpd.shutdown()
print("ERRORS:", errs, f"| EXPORTED: {OUT_MP4} ({os.path.getsize(OUT_MP4)/(1024*1024):.2f} MB) in {time.time()-t0:.1f}s")

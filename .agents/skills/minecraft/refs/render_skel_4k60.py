import base64
import functools
import http.server
import json
import os
import subprocess
import sys
import threading
import time
from playwright.sync_api import sync_playwright

ROOT = r"d:\MINECRAFT 3D ANIMATION"
RMS_JSON = r"d:\MINECRAFT 3D ANIMATION\refs\skel_audio\rms60.json"
MIX_WAV = r"d:\MINECRAFT 3D ANIMATION\refs\skel_audio\final_mix.wav"
OUT_MP4 = r"d:\MINECRAFT 3D ANIMATION\Skeleton_Out_Of_Arrows_4K60.mp4"

W, H = 2160, 3840
FPS = 60

rms = json.load(open(RMS_JSON))
TOTAL = int(sys.argv[1]) if len(sys.argv) > 1 else rms["frames"]  # 2408 frames (40.12s @ 60fps)
BENCH = "--bench" in sys.argv

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

# Start FFmpeg pipe expecting MJPEG frames (fast, crisp q=0.95) -> H.264 4K 60fps NVENC + AAC 256k
ff_cmd = [
    "ffmpeg", "-y",
    "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
    "-i", MIX_WAV,
    "-map", "0:v", "-map", "1:a",
    "-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "19", "-b:v", "0",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "256k",
    "-movflags", "+faststart",
    "-shortest",
    OUT_MP4 if not BENCH else r"d:\MINECRAFT 3D ANIMATION\refs\bench_4k60.mp4",
]
proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

t0 = time.time()
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(
        headless=True,
        args=[
            "--use-gl=angle",
            "--use-angle=d3d11",
            "--enable-webgl",
            "--ignore-gpu-blocklist",
            "--disable-gpu-vsync",
        ],
    )
    page = b.new_page(viewport={"width": 540, "height": 960})
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script(f"window.__EXPORT_MODE = true; window.__RENDER_W = {W}; window.__RENDER_H = {H};")
    page.goto(f"http://127.0.0.1:{port}/skeleton_4k60.html")
    page.wait_for_function("window.__READY === true", timeout=30000)
    page.evaluate(f"window.__RMS = {json.dumps(rms['rms'])};")

    # Confirm actual WebGL renderer
    gl_info = page.evaluate("""() => {
      const c = document.createElement('canvas');
      const gl = c.getContext('webgl2') || c.getContext('webgl');
      if (!gl) return 'NO GL';
      const dbg = gl.getExtension('WEBGL_debug_renderer_info');
      return dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : 'unknown';
    }""")
    print(f"WebGL Renderer: {gl_info}", flush=True)
    print(f"Rendering {TOTAL} frames at {W}x{H} @ {FPS}fps...", flush=True)

    for i in range(TOTAL):
        t = i / FPS
        durl = page.evaluate(f"window.__grabJpeg({t:.6f}, 0.94)")
        proc.stdin.write(base64.b64decode(durl.split(",", 1)[1]))
        if i == 0 or (i + 1) % 60 == 0 or i + 1 == TOTAL:
            elapsed = time.time() - t0
            rate = (i + 1) / max(0.01, elapsed)
            eta = (TOTAL - (i + 1)) / max(0.01, rate)
            print(f"  frame {i+1}/{TOTAL} (t={t:.2f}s) | {rate:.2f} fps | ETA {eta:.1f}s", flush=True)

    b.close()

proc.stdin.close()
stderr_out = proc.stderr.read().decode("utf-8", errors="ignore")
proc.wait()
httpd.shutdown()

if proc.returncode != 0:
    print("FFMPEG ERROR:", stderr_out[-1500:])
    sys.exit(proc.returncode)

target = OUT_MP4 if not BENCH else r"d:\MINECRAFT 3D ANIMATION\refs\bench_4k60.mp4"
print("Page errors:", errors)
print(f"EXPORTED: {target} | size={os.path.getsize(target)/(1024*1024):.2f} MB | elapsed={time.time()-t0:.1f}s")

import base64, functools, http.server, io, os, threading
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = r"d:\MINECRAFT 3D ANIMATION"
OUT = r"d:\MINECRAFT 3D ANIMATION\storyboard_v3_3x3.jpg"

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

PW, PH = 360, 640
sheet = Image.new("RGB", (PW * 3, PH * 3), (12, 14, 18))
draw = ImageDraw.Draw(sheet)

times = [
    (0.0, "1. Wide Village Entry"),
    (1.2, "2. Fast Rush Down Lane"),
    (2.5, "3. Swoop Past Walker"),
    (3.8, "4. Align w/ Doorway"),
    (5.0, "5. ENTER Open Doorway"),
    (6.2, "6. INSIDE Past Counter"),
    (7.5, "7. INSIDE Orbit Baker"),
    (8.8, "8. INSIDE Back Corner"),
    (9.9, "9. INSIDE Hero Hold"),
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"])
    page = b.new_page(viewport={"width": PW, "height": PH})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.add_init_script(f"window.__EXPORT_MODE=true; window.__RENDER_W={PW}; window.__RENDER_H={PH};")
    page.goto(f"http://127.0.0.1:{port}/living_world_demo_4k60.html")
    page.wait_for_function("window.__READY === true", timeout=30000)
    print("PAGE ERRORS:", errs)
    for idx, (t, label) in enumerate(times):
        durl = page.evaluate(f"window.__grabJpeg({t}, 0.92)")
        im = Image.open(io.BytesIO(base64.b64decode(durl.split(",", 1)[1])))
        col, row = idx % 3, idx // 3
        sheet.paste(im, (col * PW, row * PH))
        draw.rectangle([col * PW + 6, row * PH + 6, col * PW + 225, row * PH + 30], fill=(0, 0, 0))
        draw.text((col * PW + 12, row * PH + 12), f"t={t:.1f}s | {label}", fill=(255, 224, 92))
    b.close()

httpd.shutdown()
sheet.save(OUT, quality=92)
print("SAVED STORYBOARD:", OUT, sheet.size)

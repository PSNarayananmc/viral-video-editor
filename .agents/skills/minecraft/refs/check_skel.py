import base64, functools, http.server, json, os, threading
from playwright.sync_api import sync_playwright

ROOT = r"d:\MINECRAFT 3D ANIMATION"
out = r"d:\MINECRAFT 3D ANIMATION\refs\skel_check"
os.makedirs(out, exist_ok=True)
rms = json.load(open(r"d:\MINECRAFT 3D ANIMATION\refs\skel_audio\rms60.json"))

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

with sync_playwright() as p:
    b = p.chromium.launch(
        headless=True,
        args=["--use-gl=angle", "--use-angle=d3d11", "--enable-webgl", "--ignore-gpu-blocklist"]
    )
    page = b.new_page(viewport={"width": 540, "height": 960})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.add_init_script("window.__EXPORT_MODE = true; window.__RENDER_W = 540; window.__RENDER_H = 960;")
    page.goto(f"http://127.0.0.1:{port}/skeleton_4k60.html")
    page.wait_for_function("window.__READY === true", timeout=20000)
    page.evaluate(f"window.__RMS = {json.dumps(rms['rms'])};")
    for t in [2.2, 8.2, 12.0, 16.5, 29.9, 38.8]:
        durl = page.evaluate(f"window.__grabJpeg({t}, 0.92)")
        with open(os.path.join(out, f"s_{str(t).replace('.','_')}.jpg"), "wb") as f:
            f.write(base64.b64decode(durl.split(",", 1)[1]))
    b.close()

httpd.shutdown()
print("ERRORS:", errs)
print("SAVED:", sorted(os.listdir(out)))

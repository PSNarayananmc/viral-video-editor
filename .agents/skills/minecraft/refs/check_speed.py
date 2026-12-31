import json, os
from playwright.sync_api import sync_playwright

out = r"d:\MINECRAFT 3D ANIMATION\refs\speed_check"
os.makedirs(out, exist_ok=True)
data = json.load(open(r"d:\MINECRAFT 3D ANIMATION\refs\speed_audio\rms.json"))

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={"width": 540, "height": 960})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.add_init_script("window.__EXPORT_MODE = true;")
    page.goto("http://localhost:8765/ishowspeed_castle.html")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1200)
    page.evaluate(f"window.__RMS = {json.dumps(data['rms'])};")
    for t in [2.0, 9.0, 28.0, 31.5, 44.5]:
        page.evaluate(f"window.__renderFrame({t})")
        page.locator("#stage").screenshot(path=os.path.join(out, f"check_{int(t)}.png"))
    b.close()

print("ERRORS:", errs)
print("SAVED:", sorted(os.listdir(out)))

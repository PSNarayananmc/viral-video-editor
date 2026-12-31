import os
from playwright.sync_api import sync_playwright

out = r"d:\MINECRAFT 3D ANIMATION\refs\shots"
os.makedirs(out, exist_ok=True)
errors = []

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={"width": 900, "height": 920})
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("http://localhost:8765/index.html")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1500)
    shots = [
        ("shot1_studio.png", 1.1, "auto"),
        ("shot2_village.png", 5.4, "auto"),
        ("shot3_briefing.png", 7.6, "auto"),
        ("shot4_closeup.png", 9.1, "auto"),
        ("expr_angry.png", 1.0, "angry"),
        ("expr_wink.png", 9.0, "wink"),
    ]
    for name, t, expr in shots:
        page.evaluate(f"window.__setDemoTime({t}, '{expr}')")
        page.wait_for_timeout(250)
        page.locator("#stage").screenshot(path=os.path.join(out, name))
    b.close()

print("ERRORS:", errors)
print("SAVED:", sorted(os.listdir(out)))

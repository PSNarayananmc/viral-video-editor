"""Download every public preview listed in docs/research/motionvid_catalog.json to /tmp/ref/<id>.mp4
(research only; previews are never redistributed). Same URLs the public pages load; polite concurrency."""
import json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SK = Path(__file__).resolve().parents[2] / ".agents/skills/viral-video-editor"
REF = Path("/tmp/ref"); REF.mkdir(exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
items = [t for t in json.load(open(SK / "docs/research/motionvid_catalog.json"))["templates"] if t.get("preview_video_url")]
def fetch(t):
    p = REF / f"{t['id']}.mp4"
    if p.exists() and p.stat().st_size > 1000:
        return "cached"
    for _ in range(3):
        try:
            req = urllib.request.Request(t["preview_video_url"], headers={"User-Agent": UA, "Referer": "https://motionvid.ai/templates"})
            p.write_bytes(urllib.request.urlopen(req, timeout=60).read()); return "ok"
        except Exception as e:
            err = e
    return f"fail {t['id']}: {err}"
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(fetch, items))
print(res.count("ok"), "downloaded,", res.count("cached"), "cached,", [r for r in res if r.startswith("fail")][:10])

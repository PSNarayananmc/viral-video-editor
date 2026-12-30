#!/usr/bin/env python3
"""Research helper: download the public preview MP4s listed on motionvid.ai
public template category pages, so their frames can be inspected.

Input : catalog.json produced by parsing the public category pages.
Output: previews/<category>/<template-id>.mp4  + manifest.json

Only publicly embedded preview assets are fetched (the same URLs the public
pages load for every visitor). Polite: small concurrency + delay, retries.
Previews are used for visual study only and are NOT redistributed.
"""
import argparse
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def parse_args():
    p = argparse.ArgumentParser(description="Fetch public MotionVid preview videos for frame inspection.")
    p.add_argument("--catalog", required=True, help="catalog.json from the category-page parser")
    p.add_argument("--out", required=True, help="output directory for previews")
    p.add_argument("--categories", default="", help="comma list of categories to include (default: all)")
    p.add_argument("--exclude", default="", help="comma list of categories to exclude")
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--delay", type=float, default=0.4, help="seconds between requests per worker")
    return p.parse_args()


def fetch(item, dest, delay):
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        return "cached"
    url = item["video"]
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://motionvid.ai/templates"})
            with urllib.request.urlopen(req, timeout=40) as r, open(dest + ".part", "wb") as f:
                f.write(r.read())
            os.replace(dest + ".part", dest)
            time.sleep(delay)
            return "ok"
        except Exception as e:  # network errors are expected; record and retry
            err = f"{type(e).__name__}: {e}"
            time.sleep(1.5 * (attempt + 1))
    return f"failed ({err})"


def main():
    a = parse_args()
    if not os.path.isfile(a.catalog):
        print(f"error: catalog not found: {a.catalog}", file=sys.stderr)
        return 2
    cat = json.load(open(a.catalog, encoding="utf-8"))
    inc = {c.strip() for c in a.categories.split(",") if c.strip()}
    exc = {c.strip() for c in a.exclude.split(",") if c.strip()}
    os.makedirs(a.out, exist_ok=True)
    jobs, manifest = [], []
    for it in cat["items"]:
        cats = cat["cat_of"].get(it["id"], [])
        if exc and set(cats) <= exc:
            continue
        if inc and not (set(cats) & inc):
            continue
        primary = sorted(cats)[0] if cats else "uncategorized"
        d = os.path.join(a.out, primary)
        os.makedirs(d, exist_ok=True)
        dest = os.path.join(d, it["id"] + ".mp4")
        jobs.append((it, dest))
        manifest.append({"id": it["id"], "title": it["title"], "href": it["href"], "categories": cats,
                         "video": it["video"], "file": dest})
    print(f"fetching {len(jobs)} previews with {a.workers} workers ...")
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        status = list(ex.map(lambda j: fetch(j[0], j[1], a.delay), jobs))
    for m, s in zip(manifest, status):
        m["status"] = s
    json.dump(manifest, open(os.path.join(a.out, "manifest.json"), "w"), indent=1, ensure_ascii=False)
    ok = sum(1 for s in status if s in ("ok", "cached"))
    bad = [m for m in manifest if m["status"].startswith("failed")]
    print(f"done: {ok}/{len(jobs)} available ({sum(1 for s in status if s=='cached')} cached), {len(bad)} failed")
    for m in bad[:20]:
        print("  FAILED", m["title"], m["status"])
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

"""refresh_templates: compare the public MotionVid catalogue with the stored research copy.
Reports new / removed / renamed templates. NEVER modifies templates/ — a template changes only after
the user reviews the report and asks for a redesign of a specific ID (references/template-fidelity.md).
Only public catalogue pages are fetched (robots.txt allows /templates/)."""
from __future__ import annotations

import json
import os
import re
import urllib.request
from datetime import date

from . import env

CATALOG = "docs/research/motionvid_catalog.json"
OUT = "docs/research/catalog_refresh.json"


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (viral-video-editor research)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def public_templates(log=print) -> list[dict]:
    """Template links (slug + id) from the public listing and category pages."""
    found: dict[str, dict] = {}
    pages = ["https://motionvid.ai/templates"]
    try:
        html = fetch(pages[0])
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"could not fetch {pages[0]}: {e}") from e
    cats = sorted(set(re.findall(r'slug\\?":\\?"([a-z0-9-]+)\\?"', html)))
    pages = sorted(set(re.findall(r'href="(/templates\?[a-z_]*=[a-z0-9_-]+)"', html)))[:40] + [f"/templates/{c}" for c in cats if c not in ("ai-video",)]
    for page in pages:
        try:
            h = html if page == pages[0] else fetch("https://motionvid.ai" + page)
        except Exception:  # noqa: BLE001
            continue
        for m in re.finditer(r'templates/([a-z0-9-]+?)-([A-Za-z0-9]{20})\\?".{0,4000}?\\?"title\\?":\\?"([^"\\]+)', h, re.S):
            slug, tid, title = m.group(1) + "-" + m.group(2), m.group(2), m.group(3)
            found.setdefault(tid, {"id": tid, "slug": slug, "url": f"https://motionvid.ai/templates/{slug}", "title": title})
        for slug in re.findall(r'/templates/([a-z0-9-]+-[A-Za-z0-9]{20})', h):
            tid = slug[-20:]
            found.setdefault(tid, {"id": tid, "slug": slug, "url": f"https://motionvid.ai/templates/{slug}", "title": slug[:-21].replace("-", " ").title()})
    return list(found.values())


def refresh(log=print) -> dict:
    skill = env.skill_dir()
    stored = {t["id"]: t for t in json.load(open(skill / CATALOG, encoding="utf-8"))["templates"]}
    current = {t["id"]: t for t in public_templates(log)}
    new = [current[i] for i in sorted(set(current) - set(stored))]
    gone = [{"id": i, "title": stored[i]["title"]} for i in sorted(set(stored) - set(current))]
    renamed = [{"id": i, "stored": stored[i]["title"], "current": current[i]["title"]} for i in sorted(set(current) & set(stored))
               if stored[i]["title"].lower() != current[i]["title"].lower()]
    report = {"date": str(date.today()), "stored": len(stored), "public": len(current), "new": new, "removed": gone, "renamed": renamed,
              "action": "report only — templates/ was not modified. Redesign a specific ID only on the user's request."}
    (skill / OUT).parent.mkdir(parents=True, exist_ok=True)
    json.dump(report, open(skill / OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    log(f"[refresh] public {len(current)} / stored {len(stored)}: {len(new)} new, {len(gone)} removed, {len(renamed)} renamed → {OUT}")
    for t in new[:20]:
        log(f"  NEW  {t['title']}  {t['url']}")
    return report

"""Content analysis of a transcript: pace, pauses, sentences, hook candidates, keywords.
Numbers only — the agent interprets them; nothing here decides the edit."""
from __future__ import annotations

import json
import os
import re

STOP = set("a an the and or but so of to in on for with is are was were be been it this that these those i you he she we they my your our me us as at by from not no yes do does did have has had will would can could should just very really like get got".split())


def _sentences(words: list[dict]) -> list[dict]:
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        end_here = re.search(r"[.!?।]$", w["text"]) or (nxt and nxt["start"] - w["end"] > 0.9) or nxt is None
        if end_here and cur:
            out.append({"start": cur[0]["start"], "end": cur[-1]["end"], "text": " ".join(x["text"] for x in cur), "words": len(cur)})
            cur = []
    return out


def analyze(transcript: dict, duration: float | None = None, out_dir: str | None = None) -> dict:
    words = transcript.get("words", [])
    duration = duration or (words[-1]["end"] if words else 0.0)
    sents = _sentences(words)
    pauses = [(words[i]["end"], words[i + 1]["start"]) for i in range(len(words) - 1) if words[i + 1]["start"] - words[i]["end"] > 0.6]
    silence = [(a, b) for a, b in pauses if b - a > 1.2]
    freq: dict[str, int] = {}
    for w in words:
        k = re.sub(r"[^\w\u0900-\u097F']", "", w["text"].lower())
        if len(k) > 3 and k not in STOP:
            freq[k] = freq.get(k, 0) + 1
    keywords = sorted(freq.items(), key=lambda kv: -kv[1])[:12]
    repeated = [{"word": words[i]["text"], "start": words[i]["start"]} for i in range(len(words) - 1)
                if words[i]["text"].lower().strip("'") == words[i + 1]["text"].lower().strip("'") and len(words[i]["text"]) > 1]
    windows = []
    for t0 in range(0, int(max(1, duration)), 10):
        n = sum(1 for w in words if t0 <= w["start"] < t0 + 10)
        windows.append({"from": t0, "to": t0 + 10, "wpm": round(n * 6, 1)})
    hooks = []
    for s in sents[:12]:
        density = sum(freq.get(re.sub(r"[^\w\u0900-\u097F']", "", w.lower()), 0) for w in s["text"].split()) / max(1, len(s["text"].split()))
        hooks.append({"start": s["start"], "end": s["end"], "text": s["text"], "words": s["words"], "keyword_density": round(density, 2)})
    result = {
        "duration": round(duration, 2), "words": len(words),
        "pace_wpm": round(len(words) / (duration / 60), 1) if duration else 0.0,
        "pace_windows": windows, "sentences": sents,
        "pauses_over_0.6s": len(pauses), "silences_over_1.2s": [[round(a, 2), round(b, 2)] for a, b in silence],
        "keywords": [{"word": k, "count": n} for k, n in keywords], "repeated_words": repeated,
        "hook_candidates": sorted(hooks, key=lambda h: (-h["keyword_density"], h["start"]))[:5],
        "transcript_quality": {"uncertain_words": len(transcript.get("uncertain", [])), "language": transcript.get("language")},
    }
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        json.dump(result, open(os.path.join(out_dir, "analysis.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        with open(os.path.join(out_dir, "analysis.md"), "w", encoding="utf-8") as f:
            f.write(f"# Analysis\n\n- Duration {result['duration']} s, {len(words)} words, pace {result['pace_wpm']} words/min\n")
            f.write(f"- {len(pauses)} pauses > 0.6 s, {len(silence)} silences > 1.2 s, {len(repeated)} repeated words\n")
            f.write(f"- Keywords: {', '.join(k['word'] for k in result['keywords'])}\n")
            f.write(f"- Uncertain words: {len(transcript.get('uncertain', []))} (see uncertain-words.md)\n\n## Hook candidates\n\n")
            for h in result["hook_candidates"]:
                f.write(f"- `{h['start']:.2f}–{h['end']:.2f}s` ({h['words']} words, density {h['keyword_density']}): {h['text']}\n")
    return result

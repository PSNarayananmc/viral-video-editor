"""Output verification: container/stream facts, A/V drift, loudness, black frames, size."""
from __future__ import annotations

import json
import os
import re
import subprocess

from . import audio, env


def verify(path: str, expect: dict | None = None, log=print) -> dict:
    pr = json.loads(subprocess.run([env.ffprobe(), "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,duration:format=duration,size",
                                    "-of", "json", path], capture_output=True, text=True).stdout)
    v = next((s for s in pr["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    checks = []

    def check(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    if not v:
        check("video stream", False, "no video stream")
    else:
        num, den = v["r_frame_rate"].split("/")
        fps = round(float(num) / float(den), 2)
        vd, ad = float(v.get("duration", 0)), float(a.get("duration", 0)) if a else 0.0
        check("video codec", v["codec_name"] == "h264", v["codec_name"])
        check("resolution", True, f'{v["width"]}x{v["height"]}')
        if expect and expect.get("width"):
            check("expected resolution", (v["width"], v["height"]) == (expect["width"], expect["height"]), f'{v["width"]}x{v["height"]} vs {expect["width"]}x{expect["height"]}')
        check("frame rate", True, f"{fps:g} fps")
        check("audio stream", a is not None, a["codec_name"] if a else "none")
        if a:
            check("audio codec", a["codec_name"] == "aac", a["codec_name"])
            check("A/V drift < 100 ms", abs(vd - ad) < 0.1, f"{(vd - ad) * 1000:+.0f} ms")
            m = audio.measure(path)
            tgt = env.settings()["defaults"]["audio"]
            check("loudness near target", m["integrated_lufs"] is not None and abs(m["integrated_lufs"] - tgt["target_lufs"]) <= 1.5,
                  f'{m["integrated_lufs"]} LUFS (target {tgt["target_lufs"]}), true peak {m["true_peak_dbtp"]} dBTP (target {tgt["true_peak_dbtp"]})')
            check("true peak not clipping", m["true_peak_dbtp"] is not None and m["true_peak_dbtp"] <= tgt["true_peak_dbtp"] + 0.3, f'{m["true_peak_dbtp"]} dBTP')
        r = subprocess.run([env.ffmpeg(), "-hide_banner", "-nostats", "-i", path, "-vf", "blackdetect=d=0.3:pix_th=0.10", "-an", "-f", "null", "-"],
                           capture_output=True, text=True, env=env.subprocess_env())
        blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)
        long_blacks = [b for b in blacks if float(b[1]) - float(b[0]) >= 1.0]
        check("no black segments ≥ 1 s", len(long_blacks) == 0, f"{len(blacks)} dark segment(s) ≥ 0.3 s" + (f": {blacks[:3]} (dark template backdrops count as dark)" if blacks else ""))
        check("duration", True, f"{vd:.2f} s")
    check("file size", True, f"{int(pr['format'].get('size', 0)) / 1e6:.1f} MB")
    ok = all(c["ok"] for c in checks)
    report = {"file": path, "ok": ok, "checks": checks}
    for c in checks:
        log(f"  {'PASS' if c['ok'] else 'FAIL'}  {c['check']}: {c['detail']}")
    return report


def save(report: dict, path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    json.dump(report, open(path, "w", encoding="utf-8"), indent=1)

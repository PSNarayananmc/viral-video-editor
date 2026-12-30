"""Loudness normalisation to the settings target (default -14 LUFS integrated, -1 dBTP true peak)
with FFmpeg's two-pass loudnorm. Only the output file is rewritten (via a temp file); the source is
never touched. Low signals are not pushed beyond the max gain so quiet footage is not damaged."""
from __future__ import annotations

import json
import os
import re
import subprocess

from . import env


def measure(path: str) -> dict:
    """Integrated loudness and true peak via ebur128 (pass without writing)."""
    r = subprocess.run([env.ffmpeg(), "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, env=env.subprocess_env())
    tail = r.stderr[r.stderr.rfind("Summary:"):] if "Summary:" in r.stderr else r.stderr[-2000:]
    def grab(pattern):
        m = re.search(pattern, tail)
        return float(m.group(1)) if m else None
    return {"integrated_lufs": grab(r"I:\s+(-?[\d.]+) LUFS"), "true_peak_dbtp": grab(r"Peak:\s+(-?[\d.]+) dBFS"), "lra": grab(r"LRA:\s+(-?[\d.]+) LU")}


def normalize(path: str, target_lufs: float | None = None, target_tp: float | None = None, max_gain_db: float = 12.0, log=print) -> dict:
    audio = env.settings()["defaults"]["audio"]
    target_lufs = target_lufs if target_lufs is not None else float(audio["target_lufs"])
    target_tp = target_tp if target_tp is not None else float(audio["true_peak_dbtp"])
    m0 = measure(path)
    if m0["integrated_lufs"] is None:
        return {"skipped": "no audio", **m0}
    gain = target_lufs - m0["integrated_lufs"]
    if abs(gain) < 0.5:
        return {"skipped": f"already within 0.5 LU ({m0['integrated_lufs']} LUFS)", **m0}
    if gain > max_gain_db:
        log(f"[audio] gain limited to {max_gain_db:+.1f} dB (needed {gain:+.1f} dB) to protect quiet footage")
        target_lufs = m0["integrated_lufs"] + max_gain_db
    # pass 1: loudnorm measurement
    r = subprocess.run([env.ffmpeg(), "-hide_banner", "-i", path, "-af", f"loudnorm=I={target_lufs}:TP={target_tp}:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, env=env.subprocess_env())
    js = re.search(r"\{[^{}]*\}", r.stderr[r.stderr.rfind("{"):])
    meas = json.loads(js.group(0)) if js else {}
    tmp = path + ".norm.mp4"
    af = f"loudnorm=I={target_lufs}:TP={target_tp}"
    if meas:
        # linear (transparent) scaling only when the needed gain also fits under the true-peak
        # target; otherwise dynamic loudnorm, which reshapes to respect TP.
        tp_room = (target_tp - 12.0 if m0["true_peak_dbtp"] is None else target_tp - m0["true_peak_dbtp"])
        linear = (target_lufs - m0["integrated_lufs"]) <= tp_room
        af = (f"loudnorm=I={target_lufs}:TP={target_tp}:LRA=11:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
              f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:"
              f"linear={'true' if linear else 'false'}")
    # guard: a lookahead limiter a little under the target catches any residual overshoot
    af += f",alimiter=limit={10 ** ((target_tp - 1.2) / 20):.4f}:attack=5:release=60:level=0"
    r2 = subprocess.run([env.ffmpeg(), "-v", "error", "-y", "-i", path, "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", f"{audio['bitrate_kbps']}k", "-ac", "2", "-movflags", "+faststart", tmp],
                        capture_output=True, text=True, env=env.subprocess_env())
    if r2.returncode != 0:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise RuntimeError(f"loudnorm failed: {r2.stderr[-400:]}")
    os.replace(tmp, path)
    m1 = measure(path)
    log(f"[audio] {m0['integrated_lufs']} → {m1['integrated_lufs']} LUFS, true peak {m1['true_peak_dbtp']} dBTP (target {target_lufs} / {target_tp})")
    return {"before": m0, "after": m1, "gain_applied_db": round(target_lufs - m0["integrated_lufs"], 2)}

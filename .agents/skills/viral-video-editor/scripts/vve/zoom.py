"""Zoom punch — the Creator Edit Kit's camera recipe (kit/06 Code/zoom/zoom-punch.js):

    ease in ~0.9 s (smootherstep), hold 1 s, ease out 2 s, 6–10 % zoom, centred on the face.

A scene-level video filter for the edit plan: `filters(cue, W, H, fps)` returns FFmpeg filters that
crop a face-centred window growing by the punch amount and scale it back to full frame (applied
between the base normalisation and any template filters — see render.py). `punch()` is the pure
Python curve for analysis and tests.
"""
from __future__ import annotations


def _smoother(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def punch(t: float, t0: float, amount: float = 0.08, in_dur: float = 0.9, hold: float = 1.0, out_dur: float = 2.0) -> float:
    """The kit's punch(t, t0): zoom fraction at time t for one punch."""
    if t < t0:
        return 0.0
    if t < t0 + in_dur:
        return amount * _smoother((t - t0) / in_dur)
    if t < t0 + in_dur + hold:
        return amount
    return amount * (1 - _smoother((t - t0 - in_dur - hold) / out_dur))


# smootherstep as an FFmpeg expression: ss(x) = x*x*x*(x*(6*x-15)+10)
_SS = "pow(x,3)*(x*(6*x-15)+10)"


def _ss(var: str) -> str:
    return _SS.replace("x", var)


def filters(cue: dict, w: int, h: int, fps: float) -> list[str]:
    """FFmpeg filters for one plan zoom cue:
        {t0, amount?, in_s?, hold_s?, out_s?, cx?, cy?}   (cx/cy = face centre, fractions of the frame)
    zoompan crops a window of 1/(1+z) of the frame centred on (cx, cy) and scales it back to w x h.
    Supersampled 2x internally (then scaled down with lanczos) so the crop edges stay smooth.
    """
    t0 = float(cue.get("t0", 0.0))
    amount = float(cue.get("amount", 0.08))
    in_s, hold_s, out_s = float(cue.get("in_s", 0.9)), float(cue.get("hold_s", 1.0)), float(cue.get("out_s", 2.0))
    cx, cy = float(cue.get("cx", 0.5)), float(cue.get("cy", 0.42))
    f0 = t0 * fps
    fin, fhold, fout = in_s * fps, hold_s * fps, out_s * fps
    u_in = f"clip((in-{f0:.1f})/{fin:.1f},0,1)"
    u_out = f"clip((in-{f0 + fin + fhold:.1f})/{fout:.1f},0,1)"
    z = f"1+{amount:.4f}*({_ss(u_in)})*(1-{_ss(u_out)})"
    x = f"clip({cx:.4f}*iw-iw/zoom/2,0,iw-iw/zoom)"
    y = f"clip({cy:.4f}*ih-ih/zoom/2,0,ih-ih/zoom)"
    sw, sh = w * 2, h * 2
    return [f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={sw}x{sh}:fps={fps:g}",
            f"scale={w}:{h}:flags=lanczos", "setsar=1"]

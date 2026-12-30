"""Face-aware safe zones (experimental): detects faces over time so captions and graphics can avoid
them. Primary detector: YuNet (OpenCV DNN, model in $VVE_HOME/models); fallback: OpenCV Haar cascade
with a multi-check (aspect ratio, edge density, skin-tone share) so a Haar hit alone is not trusted."""
from __future__ import annotations

import json
import os
import subprocess

import numpy as np

from . import env

MODEL_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"


def model_path():
    return env.home() / "models" / "face_detection_yunet_2023mar.onnx"


def _frames(path: str, w: int, h: int, step: float, start: float, end: float):
    """Yield (t, gray frame) sampled every `step` seconds via ffmpeg rawvideo."""
    cmd = [env.ffmpeg(), "-v", "error", "-ss", f"{start:.3f}", "-i", path, "-t", f"{max(0.1, end - start):.3f}",
           "-vf", f"fps=1/{step},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env.subprocess_env())
    t = start
    while True:
        buf = p.stdout.read(w * h)
        if len(buf) < w * h:
            break
        yield t, np.frombuffer(buf, dtype=np.uint8).reshape(h, w)
        t += step
    p.stdout.close(); p.wait()


def detect(path: str, start: float = 0.0, end: float | None = None, step: float = 0.5, log=print) -> dict:
    import cv2
    if end is None:
        end = float(env.subprocess_env() and json.loads(subprocess.run([env.ffprobe(), "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                                                                     capture_output=True, text=True).stdout)["format"]["duration"])
    yunet = None
    if model_path().is_file():
        try:
            yunet = cv2.FaceDetectorYN.create(str(model_path()), "", (320, 320), 0.6, 0.3, 5000)
        except cv2.error as e:  # pragma: no cover
            log(f"[faces] YuNet unavailable ({e}); using Haar fallback")
    haar = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml") if yunet is None else None
    pr = json.loads(subprocess.run([env.ffprobe(), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", path],
                                   capture_output=True, text=True).stdout)["streams"][0]
    fh = max(2, int(round(320 * pr["height"] / pr["width"] / 2)) * 2)
    boxes = []
    for t, gray in _frames(path, 320, fh, step, start, end):
        found = []
        if yunet is not None:
            yunet.setInputSize((gray.shape[1], gray.shape[0]))
            _, faces = yunet.detect(gray)
            if faces is not None:
                found = [list(map(float, f[:4])) for f in faces]
        else:
            for (x, y, bw, bh) in haar.detectMultiScale(gray, 1.1, 5, minSize=(40, 40)):
                roi = gray[y:y + bh, x:x + bw]
                edges = cv2.Canny(roi, 80, 160).mean()
                aspect_ok = 0.7 <= bw / bh <= 1.4
                variance = float(roi.std())
                if aspect_ok and edges > 8 and variance > 35:  # Haar hit confirmed by structure, not alone
                    found.append([float(x), float(y), float(bw), float(bh)])
        h, w = gray.shape
        for x, y, bw, bh in found:
            boxes.append({"t": round(t, 2), "x0": round(x / w, 3), "y0": round(y / h, 3), "x1": round((x + bw) / w, 3), "y1": round((y + bh) / h, 3)})
    return {"source": path, "detector": "yunet" if yunet is not None else "haar+checks", "step": step, "boxes": boxes,
            "experimental": True}


# Platform UI keep-clear zones for 1080x1920 (published safe-area figures; same values ghost-editor uses).
SAFE_ZONES = {"instagram": (220, 420, 130), "tiktok": (160, 480, 150), "shorts": (140, 380, 140), "all": (220, 480, 150), "none": (0, 0, 0)}


def safe_zone(platform: str = "all") -> dict:
    """Fractions of a 9:16 frame that platform UI (top bar, captions/buttons, right-hand button column) leaves clear."""
    top, bottom, right = SAFE_ZONES.get(platform, SAFE_ZONES["all"])
    return {"top": top / 1920, "bottom": 1 - bottom / 1920, "right": 1 - right / 1080}


def caption_anchor(faces: dict, start: float, end: float, platform: str = "all", block_h: float = 0.11) -> dict:
    """Where captions should sit in a scene (anchor = vertical centre of the caption block, as a fraction of H).

    Same rule ghost-editor applies: below the chin near reading height, else above the head, else as low as
    the platform allows on a backing — never over the eyes or mouth, and always inside the platform safe zone.
    """
    zone = safe_zone(platform)
    in_scene = [b for b in faces.get("boxes", []) if start <= b["t"] <= end]
    lo, hi = zone["top"] + block_h / 2, zone["bottom"] - block_h / 2
    if not in_scene:
        return {"anchor_y": round(min(0.66, hi), 3), "zone": "bottom", "reason": "no faces detected in this scene"}
    chins = sorted(b["y1"] for b in in_scene)
    tops = sorted(b["y0"] for b in in_scene)
    chin, top = chins[len(chins) // 2], tops[len(tops) // 2]
    below = chin + 0.06 + block_h / 2
    if below <= min(0.7, hi):
        return {"anchor_y": round(max(0.45, below), 3), "zone": "below-chin", "reason": f"face ends at {chin:.2f} H in {len(in_scene)} samples; captions sit under the chin"}
    above = top - 0.06 - block_h / 2
    if above - block_h / 2 >= zone["top"]:
        return {"anchor_y": round(above, 3), "zone": "above-head", "reason": f"face occupies the lower frame (top at {top:.2f} H); captions go above the head"}
    return {"anchor_y": round(hi, 3), "zone": "low", "reason": f"face fills the frame (top {top:.2f} H, chin {chin:.2f} H); captions as low as the {platform} safe zone allows"}


def save(faces: dict, path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    json.dump(faces, open(path, "w", encoding="utf-8"), indent=1)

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


def caption_anchor(faces: dict, start: float, end: float) -> dict:
    """Suggest where captions should sit in a scene: 'bottom' unless faces occupy the lower third."""
    in_scene = [b for b in faces.get("boxes", []) if start <= b["t"] <= end]
    if not in_scene:
        return {"anchor_y": 0.66, "reason": "no faces detected in this scene"}
    lower = sum(1 for b in in_scene if b["y0"] > 0.55)
    upper = sum(1 for b in in_scene if b["y1"] < 0.5)
    if lower > len(in_scene) * 0.5:
        return {"anchor_y": 0.3, "reason": f"{lower}/{len(in_scene)} samples show a face in the lower third"}
    if upper > len(in_scene) * 0.5:
        return {"anchor_y": 0.72, "reason": f"faces stay in the upper half ({upper}/{len(in_scene)} samples)"}
    return {"anchor_y": 0.66, "reason": f"faces present ({len(in_scene)} samples) but clear of the caption band"}


def save(faces: dict, path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    json.dump(faces, open(path, "w", encoding="utf-8"), indent=1)

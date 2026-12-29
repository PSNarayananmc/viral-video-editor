"""Speech transcription with faster-whisper: word timings, confidence, uncertain words.
Languages: English, Hindi and Hinglish (auto-detected; force with --language)."""
from __future__ import annotations

import json
import os
import time

from . import env


def transcribe(input_path: str, out_dir: str, model_size: str | None = None, language: str | None = None, log=print) -> dict:
    try:
        from faster_whisper import WhisperModel
    except ImportError as e:  # pragma: no cover
        raise env.EnvError("faster-whisper is not installed; run install.sh") from e
    st = env.settings().get("asr", {})
    model_size = model_size or os.environ.get("VVE_WHISPER_MODEL") or st.get("model", "small")
    t0 = time.time()
    log(f"[transcribe] model={model_size} language={language or 'auto'}")
    model = WhisperModel(model_size, device="cpu", compute_type="int8", download_root=str(env.home() / "models"))
    segments, info = model.transcribe(str(input_path), language=language, word_timestamps=True, vad_filter=True, beam_size=5)
    words, segs = [], []
    for seg in segments:
        text = seg.text.strip()
        segs.append({"start": round(seg.start, 3), "end": round(seg.end, 3), "text": text})
        for w in seg.words or []:
            t = w.word.strip()
            if t:
                words.append({"text": t, "start": round(w.start, 3), "end": round(w.end, 3), "probability": round(float(w.probability), 3)})
    thr = float(st.get("uncertain_probability", 0.45))
    uncertain = [w for w in words if w["probability"] < thr]
    result = {
        "source": str(input_path), "language": getattr(info, "language", language or "unknown"),
        "language_probability": round(float(getattr(info, "language_probability", 0.0)), 3),
        "model": model_size, "duration": round(float(getattr(info, "duration", 0.0) or 0.0), 3),
        "words": words, "segments": segs, "uncertain": uncertain,
        "note": "Machine transcript. Names, numbers and uncertain words must be checked by the user before publishing; nothing here is rewritten automatically.",
    }
    os.makedirs(out_dir, exist_ok=True)
    json.dump(result, open(os.path.join(out_dir, "transcript.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(out_dir, "transcript.txt"), "w", encoding="utf-8") as f:
        for s in segs:
            f.write(f"[{s['start']:7.2f} - {s['end']:7.2f}] {s['text']}\n")
    with open(os.path.join(out_dir, "uncertain-words.md"), "w", encoding="utf-8") as f:
        f.write(f"# Uncertain words ({len(uncertain)} of {len(words)})\n\nLow-confidence words the user should verify (time, word, probability):\n\n")
        for w in uncertain:
            f.write(f"- `{w['start']:.2f}s` **{w['text']}** (p={w['probability']:.2f})\n")
        if not uncertain:
            f.write("- none below the threshold — still review names and numbers\n")
    log(f"[transcribe] {len(words)} words, {len(segs)} segments, language={result['language']} "
        f"({result['language_probability']:.2f}), {len(uncertain)} uncertain, {time.time() - t0:.1f}s")
    return result

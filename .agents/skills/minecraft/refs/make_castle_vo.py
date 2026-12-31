import asyncio
import json
import math
import os
import struct
import subprocess
import edge_tts

OUT_DIR = r"d:\MINECRAFT 3D ANIMATION\refs\castle_audio"
os.makedirs(OUT_DIR, exist_ok=True)

FPS = 24
DURATION = 10.0
TOTAL_FRAMES = int(FPS * DURATION)

LINES = [
    ("reporter", 0.10, "en-GB-RyanNeural", "+24%", "+2Hz", "Breaking news! King Steve emptied the vault!"),
    ("steve",    3.00, "en-US-GuyNeural",  "+22%", "+4Hz", "Relax! I bought one nice dirt block!"),
    ("guard",    5.90, "en-GB-ThomasNeural","+24%","+16Hz","Wait... we're broke?!"),
    ("reporter", 8.20, "en-GB-RyanNeural", "+18%", "+0Hz", "Villager News!"),
]

async def synth():
    for i, (who, start, voice, rate, pitch, text) in enumerate(LINES):
        mp3 = os.path.join(OUT_DIR, f"c_{i}.mp3")
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await comm.save(mp3)
        print("Synth:", mp3)

asyncio.run(synth())

# Compute per-frame RMS amplitude (24 fps) for strict syllable lip-sync!
env = { "reporter": [0.0]*TOTAL_FRAMES, "steve": [0.0]*TOTAL_FRAMES, "guard": [0.0]*TOTAL_FRAMES }
durations = {}

for i, (who, start, *_rest) in enumerate(LINES):
    mp3 = os.path.join(OUT_DIR, f"c_{i}.mp3")
    raw = os.path.join(OUT_DIR, f"c_{i}.pcm")
    subprocess.run([
        "ffmpeg", "-y", "-i", mp3,
        "-ac", "1", "-ar", "24000", "-f", "s16le", raw
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    data = open(raw, "rb").read()
    samples = struct.unpack(f"<{len(data)//2}h", data)
    durations[i] = len(samples) / 24000.0
    spf = 1000  # 24000 Hz / 24 fps = 1000 samples per frame
    peak = 1.0
    rms_list = []
    for f in range(0, len(samples), spf):
        chunk = samples[f:f+spf]
        if not chunk:
            continue
        r = math.sqrt(sum(s*s for s in chunk) / len(chunk))
        rms_list.append(r)
        if r > peak:
            peak = r
    start_frame = int(round(start * FPS))
    for k, r in enumerate(rms_list):
        idx = start_frame + k
        if 0 <= idx < TOTAL_FRAMES:
            val = min(1.0, (r / peak) * 1.45)
            # crisp speech gate so closed pauses actually CLOSE the mouth
            env[who][idx] = max(env[who][idx], 0.0 if val < 0.14 else val)
    print(f"Clip {i} ({who}) starts {start:.2f}s dur={durations[i]:.2f}s")

lip_path = os.path.join(OUT_DIR, "lip_sync.json")
with open(lip_path, "w") as f:
    json.dump({"fps": FPS, "duration": DURATION, "env": env, "durations": durations}, f)
print("Saved lip-sync JSON:", lip_path)

import asyncio
import os
import edge_tts

OUT_DIR = r"d:\MINECRAFT 3D ANIMATION\refs\audio"
os.makedirs(OUT_DIR, exist_ok=True)

LINES = [
    ("line1.mp3", "en-GB-RyanNeural", "+14%", "+2Hz", "Breaking news! Steve just built a dirt hut in the village!"),
    ("line2.mp3", "en-US-GuyNeural", "+12%", "+4Hz", "Look at this luxury mansion! Zero emeralds!"),
    ("line3.mp3", "en-GB-ThomasNeural", "+16%", "+18Hz", "Wait... that's where I live!"),
    ("line4.mp3", "en-GB-RyanNeural", "+10%", "+0Hz", "Villager News!"),
]

async def main():
    for fname, voice, rate, pitch, text in LINES:
        path = os.path.join(OUT_DIR, fname)
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await comm.save(path)
        print("Generated", path)

asyncio.run(main())

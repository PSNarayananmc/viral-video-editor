import os
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

OUT_DIR = r"d:\MINECRAFT 3D ANIMATION\refs\skel_audio"
VO_MP3 = r"d:\MINECRAFT 3D ANIMATION\Assets\skeleton_vo.mp3"
SR = 44100
DUR = 40.124
N = int(round(DUR * SR))

rng = np.random.default_rng(42)

def bandpass(sig, lo, hi, order=3):
    sos = butter(order, [max(20, lo)/(SR/2), min(SR/2-100, hi)/(SR/2)], btype="band", output="sos")
    return sosfilt(sos, sig)

def lowpass(sig, hi, order=3):
    sos = butter(order, min(SR/2-100, hi)/(SR/2), btype="low", output="sos")
    return sosfilt(sos, sig)

def highpass(sig, lo, order=3):
    sos = butter(order, max(20, lo)/(SR/2), btype="high", output="sos")
    return sosfilt(sos, sig)

def add_sfx(buf, sig, t_sec, gain=1.0):
    i0 = int(round(t_sec * SR))
    if i0 < 0 or i0 >= len(buf):
        return
    i1 = min(len(buf), i0 + len(sig))
    buf[i0:i1] += sig[:i1 - i0] * gain

# --- Procedural Minecraft-Style Funny Foley Generators ---

def sfx_bone_step(pitch=1.0):
    """Hollow rattling Minecraft skeleton bone footstep + clack."""
    d = int(0.085 * SR)
    t = np.linspace(0, 0.085, d, endpoint=False)
    n = rng.standard_normal(d)
    # Two micro bone clicks close together for iconic rattle
    c1 = np.sin(2 * np.pi * 1650 * pitch * t) * np.exp(-t * 95)
    c2 = np.sin(2 * np.pi * 2450 * pitch * t) * np.exp(-np.maximum(0, t - 0.018) * 115) * (t >= 0.018)
    clack = bandpass(n, 900 * pitch, 3800 * pitch) * np.exp(-t * 70)
    return (c1 * 0.45 + c2 * 0.35 + clack * 0.65) * 0.55

def sfx_bone_shake():
    """Frantic quiver / skeleton rattle."""
    out = np.zeros(int(0.55 * SR))
    for k in range(7):
        add_sfx(out, sfx_bone_step(0.85 + rng.random() * 0.55), k * 0.068 + rng.random() * 0.012, 0.65)
    return out

def sfx_bow_click():
    """Dry wooden empty bow click."""
    d = int(0.075 * SR)
    t = np.linspace(0, 0.075, d, endpoint=False)
    snap = np.sin(2 * np.pi * (820 * np.exp(-t * 40) + 190) * t) * np.exp(-t * 68)
    wood = bandpass(rng.standard_normal(d), 600, 2600) * np.exp(-t * 95)
    return (snap * 0.7 + wood * 0.7) * 0.85

def sfx_bow_twang(pitch=1.0):
    """Elastic Minecraft bow string release."""
    d = int(0.26 * SR)
    t = np.linspace(0, 0.26, d, endpoint=False)
    f = (240 + 380 * np.exp(-t * 28)) * pitch
    tw = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.35 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 15)
    whoosh = bandpass(rng.standard_normal(d), 700, 4200) * np.exp(-t * 26)
    return (tw * 0.6 + whoosh * 0.45) * 0.72

def sfx_arrow_clink(pitch=1.0):
    """Arrow bouncing off cave stone."""
    d = int(0.14 * SR)
    t = np.linspace(0, 0.14, d, endpoint=False)
    ping = np.sin(2 * np.pi * 2100 * pitch * t) * np.exp(-t * 42) + 0.45 * np.sin(2 * np.pi * 3400 * pitch * t) * np.exp(-t * 58)
    rock = bandpass(rng.standard_normal(d), 1000, 4500) * np.exp(-t * 65)
    return (ping * 0.55 + rock * 0.6) * 0.65

def sfx_grass_step(heavy=1.0):
    """Soft crisp Minecraft grass crunch footstep."""
    d = int(0.095 * SR)
    t = np.linspace(0, 0.095, d, endpoint=False)
    n = rng.standard_normal(d)
    crunch = bandpass(n, 450, 2900) * np.exp(-t * 42)
    thump = np.sin(2 * np.pi * 115 * t) * np.exp(-t * 48)
    return (crunch * 0.72 + thump * 0.48 * heavy) * 0.52

def sfx_stone_step():
    """Minecraft stone/mineshaft footstep."""
    d = int(0.08 * SR)
    t = np.linspace(0, 0.08, d, endpoint=False)
    n = rng.standard_normal(d)
    tap = bandpass(n, 320, 2100) * np.exp(-t * 58)
    thud = np.sin(2 * np.pi * 160 * t) * np.exp(-t * 62)
    return (tap * 0.65 + thud * 0.45) * 0.52

def sfx_zombie_groan(pitch=1.0):
    """Comedic low blocky Minecraft zombie 'bruhh' groan."""
    d = int(0.46 * SR)
    t = np.linspace(0, 0.46, d, endpoint=False)
    f = (118 - 32 * (t / 0.46) + 5 * np.sin(2 * np.pi * 18 * t)) * pitch
    phase = 2 * np.pi * np.cumsum(f) / SR
    saw = 0.5 * np.sin(phase) + 0.3 * np.sin(2 * phase) + 0.2 * np.sin(3 * phase)
    env = np.sin(np.pi * np.clip(t / 0.46, 0, 1)) ** 0.7
    return bandpass(saw, 140, 620) * env * 0.45

def sfx_whoosh(dur=0.28):
    """Crisp camera whip-pan whoosh."""
    d = int(dur * SR)
    t = np.linspace(0, dur, d, endpoint=False)
    n = rng.standard_normal(d)
    env = np.sin(np.pi * t / dur) ** 1.3
    return bandpass(n, 280, 2600) * env * 0.42

def sfx_alert_ding():
    """Bright comical realization 'ting!' chime."""
    d = int(0.32 * SR)
    t = np.linspace(0, 0.32, d, endpoint=False)
    return (np.sin(2 * np.pi * 1320 * t) + 0.4 * np.sin(2 * np.pi * 1980 * t)) * np.exp(-t * 11) * 0.35

def sfx_pickaxe_gleam():
    """Sparkly metallic pickaxe shine."""
    d = int(0.36 * SR)
    t = np.linspace(0, 0.36, d, endpoint=False)
    a = np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 12)
    b = np.sin(2 * np.pi * 2637 * t) * np.exp(-np.maximum(0, t - 0.06) * 14) * (t >= 0.06)
    return (a * 0.45 + b * 0.5) * 0.34

def sfx_pew(pitch=1.0):
    """Awkward funny 'pew' arrow sound."""
    d = int(0.18 * SR)
    t = np.linspace(0, 0.18, d, endpoint=False)
    f = (1150 * np.exp(-t * 16) + 220) * pitch
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) * 0.42

def sfx_flop_thud():
    """Comedic heavy Minecraft fall/oof thud on grass + tiny bounce."""
    d = int(0.38 * SR)
    t = np.linspace(0, 0.38, d, endpoint=False)
    body = np.sin(2 * np.pi * (140 * np.exp(-t * 14) + 46) * t) * np.exp(-t * 14)
    dirt = lowpass(rng.standard_normal(d), 950) * np.exp(-t * 22)
    bounce = np.sin(2 * np.pi * 92 * t) * np.exp(-np.maximum(0, t - 0.19) * 32) * (t >= 0.19)
    return (body * 0.85 + dirt * 0.65 + bounce * 0.42) * 0.85

def sfx_xp_orb():
    """Iconic Minecraft bubbly XP level-up ping."""
    d = int(0.42 * SR)
    t = np.linspace(0, 0.42, d, endpoint=False)
    s1 = np.sin(2 * np.pi * 880 * t) * np.exp(-t * 14)
    s2 = np.sin(2 * np.pi * 1318.5 * t) * np.exp(-np.maximum(0, t - 0.08) * 14) * (t >= 0.08)
    s3 = np.sin(2 * np.pi * 1760 * t) * np.exp(-np.maximum(0, t - 0.16) * 12) * (t >= 0.16)
    return (s1 * 0.45 + s2 * 0.55 + s3 * 0.5) * 0.32

def sfx_pop_yoink():
    """Classic Minecraft item-pickup 'bloop/pop!'"""
    d = int(0.11 * SR)
    t = np.linspace(0, 0.11, d, endpoint=False)
    f = 420 + 1350 * (t / 0.11) ** 0.75
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.11) * 0.58

def sfx_blink():
    """Tiny funny cartoon eye-blink blip."""
    d = int(0.05 * SR)
    t = np.linspace(0, 0.05, d, endpoint=False)
    return np.sin(2 * np.pi * 980 * t) * np.exp(-t * 60) * 0.25

# Build SFX buffer
sfx = np.zeros(N, dtype=np.float64)

# --- Soft Ambient Beds (super subtle, keeps scenes feeling alive) ---
t_all = np.linspace(0, DUR, N, endpoint=False)
# 1. Night spruce forest breeze (0–10.1s & 14.2–23.65s)
breeze = bandpass(rng.standard_normal(N), 180, 700) * 0.025
m_forest = ((t_all < 10.1) | ((t_all >= 14.2) & (t_all < 23.65))).astype(float)
sfx += breeze * m_forest
# 2. Cave rumble & drips (10.1–14.2s)
m_cave = ((t_all >= 10.1) & (t_all < 14.2)).astype(float)
sfx += lowpass(rng.standard_normal(N), 240) * 0.032 * m_cave
add_sfx(sfx, np.sin(2*np.pi*920*np.linspace(0,0.08,int(0.08*SR)))*np.exp(-np.linspace(0,0.08,int(0.08*SR))*45), 11.15, 0.18)
add_sfx(sfx, np.sin(2*np.pi*1080*np.linspace(0,0.08,int(0.08*SR)))*np.exp(-np.linspace(0,0.08,int(0.08*SR))*45), 13.45, 0.15)
# 3. Sunrise warm breeze + gentle bird chirps (23.65–40.12s)
m_sun = (t_all >= 23.65).astype(float)
sfx += bandpass(rng.standard_normal(N), 300, 1200) * 0.018 * m_sun
for bt in [24.2, 24.45, 25.3, 25.55, 36.6, 37.8]:
    d = int(0.09 * SR); tt = np.linspace(0, 0.09, d, endpoint=False)
    f = 2400 + 900 * np.sin(2 * np.pi * 12 * tt)
    add_sfx(sfx, np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tt/0.09), bt, 0.07)

# --- Exact Frame-Synced Action SFX Cues ---
# Scene 1: Spruce Forest — Skeleton enters rattling
for ts in [0.45, 0.98, 1.52, 2.08, 2.64]:
    add_sfx(sfx, sfx_bone_step(0.9 + rng.random() * 0.2), ts, 0.55)
# Bow pull creak before "Wait..."
add_sfx(sfx, sfx_bow_click(), 3.22, 0.45)
# Two iconic dry-fire empty bow CLICKS right on the VO beats (5.38s & 6.40s!)
add_sfx(sfx, sfx_bow_click(), 5.38, 1.05)
add_sfx(sfx, sfx_bow_click(), 6.38, 1.15)
# Panic shake quiver upside down ("NO! I'm completely out of arrows!")
add_sfx(sfx, sfx_bone_shake(), 7.35, 0.72)
add_sfx(sfx, sfx_bone_shake(), 8.45, 0.68)
# Whip transition to B-Roll Mineshaft
add_sfx(sfx, sfx_whoosh(0.28), 10.02, 0.95)

# Scene 2: Underground Mineshaft B-Roll — arrows missing Steve!
for ts in [10.6, 11.1, 11.6, 12.1, 12.6, 13.1, 13.6]:
    add_sfx(sfx, sfx_stone_step(), ts, 0.42)
for tw, cl in [(10.75, 10.98), (11.55, 11.78), (12.35, 12.56), (13.15, 13.38)]:
    add_sfx(sfx, sfx_bow_twang(0.95 + rng.random() * 0.15), tw, 0.58)
    add_sfx(sfx, sfx_arrow_clink(0.9 + rng.random() * 0.35), cl, 0.78)
# Whoosh back to Spruce Forest
add_sfx(sfx, sfx_whoosh(0.24), 14.08, 0.85)

# Scene 3: Zombie unhelpful advice
add_sfx(sfx, sfx_zombie_groan(0.95), 14.22, 0.48)
add_sfx(sfx, sfx_grass_step(1.1), 14.78, 0.55)
add_sfx(sfx, sfx_bone_step(1.25), 16.90, 0.62)  # taps Clack's arm bone
# Clack looks at arm & panics ("That's my arm! ... Here he comes!")
add_sfx(sfx, sfx_bone_shake(), 18.88, 0.62)
add_sfx(sfx, sfx_whoosh(0.22), 21.48, 0.78)
add_sfx(sfx, sfx_alert_ding(), 22.25, 0.68)
for ts in [22.75, 22.98, 23.22, 23.45]:
    add_sfx(sfx, sfx_bone_step(1.15), ts, 0.58)

# Scene 4: Sunrise Cliffside — Steve hikes in, freezes, Clack 'pew pew'
add_sfx(sfx, sfx_whoosh(0.28), 23.58, 0.90)
for ts in [24.0, 24.48, 24.96, 25.44, 25.92]:
    add_sfx(sfx, sfx_grass_step(1.0), ts, 0.55)
add_sfx(sfx, sfx_pickaxe_gleam(), 26.15, 0.58)
# Steve skid stop WHOA!
add_sfx(sfx, sfx_grass_step(1.4), 26.86, 0.90)
add_sfx(sfx, sfx_whoosh(0.18), 26.92, 0.65)
# Clack awkward "PEW! PEW!" empty bow
add_sfx(sfx, sfx_bow_click(), 29.74, 0.85)
add_sfx(sfx, sfx_pew(1.05), 29.82, 0.62)
add_sfx(sfx, sfx_bow_click(), 30.29, 0.85)
add_sfx(sfx, sfx_pew(0.92), 30.38, 0.62)
add_sfx(sfx, sfx_bone_step(1.05), 31.18, 0.45)
add_sfx(sfx, sfx_bone_step(0.95), 31.78, 0.45)

# Steve blinks twice & dramatically flops onto grass!
add_sfx(sfx, sfx_blink(), 34.42, 0.60)
add_sfx(sfx, sfx_blink(), 34.72, 0.60)
add_sfx(sfx, sfx_flop_thud(), 35.12, 1.05)
add_sfx(sfx, sfx_arrow_clink(1.45), 35.42, 0.55)  # diamond pickaxe hits grass/stone bounce

# Finale: Clack proud XP ding + Zombie walks over & yoinks pickaxe!
add_sfx(sfx, sfx_xp_orb(), 36.28, 0.58)
for ts in [36.85, 37.38, 37.92]:
    add_sfx(sfx, sfx_grass_step(1.15), ts, 0.62)
add_sfx(sfx, sfx_zombie_groan(1.05), 38.05, 0.40)
add_sfx(sfx, sfx_pop_yoink(), 39.55, 0.82)

# Save isolated SFX track
sfx = np.clip(sfx, -0.95, 0.95)
sfx_wav = os.path.join(OUT_DIR, "sfx.wav")
wavfile.write(sfx_wav, SR, (sfx * 32767).astype(np.int16))

# Mix VO (100% clear foreground) + SFX (punchy 42% level underneath) via FFmpeg
final_mix = os.path.join(OUT_DIR, "final_mix.wav")
subprocess.run([
    "ffmpeg", "-y",
    "-i", VO_MP3,
    "-i", sfx_wav,
    "-filter_complex",
    "[0:a]volume=1.08,acompressor=threshold=-16dB:ratio=2.2:attack=10:release=120[vo];"
    "[1:a]volume=0.46[fx];"
    "[vo][fx]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.95[out]",
    "-map", "[out]", "-ar", "44100", "-ac", "2", final_mix
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print("SFX + FINAL MIX READY:", final_mix, os.path.getsize(final_mix), "bytes")

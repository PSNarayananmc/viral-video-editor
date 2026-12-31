---
name: minecraft
description: Produce viral vertical (9:16, 4K 2160x3840, 60 fps) 3D Minecraft animated Shorts in Three.js combining dreamy golden-hour UnrealBloomPass shaders with strict grid-locked Minecraft geometry, 8x8 face pixel specs, 72% grass saturation, fast continuous flying cameras (~8% frame/sec), opposite arm/leg walk cycles, 60 fps RMS audio-driven lip-sync, subtle Minecraft SFX, and YouTube Shorts safe-zone captions. Activate whenever the user asks for a 3D Minecraft animated Short, reel, or story video. Invoked with /minecraft.
---

# 3D Minecraft Viral Shorts — Merged Three.js Production Skill

> **Invocation:** this skill is invoked as `/minecraft` (originally titled "3d-minecraft-viral-shorts"). It is a production-spec skill: it locks the craft rules and hands them to the 3D/WebGL renderer of your choice — Three.js `r186` in the reference pipeline.

## 0. What's in this skill
- **This file** — the full spec: geometry, characters, lighting, camera, sound, export.
- **`refs/`** — the working reference pipeline from the original production machine: Playwright + headless-Chromium frame capture (`window.__renderFrame(t)` → screenshot per frame) piped to FFmpeg (`render_mp4.py`, `render_skel_4k60.py`), storyboards (`make_storyboard.py`), voice-over prep (`make_voiceover.py`), the restrained SFX mix (`build_sfx_mix.py`), and per-spec checkers (`verify.py`, `check_skel.py`, `check_speed.py`). **Note:** these scripts carry their original Windows paths (`d:\MINECRAFT 3D ANIMATION\...`, `http://localhost:8765/demo_v3.html`) — read them as recipes and port the paths/constants to your machine; they are reference material, not a turnkey installer.
- **`refs/yt_research/`** — transcripts + trimmed metadata of the tutorial videos whose craft this spec was distilled from.
- **`references/minecraft-3d-tutorial-act-script.pdf`** — the companion tutorial + example act script (image-based PDF).

## 1. Exact Minecraft Geometry & World Specs
- **Strict Voxel Grid Lock:** 16 px per block. Build strictly with real Minecraft shapes (**full block, slab, stairs, fence, glass pane, trapdoor**) — never `1.5`-block pillars or smooth curves.
- **Zero Circles Anywhere:** Replace clocks, moons, armrests, lights, and wheels with blocky voxel equivalents.
- **Seed-Based Houses & Real Doorways:** Generate varied houses from a seed (foundation → walls → windows → stairs roof → details). Every open doorway the camera sees through **must have a real room behind it**.
- **Terrain & Saturation:** Step hills **1 block at a time** with real dirt cliff sides and **green grass overhang lips**. Keep grass saturation at **~72%** (never 98% neon). Pull overly blue daylight skies **~40% toward gray**.
- **Signs:** Max **4 words per sign**, clean bold font, dark letters on a light board.
- **Foliage:** Alpha-cutout pixel textures (`alphaTest: 0.5`, `side: THREE.DoubleSide`, `NearestFilter`) — never solid plastic leaf cubes.
- **Interiors:** Spacious rooms using a disciplined palette (**charcoal/dark stone walls, pale stone floor, white trim, 1 accent color**) so characters pop cleanly off the room.
- **Never spoil the payoff early:** Keep reveals/intruders silhouetted or hidden until the final beat.

## 2. Characters, Faces, Rigging & Acting
- **Proportions & Pixel Spec:** Adults just under **2 blocks tall** (head ≈ `1/3` of body; kid ≈ `1/2`). **64×64 skin / 8×8 face pixel density** — clean smooth matte pixels, **zero random dirt speckles**.
- **Attached Shoulders & Walk Cycle:** Arms fold out of the torso shoulder (never floating boxes). Always swing **opposite arm with opposite leg**, with a crisp `~7 cm` bounce `4×/sec`.
- **Acting System:** Keep classic blocky mouths. Mix wide and tall eye styles in crowds. When surprised, eyes **barely grow** (`1.0 → 1.1` cell tall); the **brow + head** do the acting (**3-frame dip → 3-frame whip → 10-frame settle**). Hide face swaps inside **blinks**.

## 3. Lighting, Shaders & Conditional Effects
- **Dreamy Golden-Hour Bloom:** Three.js `r186` post-processing: `EffectComposer` → `RenderPass` → `UnrealBloomPass(halfRes, 0.36, 0.70, 0.80)` → `OutputPass`, plus subtle vintage radial vignette.
- **Character-Only 3-Point Film Light (NO face-attached lamp!):** Key light from the side, soft fill from camera, two subtle rim lights from behind to lift characters off dark rooms.
- **Conditional Effects Rule:** *"Don't add an effect — add the rule for where it belongs."*
  - **Sunbeams:** Max **2 soft wide beams**, placed **only in a real gap between shadows/buildings**.
  - **Fireflies:** **Night + open green land away from buildings only.**
  - **Indoors:** **No outdoor air particles/fireflies.**

## 4. Camera, Framing, Sound & Export Specs
- **Camera Almost Never Stops (~7% still):** Fast flying continuous `CatmullRomCurve3` camera (~**8% frame shift per second**). Hard-cut only when the story changes location or for deliberate B-roll.
- **Balanced 9:16 Portrait Framing:** Pull back (`fov: 48`, distance `6.0–9.5`) so speaking character, supporting cast, and rich world background read clearly together — no cramped face-only close-ups.
- **Audio & SFX Restraint:** Extract **60 fps RMS lip-sync** (`400 samples @ 24 kHz = 1 frame`) — **only the active speaker** moves their jaw/mouth. Add subtle Minecraft foley (footsteps, bone rattle, clicks, thuds). **Whoosh on only ~1 in 4 camera moves** (*"if you notice a sound, it's too loud"*).
- **Default Render Spec:** Vertical 4K **`2160×3840`** at **`60 fps`**, rendered via hardware ANGLE WebGL + piped directly to FFmpeg **`h264_nvenc`** (`yuv420p`, `cq 19`, `aac 256k`).
- **YouTube Shorts Safe-Zone Captions:** Lower-middle (`~24.5%` above bottom), short punchy chunks, color-coded per character.
- **Always approve still keyframes** before rendering the full 4K 60 fps MP4.

---
Licence: MIT — see [LICENSE](LICENSE) (© 2026 PSNarayananmc).

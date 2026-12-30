#!/bin/sh
# Score for the Mist Reel: the track as it is (it carries its own SFX), plus only the sounds the user asked for:
#  - the space-bar slam where the music stops (17.06 s; the user trimmed the track to 17.53 s) = the real hit from C113's own audio
#    (peak at src 16.327) layered with PREMIUM SFX "new click" (peak at 0.167 s)
#  - a click on each white mask of the second-last shot, one by one (14.28 light, 14.74 screen, 15.20 PC, 15.66 person; user 2026-10-04):
#    "new click" with its first transient (0.076 s) on the mask frame
#  - the Mac's own charging chime (macOS PowerChime connect_power.aif) when the MagSafe LED lights (film 9.03; user 2026-10-04)
#  - the book riffle (Content/Mist Reel/LDj_Audio_Book_Riffle_Through_V1.wav, its dense part from 0.28 s) under the page riffle (11.04; user)
# Then -14 LUFS, true peak <= -1 dBTP.
#   sh audio/mix.sh   -> audio/score.wav
cd "$(dirname "$0")"
SRC="../../../Content/Mist Reel"
CHIME="/System/Library/CoreServices/PowerChime.app/Contents/Resources/connect_power.aif"
ffmpeg -v error -y -i track.wav \
  -ss 16.0 -t 0.6 -i "$SRC/16Pro001_10032034_C113.mov" \
  -i "../../../PREMIUM SFX/new click.aac" \
  -i "$CHIME" \
  -i "$SRC/LDj_Audio_Book_Riffle_Through_V1.wav" \
  -filter_complex "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=120,volume=6dB,afade=t=out:st=0.45:d=0.15,adelay=16733|16733[slam];\
[2:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=5[c0][c1][c2][c3][c4];\
[c0]volume=-5dB,adelay=16893|16893[clk];\
[c1]volume=1dB,adelay=14204|14204[m1];[c2]volume=1dB,adelay=14664|14664[m2];[c3]volume=1dB,adelay=15124|15124[m3];[c4]volume=1dB,adelay=15584|15584[m4];\
[3:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=9dB,adelay=9015|9015[chime];\
[4:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0.28:0.98,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st=0.45:d=0.25,volume=-1dB,adelay=10980|10980[riff];\
[0:a][slam][clk][m1][m2][m3][m4][chime][riff]amix=inputs=9:normalize=0:duration=first,volume=0.2dB,aresample=192000,alimiter=limit=0.84:level=false,aresample=48000,atrim=0:17.53[a]" \
  -map "[a]" -ar 48000 -c:a pcm_f32le score.wav
ffmpeg -hide_banner -nostats -i score.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2

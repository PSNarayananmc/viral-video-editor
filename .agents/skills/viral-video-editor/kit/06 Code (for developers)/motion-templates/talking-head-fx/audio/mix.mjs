// Sound for the FX cut. Real samples on every transition: the Subject Reveal pack's three transition whooshes,
// the Film Burns pack's burn crackle, and from PREMIUM SFX the shutter, camera click and film projector.
// One synthesized impact under the drop. Song bed = Duomo "On a Mission" from v1 (drop at 14.1 s), ducked under the voice.
// Mixed, then one static gain to -14 LUFS integrated with a true-peak guard.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { Buf, SR, readWav, writeWav } from './lib.mjs';
import { impact, swell, keyTick, thock, tick, tap, chirp } from './instruments.mjs';

const dir = path.dirname(fileURLToPath(import.meta.url));
const TL = JSON.parse(fs.readFileSync(path.join(dir, '../timeline.json'), 'utf8'));
const FX = TL.fx;
const TK = JSON.parse(fs.readFileSync(path.join(dir, '../talk.json'), 'utf8')), W = i => TK.segments[i].words;

// decode any file to 48 kHz stereo float
function load(name) {
  const raw = execFileSync('ffmpeg', ['-v', 'error', '-i', path.join(dir, 'sfx', name + '.wav'), '-f', 'f32le', '-ac', '2', '-ar', String(SR), '-'], { maxBuffer: 1e8 });
  const n = raw.length / 8, L = new Float32Array(n), R = new Float32Array(n);
  for (let i = 0; i < n; i++) { L[i] = raw.readFloatLE(i * 8); R[i] = raw.readFloatLE(i * 8 + 4); }
  return { L, R, n };
}
const S = {};
for (const n of ['whoosh1', 'whoosh2', 'whoosh3', 'shutter', 'camclick', 'projector', 'click', 'burn13', 'burn01']) S[n] = load(n);

const music = readWav(path.join(dir, 'song-bed.wav'));
const fx = new Buf(music.n / SR);
// place(sample, film time, gain, [from, to] seconds inside the sample, fade-out seconds)
function place(name, t, g = 1, [a = 0, b = Infinity] = [], fade = 0.03) {
  const s = S[name], i0 = Math.round(a * SR), i1 = Math.min(s.n, Math.round(b * SR)), o = Math.round(t * SR), nf = Math.round(fade * SR);
  for (let i = i0; i < i1; i++) {
    const j = o + i - i0; if (j < 0 || j >= fx.n) continue;
    const env = Math.min(1, (i - i0) / 48, (i1 - i) / Math.max(1, nf));
    fx.L[j] += s.L[i] * g * env; fx.R[j] += s.R[i] * g * env;
  }
}

// intro: he flies in on white, the room wipes in
place('whoosh2', 0.0, 0.9);
place('whoosh3', FX.intro.reveal[0] - 0.05, 0.45);
// flash cutout: x-ray strobe, white frame, cut-in punch
place('camclick', FX.flash.T - 0.2, 1.1);
place('shutter', FX.flash.T - 0.1, 0.85, [0, 0.6]);
place('whoosh1', FX.flash.T - 0.04, 0.9);
// film burn: the pack's crackle peaks on the cut
place('burn13', FX.burn.T - 0.42, 1.6);
place('whoosh2', FX.burn.T - 0.15, 0.4);
// white mask 1: room burns out, ink strobe, he lands on white
place('whoosh2', FX.white1.T - 0.22, 0.7);
place('camclick', FX.white1.T - 0.07, 0.9);
place('shutter', FX.white1.T - 0.02, 0.75, [0, 0.6]);
// whip pan out of the white mask
place('whoosh3', FX.whip.T - 0.22, 1.0);
// drop: white mask 2 (music drops here too)
swell(fx, TL.songDrop, 0.7, 0.12, 160);
place('whoosh2', FX.white2.T - FX.white2.lead - 0.02, 0.7);
place('camclick', FX.white2.T - 0.07, 0.9);
place('shutter', FX.white2.T - 0.02, 0.85, [0, 0.6]);
impact(fx, TL.songDrop, 0.32);
place('whoosh1', FX.white2.rise[0] - 0.05, 0.45);
place('whoosh3', FX.white2.reveal[0] - 0.05, 0.5);
// film slip: projector gate + leak
place('projector', FX.slip.T - 0.3, 1.8, [0.05, 0.85], 0.15);
place('whoosh3', FX.slip.T - 0.16, 0.6);
place('burn01', FX.slip.T - 0.45, 0.8);
// infographics: counter ticks, bars, rings, the follow tap
for (let i = 0; i < 14; i++) keyTick(fx, Math.max(0, -0.2 + i * 0.05 * (1 + i * 0.06)), 0.1 * (1 - i / 16), 60 + i);
thock(fx, W(0)["doesn't"] + 0.25, 0.16); chirp(fx, W(0).customers + 0.05, 0.05, 900, 600, 0.08);
tick(fx, W(1).followers + 0.25, 0.08, 0.3, 3800); tick(fx, W(1).business - 0.05, 0.08, -0.3, 3200);
thock(fx, W(2).attention - 0.2, 0.14); thock(fx, W(2).trust - 0.45, 0.14);
[FX.white1.T + 0.06, W(3).trust + 0.18, W(3).conversion - 0.12].forEach((t, i) => thock(fx, t, 0.12 + i * 0.03));
[W(4).connects, W(4).all, W(4).three].forEach((t, i) => tick(fx, t, 0.09, (i - 1) * 0.3, 4200));
place('whoosh2', W(5).audience - 0.15, 0.3);
place('click', FX.slip.T + 0.2, 1.0);
tap(fx, TL.tap, 0.36, 0.2); chirp(fx, TL.tap + 0.04, 0.12, 900, 1900, 0.07);
// outro: last burn-out to white
place('whoosh2', FX.outro.T - 0.05, 0.55);
place('click', FX.outro.T + 0.3, 1.4);

// ---------------- mix (same chain as v1) ----------------
const end = Math.round(TL.duration * SR), fade = Math.round(0.4 * SR);
execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(dir, 'voice.wav'), '-af', 'alimiter=limit=0.5:attack=3:release=60:level=false', '-c:a', 'pcm_f32le', path.join(dir, 'voice_lim.wav')]);
const buf = fs.readFileSync(path.join(dir, 'voice_lim.wav'));
const off = buf.indexOf('data') + 8, V = new Float32Array(end);
for (let i = 0; i < end && off + i * 4 + 4 <= buf.length; i++) V[i] = buf.readFloatLE(off + i * 4);
// music ducks under speech (15 ms attack, 300 ms release)
const DUCK = +(process.env.DUCK || 10), MG = +(process.env.MG || 0.5), FXG = +(process.env.FXG || 1);
const duck = new Float32Array(end); let env = 0, peak = 0;
const aA = Math.exp(-1 / (0.015 * SR)), aR = Math.exp(-1 / (0.3 * SR));
for (let i = 0; i < end; i++) peak = Math.max(peak, Math.abs(V[i]));
for (let i = 0; i < end; i++) {
  const x = Math.abs(V[i]) / (peak || 1); env = x > env ? aA * env + (1 - aA) * x : aR * env + (1 - aR) * x;
  duck[i] = Math.pow(10, (-DUCK * Math.min(1, env * 6)) / 20);
}
const L = new Float32Array(end), R = new Float32Array(end);
for (let i = 0; i < end; i++) {
  const gg = i > end - fade ? (end - i) / fade : 1, v = V[i] * 1.5;
  L[i] = (Math.tanh((music.L[i] * MG * duck[i] + fx.L[i] * FXG) * 1.05) + v) * gg;
  R[i] = (Math.tanh((music.R[i] * MG * duck[i] + fx.R[i] * FXG) * 1.05) + v) * gg;
}
writeWav(path.join(dir, 'fx.wav'), fx.L.subarray(0, end), fx.R.subarray(0, end));
writeWav(path.join(dir, 'mix.wav'), L, R);
const inF = path.join(dir, 'mix.wav'), outF = path.join(dir, 'score.wav');
const r128 = f => {
  const o = execFileSync('sh', ['-c', `ffmpeg -hide_banner -nostats -i "${f}" -af ebur128=peak=true -f null - 2>&1`], { encoding: 'utf8' });
  const sum = o.slice(o.lastIndexOf('Summary:'));
  return { I: +sum.match(/I:\s+(-?[\d.]+)/)[1], TP: +sum.match(/Peak:\s+(-?[\d.]+)/)[1] };
};
const m0 = r128(inF); let gain = -14 - m0.I, m1;
for (let pass = 0; pass < 2; pass++) {
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', inF, '-af', `volume=${gain.toFixed(3)}dB,alimiter=limit=0.8:attack=2:release=40:level=false`, '-ar', '48000', '-c:a', 'pcm_s24le', outF]);
  m1 = r128(outF); gain += -14 - m1.I;
}
console.log(`voice + music/fx ${m0.I} LUFS -> gain ${gain.toFixed(2)} dB -> score.wav ${m1.I} LUFS, true peak ${m1.TP} dBTP`);
if (m1.TP > -1) console.warn('WARNING: true peak above -1 dBTP');

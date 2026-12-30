// Sound for the PNG-motion cut. Real samples on every move: the Subject Reveal pack's three whooshes on pushes, blob/band sweeps
// and prop entrances; the project's Pop.wav only on things that pop (dashed box, tags, profile card, follow tap); a click for the cursor.
// Synth swell + impact under the song drop. Song bed = Duomo "On a Mission" (drop at 14.1 s), ducked under the voice. No caption sounds.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { Buf, SR, readWav, writeWav } from './lib.mjs';
import { impact, swell, thock, tap, chirp } from './instruments.mjs';

const dir = path.dirname(fileURLToPath(import.meta.url));
const TL = JSON.parse(fs.readFileSync(path.join(dir, '../timeline.json'), 'utf8'));
const T = TL.T;
const TK = JSON.parse(fs.readFileSync(path.join(dir, '../talk.json'), 'utf8')), W = i => TK.segments[i].words;

// decode any file to 48 kHz stereo float
function load(name) {
  const raw = execFileSync('ffmpeg', ['-v', 'error', '-i', path.join(dir, 'sfx', name + '.wav'), '-f', 'f32le', '-ac', '2', '-ar', String(SR), '-'], { maxBuffer: 1e8 });
  const n = raw.length / 8, L = new Float32Array(n), R = new Float32Array(n);
  for (let i = 0; i < n; i++) { L[i] = raw.readFloatLE(i * 8); R[i] = raw.readFloatLE(i * 8 + 4); }
  return { L, R, n };
}
const S = {};
for (const n of ['whoosh1', 'whoosh2', 'whoosh3', 'camclick', 'click', 'pop']) S[n] = load(n);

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

// A. opening: pull-back, crowd rises, cash man swings in
place('whoosh2', 0.05, 0.5);
place('whoosh1', 0.3, 0.35);
place('whoosh3', W(0).customers - 0.36, 0.4);
// push into scene 1, cursor drags the box, crowd line, Atlas
place('whoosh3', T.push1 - 0.22, 1.0);
place('click', W(1).thousands - 0.2, 0.7);
place('pop', W(1).thousands + 0.3, 0.6);
place('whoosh1', W(1).followers + 0.02, 0.25);
place('whoosh1', W(1).and - 0.04, 0.55);
// blob sweep back to footage, "!!" behind the head, hands meet
place('whoosh2', T.blob - 0.26, 1.0);
place('whoosh3', W(2).attention - 0.26, 0.4);
place('whoosh1', W(2).trust - 0.46, 0.35);
thock(fx, W(2).trust + 0.2, 0.14);
// band swoosh into scene 2, cash stack tilts in, ring draws
place('whoosh2', T.band - 0.26, 0.9);
place('whoosh3', W(3).conversion - 0.54, 0.4);
chirp(fx, W(3).conversion - 0.08, 0.05, 700, 1300, 0.12);
// band lifts away, puzzle rises, three tags pop
place('whoosh3', T.bandUp - 0.22, 0.8);
place('whoosh1', W(4).connects - 0.34, 0.45);
[W(4).connects + 0.06, W(4).all + 0.02, W(4).three + 0.02].forEach((t, i) => place('pop', t, 0.55 + i * 0.08));
// drop: he rises into the sheet
swell(fx, TL.songDrop, 0.7, 0.12, 160);
impact(fx, T.drop, 0.32);
place('whoosh2', T.drop - 0.05, 0.7);
place('whoosh1', W(5).audience - 0.3, 0.3);
place('whoosh1', T.rise[0] - 0.05, 0.35);
place('whoosh3', T.reveal[0] - 0.05, 0.5);
// crown drops onto his head
place('whoosh3', W(5).choose - 0.34, 0.4);
thock(fx, W(5).choose + 0.05, 0.14);
// push into the follow scene: card, pixel hand, tap
place('whoosh3', T.push2 - 0.22, 1.0);
place('pop', W(6).follow + 0.32, 0.7);
place('click', TL.tap - 0.02, 1.0);
place('pop', TL.tap + 0.02, 0.6);
tap(fx, TL.tap, 0.3, 0.2);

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

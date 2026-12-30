// Onset map of the supplied track (audio/track.wav): per 10 ms frame the kick band, the hat band and overall loudness.
//   node audio/onsets.mjs [in.wav] [out.json]   (default track.wav -> onsets.json) (peaks with strength) + a text energy strip
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { SR, Biquad } from './lib.mjs';
const dir = path.dirname(fileURLToPath(import.meta.url));
const b = fs.readFileSync(path.join(dir, process.argv[2] || 'track.wav'));
const off = b.indexOf('data') + 8, n = Math.floor((b.length - off) / 8);
const hop = SR / 100, frames = Math.floor(n / hop);
const lo = new Biquad('lp', 150, 0.7), hi = new Biquad('hp', 3000, 0.7), md = new Biquad('bp', 900, 0.7);
const eLo = [], eHi = [], eMd = [], rms = [];
for (let f = 0; f < frames; f++) {
  let a = 0, c = 0, m = 0, t = 0;
  for (let j = 0; j < hop; j++) { const i = f * hop + j, x = (b.readFloatLE(off + i * 8) + b.readFloatLE(off + i * 8 + 4)) / 2; const l = lo.run(x), h = hi.run(x), q = md.run(x); a += l * l; c += h * h; m += q * q; t += x * x; }
  eLo.push(Math.log1p(1000 * a / hop)); eHi.push(Math.log1p(1000 * c / hop)); eMd.push(Math.log1p(1000 * m / hop)); rms.push(10 * Math.log10(t / hop + 1e-10));
}
const flux = eLo.map((v, f) => f ? Math.max(0, v - eLo[f - 1]) + 0.5 * Math.max(0, eHi[f] - eHi[f - 1]) + 0.5 * Math.max(0, eMd[f] - eMd[f - 1]) : 0);
const peaks = [];
for (let f = 2; f < frames - 2; f++) {
  const v = flux[f]; if (v < 0.25) continue;
  let isMax = true; for (let d = -6; d <= 6; d++) if (d && flux[f + d] > v) isMax = false;
  if (isMax) peaks.push({ t: f / 100, s: +v.toFixed(2), lo: +(eLo[f + 2] - eLo[f - 2]).toFixed(2), hi: +(eHi[f + 2] - eHi[f - 2]).toFixed(2) });
}
fs.writeFileSync(path.join(dir, process.argv[3] || 'onsets.json'), JSON.stringify({ peaks, rms: rms.map(v => +v.toFixed(1)) }));
console.log('peaks', peaks.length);
for (const p of peaks) console.log(p.t.toFixed(2).padStart(6), String(p.s).padStart(5), 'lo', String(p.lo).padStart(5), 'hi', String(p.hi).padStart(5), '#'.repeat(Math.round(p.s * 8)));
let s = ''; for (let f = 0; f < frames; f += 25) s += `${(f / 100).toFixed(2)} ${rms[f].toFixed(0)}  `; console.log(s);

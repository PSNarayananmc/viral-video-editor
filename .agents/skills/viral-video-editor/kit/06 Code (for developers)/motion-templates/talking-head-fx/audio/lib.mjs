// Minimal offline DSP kit. Everything is deterministic: noise comes from
// mulberry32 with a fixed seed, never Math.random.
import fs from 'node:fs';

export const SR = 48000;
const TAU = Math.PI * 2;

export function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export class Buf {
  constructor(sec) {
    this.n = Math.ceil(sec * SR);
    this.L = new Float32Array(this.n);
    this.R = new Float32Array(this.n);
  }
  // pan: -1 left … +1 right, equal-power
  add(i, s, pan = 0) {
    if (i < 0 || i >= this.n) return;
    const a = (pan + 1) * Math.PI / 4;
    this.L[i] += s * Math.cos(a) * Math.SQRT2;
    this.R[i] += s * Math.sin(a) * Math.SQRT2;
  }
  mix(other, g = 1) {
    for (let i = 0; i < this.n; i++) { this.L[i] += other.L[i] * g; this.R[i] += other.R[i] * g; }
    return this;
  }
}

// RBJ cookbook biquad, coefficients recomputable per sample for sweeps.
export class Biquad {
  constructor(type = 'lp', f = 1000, q = 0.707) { this.x1 = this.x2 = this.y1 = this.y2 = 0; this.type = type; this.set(f, q); }
  set(f, q = this.q) {
    this.q = q;
    const w = TAU * Math.min(f, SR * 0.45) / SR, c = Math.cos(w), s = Math.sin(w), al = s / (2 * q);
    let b0, b1, b2;
    if (this.type === 'lp') { b0 = (1 - c) / 2; b1 = 1 - c; b2 = (1 - c) / 2; }
    else if (this.type === 'hp') { b0 = (1 + c) / 2; b1 = -(1 + c); b2 = (1 + c) / 2; }
    else { b0 = al; b1 = 0; b2 = -al; } // bp, constant peak gain
    const a0 = 1 + al;
    this.b0 = b0 / a0; this.b1 = b1 / a0; this.b2 = b2 / a0; this.a1 = -2 * c / a0; this.a2 = (1 - al) / a0;
  }
  run(x) {
    const y = this.b0 * x + this.b1 * this.x1 + this.b2 * this.x2 - this.a1 * this.y1 - this.a2 * this.y2;
    this.x2 = this.x1; this.x1 = x; this.y2 = this.y1; this.y1 = y;
    return y;
  }
}

function blep(t, dt) {
  if (t < dt) { t /= dt; return t + t - t * t - 1; }
  if (t > 1 - dt) { t = (t - 1) / dt; return t * t + t + t + 1; }
  return 0;
}
export function sawOsc() {
  let ph = 0;
  return f => { const dt = f / SR; ph += dt; ph -= Math.floor(ph); return 2 * ph - 1 - blep(ph, dt); };
}
export function squareOsc() {
  let ph = 0;
  return f => {
    const dt = f / SR; ph += dt; ph -= Math.floor(ph);
    let v = ph < 0.5 ? 1 : -1;
    v += blep(ph, dt); v -= blep((ph + 0.5) % 1, dt);
    return v;
  };
}
export function sineOsc() { let ph = 0; return f => { ph += f / SR; ph -= Math.floor(ph); return Math.sin(TAU * ph); }; }

export const cents = c => Math.pow(2, c / 1200);
export const noteHz = n => 440 * Math.pow(2, (n - 69) / 12); // MIDI

// ---------- WAV I/O (32-bit float, stereo) ----------
export function writeWav(path, L, R) {
  const n = L.length, data = Buffer.alloc(n * 8);
  for (let i = 0; i < n; i++) { data.writeFloatLE(L[i], i * 8); data.writeFloatLE(R[i], i * 8 + 4); }
  const h = Buffer.alloc(44);
  h.write('RIFF', 0); h.writeUInt32LE(36 + data.length, 4); h.write('WAVE', 8);
  h.write('fmt ', 12); h.writeUInt32LE(16, 16); h.writeUInt16LE(3, 20); h.writeUInt16LE(2, 22);
  h.writeUInt32LE(SR, 24); h.writeUInt32LE(SR * 8, 28); h.writeUInt16LE(8, 32); h.writeUInt16LE(32, 34);
  h.write('data', 36); h.writeUInt32LE(data.length, 40);
  fs.writeFileSync(path, Buffer.concat([h, data]));
}
export function readWav(path) {
  const b = fs.readFileSync(path);
  const n = b.readUInt32LE(40) / 8, L = new Float32Array(n), R = new Float32Array(n);
  for (let i = 0; i < n; i++) { L[i] = b.readFloatLE(44 + i * 8); R[i] = b.readFloatLE(48 + i * 8); }
  return { L, R, n };
}

// Beat grid helper shared by sfx: fractional beat -> seconds by interpolation.
export function beatTime(beats, x) {
  const i = Math.floor(x), f = x - i;
  if (i >= beats.length - 1) { const p = beats[beats.length - 1] - beats[beats.length - 2]; return beats[beats.length - 1] + (x - (beats.length - 1)) * p; }
  if (i < 0) return beats[0] + x * (beats[1] - beats[0]);
  return beats[i] + f * (beats[i + 1] - beats[i]);
}

// Small stereo Schroeder reverb (4 combs + 2 allpasses per side), returns a wet Buf.
export function reverb(src, { decay = 0.84, damp = 0.35, wet = 1 } = {}) {
  const out = new Buf(src.n / SR);
  const run = (x, y, spread) => {
    const combs = [1557, 1617, 1491, 1422].map(l => ({ b: new Float32Array(l + spread), i: 0, f: 0 }));
    const aps = [556, 441].map(l => ({ b: new Float32Array(l + spread), i: 0 }));
    for (let n = 0; n < x.length; n++) {
      let s = 0;
      for (const c of combs) { const o = c.b[c.i]; c.f = o * (1 - damp) + c.f * damp; c.b[c.i] = x[n] * 0.015 + c.f * decay; c.i = (c.i + 1) % c.b.length; s += o; }
      for (const a of aps) { const o = a.b[a.i]; const v = s + o * 0.5; a.b[a.i] = v; a.i = (a.i + 1) % a.b.length; s = o - v * 0.5; }
      y[n] = s * wet;
    }
  };
  run(src.L, out.L, 0); run(src.R, out.R, 23);
  return out;
}

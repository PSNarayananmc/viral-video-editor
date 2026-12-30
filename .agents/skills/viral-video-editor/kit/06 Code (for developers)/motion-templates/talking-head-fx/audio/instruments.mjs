// Voices. Each writes into a Buf starting at t0 (seconds).
import { SR, Biquad, sawOsc, squareOsc, sineOsc, cents, mulberry32 } from './lib.mjs';

const rng = mulberry32(0x6b72766f);
const noise = () => rng() * 2 - 1;
const at = t0 => Math.round(t0 * SR);

export function kick(buf, t0, g = 1) {
  const s0 = at(t0), n = Math.round(0.5 * SR), osc = sineOsc(), hp = new Biquad('hp', 1800, 0.7);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    const f = 46 + 130 * Math.exp(-t * 32);
    const env = Math.exp(-t * 9.5) * Math.min(1, t / 0.0015);
    let s = osc(f) * env + hp.run(noise()) * Math.exp(-t * 260) * 0.35;
    buf.add(s0 + i, Math.tanh(s * 1.6) * g);
  }
}

export function clap(buf, t0, g = 1, pan = 0) {
  const s0 = at(t0), n = Math.round(0.3 * SR), bp = new Biquad('bp', 1500, 0.9), body = sineOsc();
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    let env = t < 0.028 ? Math.exp(-((t % 0.0095) * 320)) : Math.exp(-(t - 0.022) * 17);
    const s = bp.run(noise()) * env * 2.2 + body(195) * Math.exp(-t * 34) * 0.35;
    buf.add(s0 + i, s * g, pan);
  }
}

export function hat(buf, t0, g = 1, open = false, pan = 0) {
  const s0 = at(t0), n = Math.round((open ? 0.3 : 0.07) * SR), hp = new Biquad('hp', 7500, 0.8);
  const k = open ? 13 : 75;
  for (let i = 0; i < n; i++) { const t = i / SR; buf.add(s0 + i, hp.run(noise()) * Math.exp(-t * k) * g, pan); }
}

export function bass(buf, t0, f, dur, g = 1) {
  const s0 = at(t0), n = Math.round((dur + 0.05) * SR), a = sawOsc(), sub = sineOsc(), lp = new Biquad('lp', 400, 1.1);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    lp.set(160 + 1300 * Math.exp(-t * 16), 1.1);
    const env = Math.min(1, t / 0.003) * (t > dur ? Math.max(0, 1 - (t - dur) / 0.05) : 1);
    const s = lp.run(a(f)) * 0.8 + sub(f) * 0.55;
    buf.add(s0 + i, Math.tanh(s * env * 1.3) * g);
  }
}

export function stab(buf, t0, freqs, g = 1, dur = 0.42, cut = 2600) {
  const s0 = at(t0), n = Math.round(dur * SR);
  freqs.forEach((f, k) => {
    const oa = sawOsc(), ob = sawOsc(), la = new Biquad('lp', cut, 0.9), lb = new Biquad('lp', cut, 0.9);
    const pan = (k - (freqs.length - 1) / 2) * 0.35;
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      if ((i & 31) === 0) { const c = 500 + cut * Math.exp(-t * 9); la.set(c); lb.set(c); }
      const env = Math.min(1, t / 0.004) * Math.exp(-t * 6.5) * (1 - i / n);
      buf.add(s0 + i, la.run(oa(f * cents(-9))) * env * g / freqs.length, pan - 0.25);
      buf.add(s0 + i, lb.run(ob(f * cents(9))) * env * g / freqs.length, pan + 0.25);
    }
  });
}

// Sustained chord with an exponential filter sweep from c0 to c1 over the span.
export function pad(buf, t0, t1, freqs, g = 1, c0 = 500, c1 = 2000, rel = 0.6) {
  const s0 = at(t0), span = t1 - t0, n = Math.round((span + rel) * SR);
  freqs.forEach((f, k) => {
    const oa = sawOsc(), ob = sawOsc(), la = new Biquad('lp', c0, 0.7), lb = new Biquad('lp', c0, 0.7);
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      if ((i & 63) === 0) { const c = c0 * Math.pow(c1 / c0, Math.min(1, t / span)); la.set(c); lb.set(c); }
      const env = Math.min(1, t / 0.25) * (t > span ? Math.max(0, 1 - (t - span) / rel) : 1);
      buf.add(s0 + i, la.run(oa(f * cents(-12))) * env * g / freqs.length, -0.6);
      buf.add(s0 + i, lb.run(ob(f * cents(12))) * env * g / freqs.length, 0.6);
    }
  });
}

export function pluck(buf, t0, f, g = 1, pan = 0, decay = 26, cut = 3200) {
  const s0 = at(t0), n = Math.round(0.35 * SR), o = squareOsc(), lp = new Biquad('lp', cut, 0.8);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    if ((i & 31) === 0) lp.set(400 + cut * Math.exp(-t * 20));
    buf.add(s0 + i, lp.run(o(f)) * Math.min(1, t / 0.002) * Math.exp(-t * decay) * g, pan);
  }
}

export function bell(buf, t0, f, g = 1, pan = 0, len = 0.6) {
  const s0 = at(t0), n = Math.round(len * SR), a = sineOsc(), b = sineOsc(), c = sineOsc();
  for (let i = 0; i < n; i++) {
    const t = i / SR, env = Math.min(1, t / 0.002) * Math.exp(-t * (6 / len));
    const s = a(f) + b(f * 2.01) * 0.35 * Math.exp(-t * 14) + c(f * 3.02) * 0.12 * Math.exp(-t * 30);
    buf.add(s0 + i, s * env * g, pan);
  }
}

// Filtered-noise whoosh that PEAKS at tEnd (the cue) and dies quickly after.
export function whoosh(buf, tEnd, dur = 0.4, g = 1, fLo = 300, fHi = 4200, panFrom = -0.6, panTo = 0.6) {
  const tail = 0.12, s0 = at(tEnd - dur), n = Math.round((dur + tail) * SR), bp = new Biquad('bp', fLo, 1.4);
  for (let i = 0; i < n; i++) {
    const t = i / SR, x = Math.min(1, t / dur);
    if ((i & 31) === 0) bp.set(fLo * Math.pow(fHi / fLo, x), 1.4);
    const env = t <= dur ? x * x * x : Math.exp(-(t - dur) * 40);
    buf.add(s0 + i, bp.run(noise()) * env * g * 2.4, panFrom + (panTo - panFrom) * x);
  }
}

export function riser(buf, t0, t1, g = 1) {
  const s0 = at(t0), n = Math.round((t1 - t0) * SR), bp = new Biquad('bp', 300, 2), o = sineOsc();
  for (let i = 0; i < n; i++) {
    const x = i / n;
    if ((i & 31) === 0) bp.set(300 * Math.pow(24, x), 2);
    const env = x * x;
    buf.add(s0 + i, (bp.run(noise()) * 2.2 + o(170 * Math.pow(6, x)) * 0.12) * env * g, Math.sin(x * 18) * 0.4);
  }
}

export function impact(buf, t0, g = 1) {
  const s0 = at(t0), n = Math.round(1.8 * SR), sub = sineOsc(), hp = new Biquad('hp', 2800, 0.7);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    const s = sub(34 + 30 * Math.exp(-t * 5)) * Math.exp(-t * 2.3) * 0.9 + hp.run(noise()) * Math.exp(-t * 3.2) * 0.32;
    buf.add(s0 + i, Math.tanh(s * 1.4) * g);
  }
}

export function tap(buf, t0, g = 1, pan = 0) {
  const s0 = at(t0), n = Math.round(0.06 * SR), a = sineOsc(), b = sineOsc(), hp = new Biquad('hp', 3000, 0.7);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    const s = (a(1850) * 0.6 + b(920) * 0.5) * Math.exp(-t * 95) + hp.run(noise()) * Math.exp(-t * 600) * 0.4;
    buf.add(s0 + i, s * g, pan);
  }
}

export function keyTick(buf, t0, g = 1, seed = 1) {
  const r = mulberry32(seed), s0 = at(t0), n = Math.round(0.03 * SR), bp = new Biquad('bp', 2600 + r() * 2200, 1.8), o = sineOsc();
  const f = 1900 + r() * 900, pan = (r() - 0.5) * 0.5;
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    buf.add(s0 + i, (bp.run(noise()) * Math.exp(-t * 420) * 1.6 + o(f) * Math.exp(-t * 260) * 0.25) * g, pan);
  }
}

export function thock(buf, t0, g = 1) {
  const s0 = at(t0), n = Math.round(0.12 * SR), o = sineOsc(), bp = new Biquad('bp', 1200, 1);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    buf.add(s0 + i, (o(360 * Math.exp(-t * 6)) * Math.exp(-t * 45) + bp.run(noise()) * Math.exp(-t * 300) * 0.8) * g);
  }
}

export function chirp(buf, t0, g = 1, f0 = 600, f1 = 1500, len = 0.07) {
  const s0 = at(t0), n = Math.round((len + 0.05) * SR), o = sineOsc();
  for (let i = 0; i < n; i++) {
    const t = i / SR, x = Math.min(1, t / len);
    buf.add(s0 + i, o(f0 * Math.pow(f1 / f0, x)) * Math.min(1, t / 0.002) * Math.exp(-t * 28) * g);
  }
}

export function blip(buf, t0, f, g = 1, pan = 0) {
  const s0 = at(t0), n = Math.round(0.04 * SR), o = sineOsc();
  for (let i = 0; i < n; i++) { const t = i / SR; buf.add(s0 + i, o(f) * Math.min(1, t / 0.001) * Math.exp(-t * 110) * g, pan); }
}

// ---- cinematic additions ----
// Sine drone with slow detune beating; fades in/out.
export function drone(buf, t0, t1, f, g = 1, fadeIn = 0.8, fadeOut = 0.8) {
  const s0 = at(t0), n = Math.round((t1 - t0 + fadeOut) * SR), a = sineOsc(), b = sineOsc(), c = sineOsc();
  for (let i = 0; i < n; i++) {
    const t = i / SR, span = t1 - t0;
    const env = Math.min(1, t / fadeIn) * (t > span ? Math.max(0, 1 - (t - span) / fadeOut) : 1);
    const s = a(f) * 0.6 + b(f * cents(7)) * 0.3 + c(f * 2 * cents(-5)) * 0.12;
    buf.add(s0 + i, s * env * g, Math.sin(t * 0.7) * 0.3);
  }
}
// Soft felt-piano-ish note: sine + a little 2nd/3rd partial, hammer noise, long decay.
export function keyNote(buf, t0, f, g = 1, pan = 0, len = 2.2) {
  const s0 = at(t0), n = Math.round(len * SR), a = sineOsc(), b = sineOsc(), c = sineOsc(), lp = new Biquad('lp', 2400, 0.7);
  for (let i = 0; i < n; i++) {
    const t = i / SR, env = Math.min(1, t / 0.004) * Math.exp(-t * (3.2 / len)) * (1 - i / n);
    const s = a(f) + b(f * 2.003) * 0.28 * Math.exp(-t * 3) + c(f * 3.01) * 0.08 * Math.exp(-t * 7) + lp.run(noise()) * 0.05 * Math.exp(-t * 60);
    buf.add(s0 + i, s * env * g, pan);
  }
}
// Heartbeat-ish sub thump (softer and rounder than kick).
export function thump(buf, t0, g = 1) {
  const s0 = at(t0), n = Math.round(0.45 * SR), o = sineOsc();
  for (let i = 0; i < n; i++) {
    const t = i / SR, f = 42 + 60 * Math.exp(-t * 26);
    buf.add(s0 + i, Math.tanh(o(f) * Math.exp(-t * 8) * Math.min(1, t / 0.003) * 1.4) * g);
  }
}
// Clock tick: short filtered click.
export function tick(buf, t0, g = 1, pan = 0, f = 3200) {
  const s0 = at(t0), n = Math.round(0.03 * SR), bp = new Biquad('bp', f, 3), o = sineOsc();
  for (let i = 0; i < n; i++) { const t = i / SR; buf.add(s0 + i, (bp.run(noise()) * 2.2 * Math.exp(-t * 260) + o(f * 0.6) * 0.15 * Math.exp(-t * 180)) * g, pan); }
}
// Reverse swell: noise + tone rising INTO tEnd (a "suck-in" before a hit).
export function swell(buf, tEnd, dur = 0.8, g = 1, f = 220) {
  const s0 = at(tEnd - dur), n = Math.round(dur * SR), bp = new Biquad('bp', 400, 0.9), o = sineOsc();
  for (let i = 0; i < n; i++) {
    const x = i / n; if ((i & 31) === 0) bp.set(300 + 5200 * x * x, 0.9);
    const env = Math.pow(x, 2.6);
    buf.add(s0 + i, (bp.run(noise()) * 1.6 + o(f * (1 + x * 0.5)) * 0.25) * env * g, Math.sin(x * 9) * 0.3);
  }
}

// Electric zap for a neon strike: a crackle burst + a mains-hum buzz, short. `hit` = the first strike (louder, with a sub thump).
export function zap(buf, t0, g = 1, hit = false, pan = 0) {
  const s0 = at(t0), n = Math.round((hit ? 0.12 : 0.05) * SR), bp = new Biquad('bp', 4200, 1.2), hp = new Biquad('hp', 900, 0.7), sq = squareOsc(), sub = sineOsc();
  for (let i = 0; i < n; i++) {
    const t = i / SR, env = Math.min(1, t / 0.0015) * Math.exp(-t * (hit ? 28 : 60));
    const crackle = bp.run(noise()) * (0.6 + 0.4 * (noise() > 0.2 ? 1 : 0));
    const hum = hp.run(sq(100) * 0.5 + sq(150) * 0.25);
    let s = (crackle * 1.8 + hum * 0.55) * env;
    if (hit) s += sub(70 * Math.exp(-t * 8) + 40) * Math.exp(-t * 18) * 0.6;
    buf.add(s0 + i, Math.tanh(s * 1.2) * g, pan);
  }
}

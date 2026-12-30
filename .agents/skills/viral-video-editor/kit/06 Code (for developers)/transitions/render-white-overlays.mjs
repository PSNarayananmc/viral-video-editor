// White transition overlays: white on black, 1080x1920 @30fps. Use Screen blend (or as a luma matte).
import { spawn } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs';
const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true });
const W = 1080, H = 1920, FPS = 30, SUB = 8;
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const ease = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; // easeInOutCubic
const smoother = x => { x = Math.min(1, Math.max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10); };
function render(name, frames, fn) {
  return new Promise(res => {
    const ff = spawn('ffmpeg', ['-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',`${W}x${H}`,'-r',String(FPS),'-i','-',
      '-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart', path.join(OUT, name + '.mp4')]);
    ff.on('close', res);
    const acc = new Float32Array(W * H), buf = Buffer.alloc(W * H);
    for (let f = 0; f < frames; f++) {
      acc.fill(0);
      for (let s = 0; s < SUB; s++) { const t = (f + (s + 0.5) / SUB - 0.5) / FPS; fn(acc, t, 1 / SUB); }
      for (let i = 0; i < acc.length; i++) buf[i] = Math.max(0, Math.min(255, Math.round(acc[i] * 255)));
      ff.stdin.write(Buffer.from(buf));
    }
    ff.stdin.end();
  });
}
const fill = (acc, v, w) => { if (v > 0) for (let i = 0; i < acc.length; i++) acc[i] += v * w; };
// flash: fast in, short hold, eased out
const flash = (inT, hold, outT) => (acc, t, w) => {
  let v = t < inT ? smoother(t / inT) : t < inT + hold ? 1 : 1 - smoother((t - inT - hold) / outT); fill(acc, Math.max(0, v), w);
};
// edge-based sheet: p(t) = position of the leading edge in 0..1 along axis, soft feather (px)
function sheet(axis, dir, posFn, feather = 60) {
  return (acc, t, w) => {
    const [a, b] = posFn(t); // covered span [a,b] in 0..1 along the travel axis (in travel direction)
    const len = axis === 'y' ? H : W;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      let u = (axis === 'y' ? y : x) / len; if (dir < 0) u = 1 - u;
      const px = u * len, v = ss(a * len - feather, a * len + feather, px) * (1 - ss(b * len - feather, b * len + feather, px));
      if (v > 0) acc[y * W + x] += v * w;
    }
  };
}
const D = 0.6; // pass duration (s)
const pass2 = t => { const x = Math.min(1, Math.max(0, t / D)); const head = 1.15 * ease(Math.min(1, x / 0.55)) - 0.075; const tailE = 1.15 * ease(Math.max(0, (x - 0.45) / 0.55)) - 0.075; return [tailE, head + 0.0]; };
const passFn = t => { const [tail, head] = pass2(t); return [tail, head]; };
// u = 0 at entry side. Covered where tail <= u <= head... our sheet() treats [a,b] as covered span.
const rise = t => { const x = smoother(Math.min(1, t / 0.7)); return [0 - 0.05, x * 1.1]; }; // rise from bottom (dir -1 on y), then hold
const jobs = [
  ['White Flash - Quick (0.5s)', 15, flash(0.07, 0.07, 0.36)],
  ['White Flash - Soft (1s)', 30, flash(0.17, 0.1, 0.73)],
  ['White Dip - Hold (1.5s)', 45, flash(0.27, 0.6, 0.63)],
  ['White Sheet Pass - Up', 22, sheet('y', -1, passFn)],
  ['White Sheet Pass - Down', 22, sheet('y', 1, passFn)],
  ['White Sheet Pass - Left', 22, sheet('x', -1, passFn)],
  ['White Sheet Pass - Right', 22, sheet('x', 1, passFn)],
  ['White Sheet Rise + Hold (for full-screen graphics)', 75, sheet('y', -1, rise, 40)],
];
for (const [n, fr, fn] of jobs) { await render(n, fr, fn); console.log('done', n); }

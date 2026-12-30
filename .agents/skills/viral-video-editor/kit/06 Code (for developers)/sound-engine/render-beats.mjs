import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { Buf, SR, writeWav, reverb, noteHz } from './lib.mjs';
import * as I from './instruments.mjs';
const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true }); fs.mkdirSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'tmp'), { recursive: true });
function master(b, name, lufs = -16) {
  const f = path.join(path.dirname(new URL(import.meta.url).pathname), 'tmp', 'beat.wav'); writeWav(f, b.L, b.R);
  execFileSync('ffmpeg', ['-v','error','-y','-i',f,'-af',`loudnorm=I=${lufs}:TP=-1.5:LRA=11,aresample=48000`,'-c:a','pcm_s24le',path.join(OUT,name+'.wav')]);
  execFileSync('ffmpeg', ['-v','error','-y','-i',path.join(OUT,name+'.wav'),'-c:a','libmp3lame','-b:a','320k',path.join(OUT,name+'.mp3')]);
  fs.rmSync(path.join(OUT,name+'.wav'));
}
// Beat 1: "Late Night Build" — 90 BPM, chill tech groove. 16 bars.
{
  const bpm = 90, sp = 60 / bpm, bars = 16, len = bars * 4 * sp + 2, b = new Buf(len), keys = new Buf(len);
  const prog = [[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]]; // Am7 Fmaj7 Cmaj7 G7(ish)
  for (let bar = 0; bar < bars; bar++) {
    const t = bar * 4 * sp, ch = prog[bar % 4];
    I.pad(keys, t, t + 4 * sp - 0.05, ch.map(noteHz), bar < 2 ? 0.35 : 0.5, 400, 1600, 0.5);
    if (bar >= 2) {
      [0, 2.5].forEach(x => I.kick(b, t + x * sp, 0.95)); if (bar % 2) I.kick(b, t + 3.25 * sp, 0.5);
      [1, 3].forEach(x => I.clap(b, t + x * sp, 0.55));
      for (let h = 0; h < 8; h++) I.hat(b, t + h * sp / 2 + (h % 2 ? 0.025 : 0), h % 2 ? 0.25 : 0.4, h === 7 && bar % 4 === 3, 0.2);
      I.bass(b, t, noteHz(ch[0] - 24), sp * 1.4, 0.7); I.bass(b, t + 2.5 * sp, noteHz(ch[0] - 24), sp * 0.9, 0.55); I.bass(b, t + 3.5 * sp, noteHz(ch[1] - 24), sp * 0.4, 0.5);
    }
    if (bar >= 4) [0, 0.75, 1.5, 2.5, 3].forEach((x, k) => I.pluck(keys, t + x * sp, noteHz(ch[(k + bar) % 4] + 12), 0.28, (k % 2 ? 0.4 : -0.4)));
  }
  b.mix(keys, 1).mix(reverb(keys, { decay: 0.85 }), 0.6);
  master(b, 'Late Night Build (90 BPM, loop)');
}
// Beat 2: "Launch Day" — 120 BPM driving, riser into a drop at bar 9. 16 bars.
{
  const bpm = 120, sp = 60 / bpm, bars = 16, len = bars * 4 * sp + 2.5, b = new Buf(len), syn = new Buf(len);
  const prog = [[50,53,57,60],[46,50,53,57],[48,52,55,59],[45,48,52,55]]; // Dm7 Bbmaj7 Cmaj7 Am7
  for (let bar = 0; bar < bars; bar++) {
    const t = bar * 4 * sp, ch = prog[bar % 4], drop = bar >= 8;
    for (let k = 0; k < 8; k++) I.stab(syn, t + k * sp / 2, ch.map(f => noteHz(f + 12)), (k % 2 ? 0.18 : 0.3) * (drop ? 1 : 0.7), 0.22, drop ? 3200 : 1800);
    for (let q = 0; q < 4; q++) { if (drop || bar >= 4) I.kick(b, t + q * sp, 1); }
    if (bar >= 4) { [1, 3].forEach(x => I.clap(b, t + x * sp, 0.6)); for (let h = 0; h < 8; h++) I.hat(b, t + h * sp / 2, h % 2 ? 0.45 : 0.2, h % 2 === 1 && drop, 0.25); }
    if (drop) for (let e = 0; e < 8; e++) I.bass(b, t + e * sp / 2 + sp / 4, noteHz(ch[0] - 24), sp * 0.22, 0.65);
  }
  I.riser(b, 6 * 4 * sp, 8 * 4 * sp - 0.02, 0.5); I.impact(b, 8 * 4 * sp, 0.8);
  b.mix(syn, 1).mix(reverb(syn, { decay: 0.8 }), 0.35);
  master(b, 'Launch Day (120 BPM, drop at 0-16)');
}
console.log('ok');

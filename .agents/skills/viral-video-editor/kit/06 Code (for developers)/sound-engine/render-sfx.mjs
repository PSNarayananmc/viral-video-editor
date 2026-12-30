import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { Buf, SR, writeWav, reverb, noteHz } from './lib.mjs';
import * as I from './instruments.mjs';
const OUT = process.argv[2]; const tmp = path.join(path.dirname(new URL(import.meta.url).pathname), 'tmp'); fs.mkdirSync(tmp, { recursive: true });
function save(dir, name, sec, draw, { verb = 0, peakDb = -1 } = {}) {
  let b = new Buf(sec); draw(b);
  if (verb) { const w = reverb(b, { decay: 0.86 }); b.mix(w, verb); }
  let pk = 0; for (let i = 0; i < b.n; i++) pk = Math.max(pk, Math.abs(b.L[i]), Math.abs(b.R[i]));
  let end = b.n; const thr = pk * 0.0005; while (end > 1 && Math.abs(b.L[end - 1]) < thr && Math.abs(b.R[end - 1]) < thr) end--;
  end = Math.min(b.n, end + Math.round(0.02 * SR));
  const g = Math.pow(10, peakDb / 20) / (pk || 1), L = b.L.slice(0, end).map(x => x * g), R = b.R.slice(0, end).map(x => x * g);
  const fade = Math.min(480, end); for (let i = 0; i < fade; i++) { const k = i / fade; L[end - 1 - i] *= k; R[end - 1 - i] *= k; }
  const f = path.join(tmp, 'x.wav'); writeWav(f, L, R); const d = path.join(OUT, dir); fs.mkdirSync(d, { recursive: true });
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', f, '-c:a', 'pcm_s24le', '-ar', '48000', path.join(d, name + '.wav')]);
}
// Whooshes & transitions
const W = '01 Whooshes & Transitions';
[[0.25,500,6000,'Whoosh Fast'],[0.4,300,4200,'Whoosh Medium'],[0.7,200,3200,'Whoosh Slow'],[0.35,800,9000,'Whoosh Bright'],[0.5,150,1800,'Whoosh Dark']].forEach(([d,lo,hi,n],k)=>{
  save(W, `${n} L-R`, d+0.3, b=>I.whoosh(b,d,d,1,lo,hi,-0.7,0.7));
  save(W, `${n} R-L`, d+0.3, b=>I.whoosh(b,d,d,1,lo,hi,0.7,-0.7));
});
save(W,'Whip Pan Swish',0.5,b=>{I.whoosh(b,0.2,0.2,1,900,8000,-0.9,0.9);I.whoosh(b,0.24,0.22,0.5,300,2000,-0.9,0.9);});
save(W,'White Flash Hit',1.6,b=>{I.whoosh(b,0.3,0.3,0.8,600,7000);I.impact(b,0.3,0.7);I.tick(b,0.3,0.6,0,5200);});
save(W,'White Mask Reveal',1.4,b=>{I.swell(b,0.6,0.6,0.9,240);I.thump(b,0.6,0.8);I.whoosh(b,0.9,0.3,0.4,400,5000,0.5,-0.5);});
// Caption swells (the soft air swell under smooth blur-in captions)
const C = '02 Caption Air Swells';
[[0.5,180,'Soft'],[0.8,220,'Medium'],[1.1,200,'Long'],[0.6,330,'Airy High'],[0.9,140,'Warm Low']].forEach(([d,f,n],k)=>{
  save(C, `Air Swell ${n}`, d+0.05, b=>I.swell(b,d,d,1,f), { peakDb: -3 });
  save(C, `Air Swell ${n} (tail)`, d+1.2, b=>I.swell(b,d,d,1,f), { verb: 0.9, peakDb: -3 });
});
// Risers & impacts
const R = '03 Risers & Impacts';
[[1,'1s'],[2,'2s'],[4,'4s']].forEach(([d,n])=>save(R,`Riser ${n}`,d+0.05,b=>I.riser(b,0,d)));
save(R,'Reverse Suck-In 1s',1.05,b=>I.swell(b,1,1,1,200));
save(R,'Cinematic Impact',2,b=>I.impact(b,0,1));
save(R,'Cinematic Impact (verb)',3.2,b=>I.impact(b,0,1),{verb:0.8});
save(R,'Sub Thump',0.5,b=>I.thump(b,0,1));
save(R,'Riser into Impact',3.6,b=>{I.riser(b,0,1.8,0.9);I.impact(b,1.8,1);});
save(R,'Drop Hit',2.2,b=>{I.thump(b,0,1);I.impact(b,0,0.7);I.clap(b,0,0.4);});
// UI & pops
const U = '04 UI Clicks & Pops';
save(U,'Tap',0.1,b=>I.tap(b,0,1));
for (let s=1;s<=6;s++) save(U,`Key Tick ${s}`,0.05,b=>I.keyTick(b,0,1,s*7919));
save(U,'Typing Run',1.3,b=>{for(let i=0;i<14;i++)I.keyTick(b,0.02+i*0.085+(i%3)*0.012,0.9-(i%4)*0.12,i*131+3);});
save(U,'Thock',0.15,b=>I.thock(b,0,1));
[[600,1500,'Up'],[1500,600,'Down'],[900,2600,'Bright Up']].forEach(([a,c,n])=>save(U,`Chirp ${n}`,0.15,b=>I.chirp(b,0,1,a,c)));
[[880,'A'],[1320,'E'],[1760,'A High']].forEach(([f,n])=>save(U,`Blip ${n}`,0.06,b=>I.blip(b,0,f)));
save(U,'Blip Double',0.2,b=>{I.blip(b,0,1320);I.blip(b,0.08,1760);});
[[3200,'Mid'],[5200,'High'],[2000,'Low']].forEach(([f,n])=>save(U,`Clock Tick ${n}`,0.05,b=>I.tick(b,0,1,0,f)));
save(U,'Counter Ticks (number roll)',1.1,b=>{for(let i=0;i<16;i++)I.tick(b,i*0.06,0.6+0.4*i/15,0,3000+i*120);});
save(U,'Notification Bell',0.9,b=>{I.bell(b,0,noteHz(84),0.8);I.bell(b,0.09,noteHz(91),0.7);},{verb:0.4});
save(U,'Success Pluck',0.6,b=>{I.pluck(b,0,noteHz(76),0.8);I.pluck(b,0.07,noteHz(83),0.8);});
save(U,'Pop Soft',0.15,b=>{I.chirp(b,0,0.8,380,900,0.03);I.tap(b,0,0.5);});
save(U,'Pop Bright',0.15,b=>{I.chirp(b,0,0.8,600,1500,0.025);I.tap(b,0,0.6);});
save(U,'Zap',0.2,b=>I.zap(b,0,1,true));
save(U,'Zap Short',0.1,b=>I.zap(b,0,1,false));
// Drum one-shots
const D = '05 Drum One-Shots';
save(D,'Kick',0.5,b=>I.kick(b,0,1)); save(D,'Clap',0.3,b=>I.clap(b,0,1)); save(D,'Hat Closed',0.08,b=>I.hat(b,0,1));
save(D,'Hat Open',0.32,b=>I.hat(b,0,1,true)); save(D,'Clap (verb)',1.2,b=>I.clap(b,0,1),{verb:0.7});
console.log('ok');

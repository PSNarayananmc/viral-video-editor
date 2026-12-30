// Builds what film.html reads, from edit.json:
//   assets/plate/<shot>/0001.jpg…   graded frames at 60 fps on the shot's own timeline (speed applied), with `handles` frames before and after
//   assets/mask/<shot>/0001.png…    Vision subject masks (960x540) for shots with mask:true
//   shots.json                      the timeline (frames, plate counts) for film.html
//   node prep.mjs [shot ids…]       (no ids = every shot; existing plate folders are kept unless named)
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { gradeFilter } from './grade/filter.mjs';

const dir = path.dirname(fileURLToPath(import.meta.url));
const E = JSON.parse(fs.readFileSync(path.join(dir, 'edit.json'), 'utf8'));
const SRC = path.resolve(dir, E.src), FPS = E.fps, H = E.handles;
const files = fs.readdirSync(SRC);
const fileOf = id => path.join(SRC, files.find(f => f.endsWith(`_${id}.mov`) || f === `${id}.mov`));
const dur = f => +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], { encoding: 'utf8' });
const only = process.argv.slice(2);
// skin cleanup for face close-ups (user: marks / dark circles on the eye shot): edge-preserving smoothing mixed back over the plate
const SKIN = k => `split[sa][sb];[sb]bilateral=sigmaS=${(14 * k).toFixed(1)}:sigmaR=0.07:planes=7,smartblur=lr=${Math.min(5, 2.5 * k).toFixed(2)}:ls=0.9:lt=-3[ss];[sa][ss]blend=all_mode=normal:all_opacity=0.8,unsharp=5:5:0.25`;   // radii scale with the plate width
const FG = path.join(dir, 'tools/fgmask2');
const out = [];
for (const s of E.shots) {
  const f = fileOf(s.clip), D = dur(f);
  const n = Math.round((s.t1 - s.t0) * FPS);
  const pre = Math.min(H, Math.floor(s.src * FPS / s.speed));                    // handle frames available before
  const a = s.src - pre * s.speed / FPS;
  const post = Math.max(0, Math.min(H, Math.floor(((D - 0.05 - s.src) * FPS / s.speed) - n)));
  const total = pre + n + post;
  const shot = { ...s, f0: Math.round(s.t0 * FPS), f1: Math.round(s.t1 * FPS), n, pre, total, srcDur: +D.toFixed(3) };
  out.push(shot);
  const pd = path.join(dir, 'assets/plate', s.id);
  if (only.length ? only.includes(s.id) : !fs.existsSync(pd)) {
    fs.rmSync(pd, { recursive: true, force: true }); fs.mkdirSync(pd, { recursive: true });
    const w = s.res || +(process.env.RES || 1920), h = Math.round(w * 9 / 16 / 2) * 2;   // RES=2160 for the 4K render (the camera's full width)
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', a.toFixed(4), '-i', f, '-an', '-frames:v', String(total),
      '-vf', `setpts=(PTS-STARTPTS)/${s.speed},fps=${FPS},tpad=stop_mode=clone:stop_duration=1,${gradeFilter(s.clip, { w, h, crop: s.crop || null })}${s.skin ? ',' + SKIN(w / 1920) : ''},format=yuvj420p`, '-q:v', '3', path.join(pd, '%04d.jpg')], { stdio: 'inherit' });
    const got = fs.readdirSync(pd).length;
    console.log(`${s.id.padEnd(4)} ${s.clip} src ${a.toFixed(2)}+ x${s.speed}  ${got}/${total} plates (pre ${pre}, post ${post})`);
    if (s.mask) {
      const md = path.join(dir, 'assets/mask', s.id), tmp = path.join(dir, 'assets/mask', s.id + '-full');
      fs.rmSync(md, { recursive: true, force: true }); fs.rmSync(tmp, { recursive: true, force: true });
      execFileSync(FG, [pd, tmp, String(s.maskEv ?? 1.5), ...(s.maskMode ? [s.maskMode] : [])], { stdio: 'inherit' });
      fs.mkdirSync(md, { recursive: true });
      execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(tmp, '%04d.png'), '-vf', 'scale=960:540:flags=area,format=gray', path.join(md, '%04d.png')]);
      fs.rmSync(tmp, { recursive: true, force: true });
      console.log(`     masks ${fs.readdirSync(md).length}`);
    }
  }
}
fs.writeFileSync(path.join(dir, 'shots.json'), JSON.stringify({ fps: FPS, duration: E.duration, frames: Math.round(E.duration * FPS), shots: out }, null, 1));
console.log('shots.json', out.length, 'shots');

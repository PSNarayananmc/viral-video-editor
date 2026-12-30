// ffmpeg filter chain for one clip's grade, from grade/grade.json. Input: the camera's 10-bit Apple Log HEVC (Rec.2020, limited range).
//   import { gradeFilter } from './grade/filter.mjs'; gradeFilter('C124', { w: 1920, h: 1080 })
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const dir = path.dirname(fileURLToPath(import.meta.url));
const G = JSON.parse(fs.readFileSync(path.join(dir, 'grade.json'), 'utf8'));
// crop = [z, cx, cy]: a close-up cut from the full-resolution frame (z x tighter, centred on cx, cy), sharpened after the upscale.
// srgb clips (screen recordings) are already Rec.709: cut to 16:9, no Log LUT, only the tone/colour and the shared look.
export function gradeFilter(id, { w = 1920, h = 1080, look = true, crop = null } = {}) {
  const c = G.clips[id], lut = path.join(dir, 'techlog709.cube').replace(/'/g, "\\'").replace(/ /g, '\\ ');
  const off = Math.round((c.ev || 0) * 0.08550479 * 65535); // one stop = gamma in Apple Log code values
  const f = [];
  if (c.srgb) f.push(`crop=w='min(iw,trunc(ih*16/9/2)*2)':h='min(ih,trunc(iw*9/16/2)*2)'`);
  if (crop) { const [z, cx, cy] = crop; f.push(`crop=w=trunc(iw/${z}/2)*2:h=trunc(ih/${z}/2)*2:x='max(0,min(iw-ow,iw*${cx}-ow/2))':y='max(0,min(ih-oh,ih*${cy}-oh/2))'`); }
  f.push(`scale=${w}:${h}:flags=lanczos:in_color_matrix=${c.srgb ? 'bt709' : 'bt2020'}:in_range=tv`, 'format=rgb48le');
  if (off) f.push(`lutrgb=r='clip(val+${off},0,65535)':g='clip(val+${off},0,65535)':b='clip(val+${off},0,65535)'`);
  if (!c.srgb) f.push(`lut3d=${lut}:interp=tetrahedral`);
  if (c.rot180) f.push('hflip,vflip');
  f.push(`curves=all='${c.curve}'`);
  if (c.warm) f.push(`colorbalance=rm=${c.warm}:bm=${-c.warm}:rh=${(c.warm * 0.8).toFixed(3)}:bh=${(-c.warm * 0.8).toFixed(3)}`);
  f.push(`eq=contrast=${c.con}:saturation=${c.sat}`);
  if (c.mono) f.push('hue=s=0');
  if (look) f.push(G.look);
  if (crop && crop[0] > 1.3) f.push(`cas=${Math.min(0.6, 0.25 + 0.15 * crop[0]).toFixed(2)}`);
  return f.join(',');
}
export const CLIPS = Object.keys(G.clips);

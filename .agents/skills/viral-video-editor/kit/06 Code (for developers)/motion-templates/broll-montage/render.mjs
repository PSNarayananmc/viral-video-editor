// Renderer for film.html (Mist Reel).
//   node render.mjs                    full film at 1080p -> out/mist-reel-1080p.mp4 (1080x1920, H.264 High, 60 fps, IG-ready)
//   SCALE=2 node render.mjs            true 4K: film.html draws every buffer at 2x (?k=2) -> out/mist-reel-4k.mp4 (2160x3840, High@5.2, <=50 Mb/s)
//                                      (plates at the camera's full 2160 width: RES=2160 node prep.mjs <ids>)
//   node render.mjs --sheet [step]       a frame at every shot start + 0.2 s (step = every n-th) -> out/sheet.png
//   node render.mjs --strip a,b,c        any list of times -> out/strip.png
//   node render.mjs --at 1.2,3.4         specific times -> frames/at-<t>.png
//   Q=safe ...                           film.html query flags (safe = Instagram UI overlay)
// Every frame is window.seek(t) on a fresh evaluation; nothing depends on frame order.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const dir = path.dirname(fileURLToPath(import.meta.url));
const TK = JSON.parse(fs.readFileSync(path.join(dir, 'shots.json'), 'utf8'));
TK.beats = TK.shots.filter(s => !s.id.startsWith('g')).map(s => s.t0);
const FPS = 60, WIDTH = 1080, HEIGHT = 1920, DUR = TK.duration;
const args = process.argv.slice(2);
const SCALE = +(process.env.SCALE || 1);
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const MIME = { '.css': 'text/css', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.js': 'text/javascript' };
const server = http.createServer((req, res) => {
  const f = path.join(dir, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'max-age=3600' });
  fs.createReadStream(f).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
// Chrome is relaunched every RECYCLE frames (long sessions fill it up on an 8 GB Mac); stalled frames retry on a fresh browser.
const RECYCLE = +(process.env.RECYCLE || 200), STALL = 90000;
let browser, page;
async function boot() {
  if (browser) { const pr = browser.process(); await Promise.race([browser.close().catch(() => {}), new Promise(r => setTimeout(r, 5000))]); try { pr && pr.kill('SIGKILL'); } catch {} }
  browser = await puppeteer.launch({
    executablePath: CHROME, headless: true, protocolTimeout: 900000,
    args: ['--hide-scrollbars', '--force-device-scale-factor=1', '--font-render-hinting=none', '--disable-lcd-text',
      '--use-angle=metal', '--enable-gpu-rasterization', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'],
    defaultViewport: { width: WIDTH, height: HEIGHT, deviceScaleFactor: SCALE },
  });
  page = await browser.newPage();
  page.on('pageerror', e => console.error('pageerror:', e.message));
  page.on('console', m => { if ((m.type() === 'error' || m.type() === 'warn') && !m.text().includes('404')) console.error('console:', m.text()); });
  await page.goto(`http://127.0.0.1:${port}/film.html?render${SCALE > 1.01 ? '&k=' + SCALE : ''}${process.env.Q ? '&' + process.env.Q : ''}`, { waitUntil: 'load' });
  await page.waitForFunction('window.ready');
  await page.evaluate(() => window.ready);
}
await boot();
async function frameOnce(t, type) {
  await page.evaluate(tt => window.seek(tt), t);
  return page.screenshot({ type, optimizeForSpeed: true, captureBeyondViewport: false, ...(type === 'jpeg' ? { quality: args[0] ? 82 : 95 } : {}) });
}
async function frame(t, type = 'png') {
  for (let attempt = 0; ; attempt++) {
    try { return await Promise.race([frameOnce(t, type), new Promise((_, j) => setTimeout(() => j(new Error('stall')), STALL))]); }
    catch (e) { if (attempt >= 3) throw e; console.error(`\nframe at ${t.toFixed(3)}s: ${e.message}; relaunching browser (attempt ${attempt + 1})`); await boot(); }
  }
}
try {
  if (args[0] === '--sheet' || args[0] === '--strip') {
    const step = args[0] === '--sheet' && args[1] != null ? +args[1] : 1;
    const times = args[0] === '--strip' ? args[1].split(',').map(Number) : [0.1, 0.45, 0.9, 1.4, 1.7, 2.2, ...TK.beats.filter((b, i) => i % step === 0 && b + 0.2 < DUR).map(b => b + 0.2)];
    const cells = [];
    for (const t of times) cells.push({ t, src: 'data:image/jpeg;base64,' + Buffer.from(await frame(t, 'jpeg')).toString('base64') });
    const cols = Math.min(+(process.env.COLS || (args[0] === '--strip' ? 8 : 9)), times.length), rows = Math.ceil(cells.length / cols);
    const sheet = await browser.newPage();
    await sheet.setViewport({ width: cols * 270 + (cols + 1) * 8, height: rows * (480 + 34 + 8) + 8, deviceScaleFactor: 1 });
    await sheet.setContent(`<body style="margin:0;background:#111;display:grid;grid-template-columns:repeat(${cols},270px);gap:8px;padding:8px;font:600 20px system-ui;color:#8FA2FF">
      ${cells.map(c => `<div><img src="${c.src}" style="width:270px;height:480px;display:block"><div style="height:34px;line-height:34px">${c.t.toFixed(2)}s</div></div>`).join('')}</body>`, { waitUntil: 'load' });
    const out = path.join(dir, 'out', process.env.SHEET || (args[0] === '--strip' ? 'strip.png' : 'sheet.png'));
    await sheet.screenshot({ path: out, type: 'png' }); console.log('wrote', out);
  } else if (args[0] === '--sched') {
    fs.writeFileSync(path.join(dir, 'sched.json'), JSON.stringify(await page.evaluate(() => window.SCHED), null, 1)); console.log('wrote sched.json');
  } else if (args[0] === '--at') {
    for (const t of args[1].split(',').map(Number)) { const out = path.join(dir, 'frames', `at-${t.toFixed(3)}.png`); fs.writeFileSync(out, await frame(t)); console.log('wrote', out); }
  } else {
    const total = Math.round(DUR * FPS), big = SCALE > 1.01;
    const out = path.join(dir, 'out', process.env.OUT || (SCALE >= 1.99 ? 'mist-reel-4k.mp4' : big ? 'mist-reel-2k.mp4' : 'mist-reel-1080p.mp4'));
    const FMT = SCALE >= 1.99 ? 'jpeg' : 'png'; // 2K frames go over lossless
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', FMT === 'jpeg' ? 'mjpeg' : 'png', '-i', '-',
      '-i', path.join(dir, 'audio', 'score.wav'),
      ...(FMT === 'jpeg' ? ['-vf', 'scale=in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'] : ['-vf', 'scale=out_color_matrix=bt709,format=yuv420p']),
      '-c:v', 'libx264', '-preset', 'slow', '-x264-params', 'rc-lookahead=16:threads=4', '-crf', SCALE >= 1.99 ? '17' : '15', '-maxrate', SCALE >= 1.99 ? '50M' : '60M', '-bufsize', SCALE >= 1.99 ? '100M' : '120M', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level:v', SCALE >= 1.99 ? '5.2' : big ? '5.1' : '4.2',
      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-tag:v', 'avc1',
      '-bsf:v', 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0', '-r', String(FPS), '-t', String(DUR),
      '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let f = 0; f < total; f++) {
      if (f > 0 && f % RECYCLE === 0) await boot();
      const buf = await frame(f / FPS, FMT);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 60 === 0) process.stdout.write(`\rframe ${f}/${total}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end();
    await new Promise((r, j) => ff.on('close', c => (c === 0 ? r() : j(new Error('ffmpeg exit ' + c)))));
    console.log(`\nwrote ${out} in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
} finally { await browser.close(); server.close(); }

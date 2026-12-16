// Frame-by-frame deterministic render: Playwright seeks the page, pipes PNGs to ffmpeg .
//   node render.cjs              → out/video.mp4      (TL=timeline-en.json node render.cjs → out/video-en.mp4)
//   node render.cjs 3.5,12       → out/preview-3.5.png, out/preview-12.png
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const ONLY = process.argv[2] ? process.argv[2].split(',').map(Number) : null;
const tl = JSON.parse(fs.readFileSync(path.resolve(__dirname, process.env.TL || 'timeline.json'), 'utf8'));
const [W, H] = tl.size, FPS = tl.fps, outDir = path.resolve(__dirname, 'out');
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('pageerror', e => { console.error('page error:', e.message); process.exit(1); });
  await page.goto('file://' + path.resolve(__dirname, 'index.html'));
  await page.evaluate(() => window.ready);
  await page.evaluate(tl => { window.build(tl); window.seek(0); }, tl);
  await page.waitForTimeout(400);
  if (ONLY) {
    for (const t of ONLY) { await page.evaluate(t => window.seek(t), t); await page.screenshot({ path: path.join(outDir, `preview${tl.tag || ''}-${t}.png`) }); }
    await browser.close(); return;
  }
  const out = path.join(outDir, `video${tl.tag || ''}.mp4`);
  const ff = spawn('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'medium', '-movflags', '+faststart', out]);
  ff.stderr.on('data', d => process.stderr.write(d));
  const total = Math.round(tl.duration * FPS), t0 = Date.now();
  for (let i = 0; i < total; i++) {
    await page.evaluate(t => window.seek(t), i / FPS);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 150 === 0) console.log(`frame ${i}/${total} elapsed=${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await browser.close(); console.log('done', out);
})();

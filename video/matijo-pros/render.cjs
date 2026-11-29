// Frame-by-frame deterministic render: Playwright seeks the page, pipes PNGs to ffmpeg.
//   node render.cjs fr            → out/video-fr.mp4
//   node render.cjs fr 3.5,12     → out/preview-fr-3.5.png, out/preview-fr-12.png
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const code = process.argv[2];
if (!code) { console.error('usage: node render.cjs <lang> [t1,t2,…]'); process.exit(1); }
const ONLY = process.argv[3] ? process.argv[3].split(',').map(Number) : null;
const read = f => JSON.parse(fs.readFileSync(path.resolve(__dirname, f), 'utf8'));
const comp = read('comp.json'), lang = read(`lang/${code}.json`), tl = read(`lang/${code}.timing.json`);
const FPS = comp.fps, outDir = path.resolve(__dirname, 'out');
fs.mkdirSync(outDir, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => { console.error('page error:', e.message); process.exit(1); });
  await page.goto('file://' + path.resolve(__dirname, 'index.html'));
  await page.evaluate(() => window.ready);
  await page.evaluate(([lang, tl]) => { window.applyLang(lang); window.applyTimeline(tl); window.seek(0); }, [lang, tl]);
  await page.waitForTimeout(300);

  if (ONLY) {
    for (const t of ONLY) {
      await page.evaluate(t => window.seek(t), t);
      await page.screenshot({ path: path.join(outDir, `preview-${code}-${t}.png`) });
    }
    await browser.close();
    return;
  }

  const out = path.join(outDir, `video-${code}.mp4`);
  const ff = spawn('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium', '-movflags', '+faststart', out]);
  ff.stderr.on('data', d => process.stderr.write(d));
  const total = Math.round(tl.duration * FPS);
  const t0 = Date.now();
  for (let i = 0; i < total; i++) {
    const t = i / FPS;
    await page.evaluate(t => window.seek(t), t);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log(`${code} frame ${i}/${total} elapsed=${((Date.now()-t0)/1000).toFixed(0)}s`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('done', out);
})();

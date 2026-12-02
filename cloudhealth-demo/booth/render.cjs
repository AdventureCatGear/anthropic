// Steps booth.html one frame at a time and encodes an MP4.   node booth/render.cjs [out.mp4]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const FPS = 30, out = process.argv[2] || path.join(__dirname, 'cloudhealth-booth.mp4');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + path.join(__dirname, 'booth.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  const dur = await p.evaluate(() => DURATION), frames = Math.round(dur * FPS);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < frames; f++) {
    await p.evaluate((t) => render(t), f / FPS);
    ff.stdin.write(await p.screenshot({ type: 'jpeg', quality: 96 }));
    if (process.argv[3] && process.argv[3].split(',').includes(String(f))) await p.screenshot({ path: path.join(process.argv[4], 'f' + f + '.png') });
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await b.close();
  console.log(out, frames, 'frames', dur.toFixed(1), 's');
})();

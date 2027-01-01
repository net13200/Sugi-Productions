// node render.js <l|p> <from> <to> <out.mp4>   or   node render.js <l|p> stills <seconds,...>
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs');
(async () => {
  const [, , o, a, z, out] = process.argv, stills = a === 'stills';
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage(); const die = m => { console.log('ERR', m); process.exit(1); };
  p.on('pageerror', e => die(e.message)); p.on('console', m => m.type() === 'error' && die(m.text()));
  await p.goto(`http://localhost:${process.env.PORT}/?o=${o}${stills ? '&s=4' : ''}`); await p.waitForFunction(() => window.ready, null, { timeout: 120000 });
  const shot = async (f, t) => Buffer.from((await p.evaluate(([f, t]) => window[f](t), [f, t])).split(',')[1], 'base64');
  if (stills) for (const t of z.split(',')) { const t0 = Date.now(); fs.writeFileSync(`stills/${o}-${t}.jpg`, await shot('at', +t)); console.log(o, t, Date.now() - t0 + 'ms'); }
  else {
    const f = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = +a; i < +z; i++) { if (!f.stdin.write(await shot('frame', i))) await new Promise(r => f.stdin.once('drain', r)); if (i % 20 === 0) console.log(o, i); }
    f.stdin.end(); await new Promise(r => f.on('close', r));
  }
  await b.close();
})();

const { chromium } = require('playwright'); const fs = require('fs'), http = require('http'), path = require('path');
const DT = 1000 / 30, mime = { html: 'text/html', js: 'text/javascript', css: 'text/css', svg: 'image/svg+xml', json: 'application/json', webmanifest: 'application/json', woff2: 'font/woff2', png: 'image/png' };
const srv = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html'; fs.readFile('apps' + p, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'content-type': mime[p.split('.').pop()] || 'application/octet-stream' }); r.end(d); } }); });
const clips = require('./clips.cjs');
(async () => {
  await new Promise((r) => srv.listen(0, r)); const port = srv.address().port;
  const names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(clips);
  const b = await chromium.launch();
  const work = names.slice();
  const one = async () => { while (work.length) { const name = work.shift(), c = clips[name];
    const dir = 'clips/' + name; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const ctx = await b.newContext({ viewport: { width: 390, height: 780 }, deviceScaleFactor: 2, serviceWorkers: 'block' });
    const page = await ctx.newPage(); page.on('pageerror', (e) => console.log(name, 'ERR', e.message));
    await page.addInitScript({ path: 'init.js' }); if (c.store) await page.addInitScript((s) => { for (const k in s) if (!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(s[k])); }, c.store);
    if (c.init) await page.addInitScript(c.init);
    await page.goto(`http://localhost:${port}/${c.app}/`); await page.waitForLoadState('networkidle');
    let n = 0, on = false, fx = 195, fy = 850; const ev = [], bad = new Set();
    const R = { page,
      async step(ms = DT) { await page.evaluate((m) => window.__tick(m), ms); },
      async frame() { await R.step(); if (on) { await page.screenshot({ path: `${dir}/${String(n++).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 93 }); if (n % 10 == 0) (await page.evaluate(() => window.__hebrew())).forEach((x) => bad.add(x)); } },
      async wait(ms) { for (let t = 0; t < ms; t += DT) await R.frame(); },
      roll() { on = true; }, cut() { on = false; }, mark(k) { ev.push([k, +(n / 30).toFixed(2)]); },
      async move(x, y, ms = 300) { const sx = fx, sy = fy, k = Math.max(1, Math.round(ms / DT)); for (let i = 1; i <= k; i++) { let t = i / k; t = t * t * (3 - 2 * t); fx = sx + (x - sx) * t; fy = sy + (y - sy) * t; await page.evaluate(([x, y]) => window.__finger(x, y, 0), [fx, fy]); await page.mouse.move(fx, fy); await R.frame(); } },
      async press(k = 'tap') { await page.evaluate(([x, y]) => window.__finger(x, y, 1), [fx, fy]); R.mark(k); await page.mouse.down(); await R.frame(); await R.frame(); await page.mouse.up(); await R.frame(); await page.evaluate(([x, y]) => window.__finger(x, y, 0), [fx, fy]); },
      async tap(sel, ms = 300, k, i = 0) { const h = typeof sel === 'string' ? page.locator(sel).nth(i) : sel; const bb = await h.boundingBox(); await R.move(bb.x + bb.width / 2, bb.y + bb.height * (bb.height > 56 ? .8 : .62), ms); await R.press(k); },
      async drag(pts, ms) { await R.move(...pts[0], 250); await page.mouse.down(); R.mark('draw'); const k = Math.round(ms / DT); for (let i = 1; i <= k; i++) { const f = (i / k) * (pts.length - 1), a = Math.min(pts.length - 2, Math.floor(f)), u = f - a; const px = fx, py = fy; fx = pts[a][0] + (pts[a + 1][0] - pts[a][0]) * u; fy = pts[a][1] + (pts[a + 1][1] - pts[a][1]) * u; await page.mouse.move(fx, fy, { steps: 4 }); await page.evaluate(([x, y]) => window.__finger(x, y, 1), [fx, fy]); await R.frame(); } await page.mouse.up(); },
      async until(fn, max = 9000) { for (let t = 0; t < max; t += DT) { if (await page.evaluate(fn)) return; await R.frame(); } console.log(name, 'TIMEOUT', String(fn)); } };
    try { await c.run(R, page); } catch (e) { console.log(name, 'FAIL', e.message.split('\n')[0]); await page.screenshot({ path: `clips/${name}-fail.jpg`, type: 'jpeg' }); }
    fs.writeFileSync(`clips/${name}.json`, JSON.stringify({ frames: n, ev })); console.log(name, n, (n / 30).toFixed(1) + 's', JSON.stringify(ev), bad.size ? 'HEBREW ' + [...bad] : ''); await ctx.close(); } };
  await Promise.all([one(), one(), one(), one()]); await b.close(); srv.close();
})();

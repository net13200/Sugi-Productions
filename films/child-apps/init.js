(() => {
  const real = { st: window.setTimeout.bind(window) };
  let now = 0, id = 1; const T = new Map(); let raf = [];
  const base = 1767340800000; const RD = Date;
  window.setTimeout = (f, ms = 0, ...a) => { T.set(id, { at: now + Math.max(0, +ms || 0), f, a }); return id++; };
  window.setInterval = (f, ms = 10, ...a) => { T.set(id, { at: now + ms, f, a, every: Math.max(4, ms) }); return id++; };
  window.clearTimeout = window.clearInterval = (i) => T.delete(i);
  window.requestAnimationFrame = (f) => { raf.push([id, f]); return id++; };
  window.cancelAnimationFrame = (i) => { raf = raf.filter((r) => r[0] !== i); };
  performance.now = () => now;
  window.Date = class extends RD { constructor(...a) { a.length ? super(...a) : super(base + now); } static now() { return base + now; } };
  let s = 7; Math.random = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
  window.__seed = (n) => (s = n);
  const flush = () => new Promise((r) => real.st(r, 0));
  window.__tick = async (ms) => {
    const end = now + ms;
    for (let k = 0; k < 500; k++) {
      let best = null; for (const [i, t] of T) if (t.at <= end && (!best || t.at < best[1].at)) best = [i, t];
      if (!best) break;
      const [i, t] = best; now = Math.max(now, t.at);
      if (t.every) t.at += t.every; else T.delete(i);
      try { typeof t.f === "function" && t.f(...t.a); } catch (e) { console.error(e); }
      await flush();
    }
    now = end; const q = raf; raf = []; for (const [, f] of q) { try { f(now); } catch (e) { console.error(e); } }
    for (const a of document.getAnimations()) {
      if (a.playState === "finished") continue;
      if (!a.__p) { a.pause(); a.__p = 1; a.__t = 0; }
      a.__t += ms; const e = a.effect.getComputedTiming().endTime;
      if (isFinite(e) && a.__t >= e) a.finish(); else a.currentTime = a.__t;
    }
    await flush();
  };
  // A voice that says nothing but takes as long as speaking would.
  const len = (t) => 250 + String(t).length * (window.SPEECH || 45);
  const V = { said: 0, cut: null };
  const talk = (t) => new Promise((r) => { V.cut && V.cut(); const h = setTimeout(() => { V.cut = null; r(true); }, len(t)); V.cut = () => { clearTimeout(h); V.cut = null; r(false); }; });
  const fake = { say: (t) => talk([].concat(t).join(" ")), hush: () => V.cut && V.cut(), unlock() {} };
  window.App = window.App || {}; window.App.voice = fake; window.Game = window.Game || {}; window.Game.voice = fake;
  const synth = { getVoices: () => [{ name: "Samantha", lang: "en-US", localService: true }, { name: "x", lang: "he-IL", localService: true }], addEventListener() {}, cancel() {}, speak(u) { setTimeout(() => u.onend && u.onend(), len(u.text)); }, pause() {}, resume() {} };
  Object.defineProperty(window, "speechSynthesis", { value: synth });
  window.SpeechSynthesisUtterance = class { constructor(t) { this.text = t; } };
  // The finger.
  const F = { x: 195, y: 860, down: 0 };
  window.__finger = (x, y, d) => {
    let el = document.getElementById("film-finger");
    if (!el) { el = document.createElement("div"); el.id = "film-finger"; el.style.cssText = "position:fixed;left:0;top:0;width:46px;height:46px;margin:-23px;border-radius:50%;background:rgba(58,46,92,.2);border:3px solid rgba(255,255,255,.9);box-shadow:0 3px 10px rgba(0,0,0,.25);z-index:99999;pointer-events:none;box-sizing:border-box"; document.documentElement.appendChild(el); }
    el.style.transform = `translate(${x}px,${y}px) scale(${1 - 0.25 * d})`;
  };
  window.__hebrew = () => {
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const out = [];
    while (w.nextNode()) { const n = w.currentNode, p = n.parentElement; if (/[\u0590-\u05ff]/.test(n.data) && !/SCRIPT|STYLE/.test(p.tagName) && p.getClientRects().length) out.push(n.data.trim()); }
    return out;
  };
})();

const kid = { name: 'Mia', gender: 'm', rate: 0.85 };
const oneStore = (step) => ({ 'one.v1': { settings: { ...kid, lang: 'en', max: 10, voiceHe: '', voiceEn: '' }, progress: { step, streak: 0, rounds: 0, sessions: 0, stickers: ['🦊', '🐢'] } } });
const three = { 'katantanim.v1': { settings: { ...kid, lang: 'en', voiceHe: '', voiceEn: '', skills: {} }, progress: { sessions: 3, stickers: ['🦊', '🐢', '🦉'] } } };
const prof = (extra) => ({ version: 1, activeId: 'p1', profiles: [{ id: 'p1', ...kid, rate: .85, grade: 'א', answerMode: 'level', autoProgress: true, topics: {}, games: {}, seen: {}, facts: {}, log: [], stickers: [], passed: {}, dismissed: {}, sessions: 3, created: 1, ...extra }] });
const T4 = ['add', 'sub', 'bond', 'parity'], topics = Object.fromEntries(T4.map((t) => [t, { on: true, lv: 2, since: 1 }]));
const clips = {
  // Little Ones: home, then a balloon round
  little: { app: 'three-years-old', store: three, async run(R, p) {
    await p.evaluate(() => window.__seed(11)); await R.wait(700); R.roll(); await R.wait(700); await R.tap('#play', 450);
    for (let i = 0; i < 3; i++) { await R.wait(1100); const s = await p.evaluate(() => App.debug.answer); if (!(await p.locator(`[data-opt="${s}"]`).count())) break; await R.tap(`[data-opt="${s}"]`, 400, 'right'); await R.wait(2300); } } },
  colors: { app: 'three-years-old', store: three, init: 'window.SPEECH=30', async run(R, p) {
    await p.evaluate(() => { window.__seed(5); App.debug.session(['colors', 'animals', 'shapes', 'emotions', 'colors', 'animals']); }); await R.wait(500); R.roll();
    for (let i = 0; i < 4; i++) { await R.wait(900); const s = await p.evaluate(() => App.debug.answer); await R.tap(`[data-opt="${s}"]`, 350, 'right'); await R.wait(2300); } } },
  parity: { app: 'math-kids', store: { 'mathkids.v1': prof({ topics }) }, init: 'window.SPEECH=12;window.TASKS=[7,12,15].map(n=>({t:"parity",lv:2,f:"par",n}))', async run(R, p) {
    await R.step(600); await p.click('#play'); await R.step(300); R.roll(); for (const v of ['odd', 'even', 'odd']) { await R.wait(900); await R.tap(`.card[data-v="${v}"]`, 380, 'right'); await R.wait(950); } } },
  // One: two mistakes on the same question
  hint: { app: 'one', store: oneStore(1), init: 'window.SPEECH=22', async run(R, p) {
    await p.evaluate(() => window.__seed(23)); await R.step(600); await p.click('#play');
    for (let g = 0; g < 400 && !(await p.locator('.ex-howMany').count()); g++) { const it = p.locator('.ex-tap .item:not(.counted)'); if (await it.count()) await it.first().click({ force: true }).catch(() => {}); await R.step(300); }
    await R.step(800); const n = +(await p.locator('.stage').getAttribute('data-n')); console.log('hint n', n); R.roll(); await R.wait(300);
    for (let i = 0; i < n; i++) { await R.tap('.item', 260, 'count', i); await R.wait(260); }
    await R.until(() => document.querySelectorAll('.num-card').length); await R.wait(700);
    const w = p.locator(`.num-card:not([data-n="${n}"])`); await R.tap(w.nth(1), 420, 'miss'); await R.wait(1000); R.mark('recount');
    await R.until(() => document.querySelectorAll('.item.counted').length === document.querySelectorAll('.item').length); await R.wait(1500);
    await R.tap(w.nth(0), 420, 'miss'); await R.until(() => document.querySelector('.reveal')); R.mark('reveal'); await R.wait(3500); } },
  chest: { app: 'spelling-bee', store: { 'secret-word-v1': { stars: 12, words: {}, games: { treasure: 'open', missing: 'open', mix: 'open' }, allLevels: true, rate: .85, days: {} } }, init: 'window.SPEECH=30', async run(R, p) {
    await p.evaluate(() => { const s = Game.store; s.pickRound = () => [0, 1, 2, 3, 4]; }); R.roll(); await R.wait(900); await R.tap('.tile[data-game="treasure"]', 500); await R.wait(1000);
    for (const w of ['STAR', 'MOON']) { for (const c of w) { await R.tap(`.key[data-ch="${c}"]`, 330, 'key'); await R.wait(120); } await R.wait(200); await R.tap('#ok', 350); R.mark('open'); await R.wait(1700); await R.until(() => !document.querySelector('#next').disabled); await R.tap('#next', 300); await R.wait(600); } } },
  before: { app: 'one-before', store: oneStore(2), init: 'window.SPEECH=10', async run(R, p) { await p.evaluate(() => window.__seed(31)); await R.step(600); await p.click('#play'); await R.step(500); R.roll(); await R.wait(400); const n = +(await p.locator('.stage').getAttribute('data-n')); console.log('before n', n); for (let i = 0; i < n; i++) { await R.tap('.item', 300, 'count', i); await R.wait(200); } await R.wait(2200); } },
  after: { app: 'one', store: oneStore(2), init: 'window.SPEECH=10', async run(R, p) { await p.evaluate(() => window.__seed(31)); await R.step(600); await p.click('#play'); await R.step(500); R.roll(); await R.wait(400); const n = +(await p.locator('.stage').getAttribute('data-n')); console.log('after n', n); for (const i of [...Array(n).keys()].reverse()) { await R.tap('.item', 300, 'count', i); await R.wait(200); } await R.wait(2200); } },
  owl: { app: 'three-years-old', store: three, init: 'window.SPEECH=70', async run(R, p) { await p.evaluate(() => { window.__seed(5); App.debug.session(['colors', 'animals', 'shapes']); }); await R.wait(300); R.roll(); await R.wait(2500); const s = await p.evaluate(() => App.debug.answer); await R.tap(`[data-opt="${s}"]`, 400, 'right'); await R.wait(4500); } },
};
// Arithmetic: one exercise of each difficulty
const math = (q, keys) => ({ app: 'math-kids2', store: { 'heshbon.v1': prof({ topics: { add: { on: true, lv: 7, since: 1 }, sub: { on: true, lv: 6, since: 1 } } }) }, init: `window.SPEECH=8;window.TASKS=[${JSON.stringify(q)},${JSON.stringify(q)}]`, async run(R, p) { await R.step(600); await p.click('#play'); await R.step(400); await R.step(400); await p.evaluate(() => window.scrollTo(0, 0)); R.roll(); await R.wait(450); for (const k of keys) { await R.tap(k.length > 1 && k !== 'ok' ? k : `.key[data-k="${k}"]`, 260, 'key'); await R.wait(90); } await R.wait(900); } });
clips.math1 = math({ t: 'add', lv: 1, a: 4, b: 3 }, ['7', 'ok']);
clips.math2 = math({ t: 'add', lv: 5, a: 45, b: 36 }, ['1', '[data-carry="1"]', '8', 'ok']);
clips.math3 = math({ t: 'sub', lv: 6, a: 708, b: 419 }, ['[data-top="2"]', '[data-top="1"]', '9', '8', '2', 'ok']);
clips.paint = { app: 'sugipaint', async run(R, p) { await R.step(800); R.roll(); await R.wait(150); await p.evaluate(() => 0); const arc = (r) => Array.from({ length: 24 }, (_, i) => { const a = Math.PI + (Math.PI * i) / 23; return [195 + Math.cos(a) * r, 430 + Math.sin(a) * r]; }); const cols = p.locator('#color-row > *'); await R.tap('[data-size="large"]', 250); for (const [i, r] of [[0, 160], [1, 128], [2, 96], [4, 64]]) { await R.tap(cols.nth(i), 220); await R.drag(arc(r), 650); } await R.wait(500); } };
clips.chess = { app: 'chess', async run(R, p) { await R.step(800); await p.click('[data-go="setup"]'); await R.step(500); await p.locator('#btn-start').click(); await R.step(800); R.roll(); await R.wait(250); for (const [a, b] of [[52, 36], [62, 45]]) { await R.tap('#board > *', 300, 'move', a); await R.wait(150); await R.tap('#board > *', 260, 'move', b); for (let i = 0; i < 20; i++) { await new Promise(r => setTimeout(r, 30)); await R.frame(); } } await R.wait(600); } };
clips.tune = { app: 'music-dashboard', async run(R, p) { await R.step(800); await p.click('[data-mode="little"]'); await R.step(4500); R.roll(); await R.wait(200); for (const i of [0, 2, 4, 2, 0, 1, 3]) { await R.tap(`button[aria-label^="${'CDEFG'[i]} "]`, 200, 'note'); await R.wait(130); } await R.wait(500); } };
module.exports = clips;

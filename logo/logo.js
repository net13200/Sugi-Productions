// The Sugi Productions logo film. Everything is a function of the time t (seconds), so any frame can be drawn on its own.
// 1. A flipbook: storyboard sketches, then colour frames (its own small scene, drawn into the texture `book`).
// 2. The camera turns out to be looking at the face of a letter: SUGI is cut out of the flipbook.
// 3. The letters turn to copper, the seven strokes of 杉 paint themselves, PRODUCTIONS turns in like pages.
import * as THREE from 'three';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { flips, shows } from './timing.js';
const Q = new URLSearchParams(location.search), PORTRAIT = Q.get('o') === 'p', SUB = +(Q.get('s') || 12), W = PORTRAIT ? 1080 : 1920, H = PORTRAIT ? 1920 : 1080, ASP = W / H;
const P = await (await fetch('plan.json')).json(), T1 = P.pull_back, HIT = P.hit, K = (HIT - T1) / 2.97; // K stretches the small movements when the moments in plan.json move apart
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lin = (t, a, b) => clamp((t - a) / (b - a)), ss = (t, a, b) => { const x = lin(t, a, b); return x * x * (3 - 2 * x); }, mix = (a, b, x) => a + (b - a) * x;
const out3 = x => 1 - (1 - x) ** 3, back = x => 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2, rnd = i => { const s = Math.sin(i * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const COPPER = new THREE.Color('#d98a4e'), LEAF = new THREE.Color('#35c46f'), CREAM = new THREE.Color('#fff1d8');

const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.setSize(W, H, false); R.autoClear = true; R.outputColorSpace = THREE.LinearSRGBColorSpace; document.body.append(R.domElement);
const target = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, ...o });
const book = target(W, H, { depthBuffer: true }), shot = target(W, H, { depthBuffer: true }), sum = target(W, H, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });

/* ---------- 1. the flipbook ---------- */
const TL = new THREE.TextureLoader(), tex = async n => { const t = await TL.loadAsync(`pages/${PORTRAIT ? 'p' : 'l'}/${n}.jpg`); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
const NS = P.sketches.length, sketches = await Promise.all(P.sketches.map((_, i) => tex(`${i + 1}/0`))), colours = await Promise.all(P.frames.map((_, i) => tex(`${i + 1 + NS}/0`))), paper = await tex('paper');

// The first page: a pencil draws the 杉 mark on the same paper.
const MARK = [ // the strokes of icon.svg, in writing order
  [[14, 34], [24, 33], [36, 33.5], [46, 34.5]], [[30, 12], [29.5, 32], [30, 55], [30, 88]], [[30, 42], [25, 50], [20, 58], [16, 66]], [[30, 42], [35, 50], [40, 58], [44, 66]],
  [[76, 14], [68, 20], [62, 26], [58, 32]], [[86, 40], [76, 47], [68, 54], [62, 60]], [[96, 68], [84, 76], [74, 82], [66, 90]]];
const first = (() => { const c = document.createElement('canvas'); c.width = PORTRAIT ? 900 : 1600; c.height = PORTRAIT ? 1600 : 900; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; })();
function firstPage(done) { // done: 0..1, how much is drawn
  const c = first.image, g = c.getContext('2d'); g.drawImage(paper.image, 0, 0, c.width, c.height);
  const k = 7, X = c.width / 2 - 55 * k, Y = c.height / 2 - 51 * k; g.lineCap = 'round'; let n = 0;
  MARK.forEach((s, i) => {
    const curve = new THREE.CubicBezierCurve(...s.map(p => new THREE.Vector2(X + p[0] * k, Y + p[1] * k))), r = (i < 4 ? 3.5 : 2.75) * k, L = curve.getLength(), upto = clamp((done * 7.6 - i) / .9);
    for (let j = 0; j < L / 2.1 * upto; j++) { // pencil hatching across the stroke
      const at = clamp(j * 2.1 / L + .004 * (rnd(++n) - .5)), p = curve.getPointAt(at), T = curve.getTangentAt(at), e = r * (1 + .3 * rnd(++n)), a = Math.atan2(T.y, T.x) + 1.1; g.strokeStyle = `rgba(52,40,84,${.16 + .22 * rnd(++n)})`; g.lineWidth = 1.5;
      g.beginPath(); g.moveTo(p.x - Math.cos(a) * e, p.y - Math.sin(a) * e); g.lineTo(p.x + Math.cos(a) * e, p.y + Math.sin(a) * e); g.stroke();
    }
  });
  g.strokeStyle = 'rgba(52,40,84,.35)'; g.lineWidth = 1.5; const m = 58; for (const d of [0, 3]) g.strokeRect(m + d, m - d, c.width - 2 * m, c.height - 2 * m); // the storyboard frame
  first.needsUpdate = true;
}
// The pages are moving pictures; only the frames needed now are kept in memory.
const FL = flips(P), SHOW = shows(P, FL), reel = new Map(); let drawn = -1;
const still = (k, t) => `${k}/${Math.max(0, Math.floor((Math.min(t, SHOW[k][1]) - SHOW[k][0]) * (k <= NS ? 10 : 30) + 1e-6))}`;
async function load(t, t2) {
  const want = new Set(); for (let k = 1; k < SHOW.length; k++) if (t2 >= SHOW[k][0] && t <= SHOW[k][1]) for (const x of [t, t2]) want.add(still(k, Math.max(x, SHOW[k][0])));
  for (const [n, x] of reel) if (!want.has(n)) { x.dispose(); reel.delete(n); }
  await Promise.all([...want].filter(n => !reel.has(n)).map(async n => reel.set(n, await tex(n))));
  const d = lin(t, ...P.pencil); if (t < SHOW[0][1] && d !== drawn) firstPage(drawn = d);
}
const sheet = (k, t) => k ? reel.get(still(k, t)) : first;
const PW = PORTRAIT ? 2 * ASP : 2 * ASP, PH = 2, LEN = PORTRAIT ? PW : PH, SEG = 28;
const pageMat = () => new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { map: { value: null }, back: { value: paper }, shade: { value: 0 } },
  vertexShader: 'varying vec2 vU; varying vec3 vN,vP; void main(){ vU=uv; vN=normalMatrix*normal; vec4 p=modelViewMatrix*vec4(position,1.); vP=p.xyz; gl_Position=projectionMatrix*p; }',
  fragmentShader: `uniform sampler2D map,back; uniform float shade; varying vec2 vU; varying vec3 vN,vP;
    void main(){ vec3 n=normalize(vN), v=normalize(-vP); bool f=gl_FrontFacing; if(!f) n=-n; vec3 c=f?texture2D(map,vU).rgb:texture2D(back,vU).rgb*.55+.2*texture2D(map,vU).rgb;
      float fold=${PORTRAIT ? 'vU.x' : '1.-vU.y'}; float l=.58+.42*clamp(dot(n,normalize(vec3(-.15,.35,1.))),0.,1.); float s=pow(clamp(dot(n,normalize(v+normalize(vec3(.2,.9,.6)))),0.,1.),26.)*.18;
      c=c*l*(1.-shade*mix(.75,.15,fold))+s*shade*0.+s*(1.-l); gl_FragColor=vec4(c,1.); }` });
function pageGeo() { const g = new THREE.PlaneGeometry(1, 1, PORTRAIT ? SEG : 1, PORTRAIT ? 1 : SEG); return g; }
// Bends a page round its bound edge (top in landscape, left in portrait). p: 0 lying flat .. 1 turned over.
function bend(g, p, z) {
  const pos = g.attributes.position, uv = g.attributes.uv, nor = g.attributes.normal, A = [], N = SEG; let y = 0, h = 0; const e = p * p * (3 - 2 * p);
  for (let i = 0; i <= N; i++) { const u = i / N, a = Math.PI * clamp(mix(e, ss(p * 1.35, .35 * (1 - u), .35 * (1 - u) + 1), .7)) * 1.02; A.push([y, h, a]); y += Math.cos(a) * LEN / N; h += Math.sin(a) * LEN / N; }
  for (let i = 0; i < pos.count; i++) {
    const u = PORTRAIT ? uv.getX(i) : 1 - uv.getY(i), [d, q, a] = A[Math.round(u * N)];
    if (PORTRAIT) { pos.setXYZ(i, -PW / 2 + d, (uv.getY(i) - .5) * PH, z + q); nor.setXYZ(i, -Math.sin(a), 0, Math.cos(a)); }
    else { pos.setXYZ(i, (uv.getX(i) - .5) * PW, PH / 2 - d, z + q); nor.setXYZ(i, 0, Math.sin(a), Math.cos(a)); }
  }
  pos.needsUpdate = nor.needsUpdate = true;
}
const bs = new THREE.Scene(), bc = new THREE.PerspectiveCamera(35, ASP, .05, 50), pool = Array.from({ length: 9 }, () => { const m = new THREE.Mesh(pageGeo(), pageMat()); m.frustumCulled = false; bs.add(m); return m; }); bs.background = new THREE.Color('#120c20');
function drawBook(t, jx, jy) {
  let first = FL.findIndex(f => t < f.t + f.d); if (first < 0) first = FL.length; let over = 0; const now = [];
  for (let k = first; k < first + pool.length; k++) { const f = FL[k], p = f ? lin(t, f.t, f.t + f.d) : 0; now.push(p); }
  pool.forEach((m, i) => {
    const k = first + i; m.visible = k < SHOW.length && t >= SHOW[k][0] && (i === 0 || now[i - 1] > 0); if (!m.visible) return;
    m.material.uniforms.map.value = sheet(k, t); m.material.uniforms.shade.value = i ? Math.cos(Math.min(now[i - 1], 1) * Math.PI / 2) * .28 : 0; bend(m.geometry, now[i], -i * .006);
  });
  const push = ss(t, 0, T1 * .86), fit = 1 / Math.tan(17.5 * Math.PI / 180), d = fit * mix(1.2, .965, push); bc.position.set(mix(.16, 0, push), mix(-.22, 0, push), d); bc.rotation.z = mix(-.035, 0, push); bc.lookAt(0, 0, 0); bc.rotateZ(mix(-.03, 0, push));
  bc.setViewOffset(W, H, jx, jy, W, H); R.setRenderTarget(book); R.render(bs, bc);
}

/* ---------- 2. the letters ---------- */
const font = new Font(await new TTFLoader().loadAsync('baloo.ttf')), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(35, ASP, .01, 200);
const U = { uBook: { value: book.texture }, uRes: { value: new THREE.Vector2(W, H) }, uWipe: { value: -9 }, uFoot: { value: 1 } };
// A lit material whose surface shows the flipbook until the wipe (running left to right) has passed.
function windowed(opts, amount) {
  const m = new THREE.MeshPhysicalMaterial(opts);
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>', '#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform sampler2D uBook; uniform vec2 uRes; uniform float uWipe;')
      .replace('#include <opaque_fragment>', `float wx=vW.x+vW.y*.35; float f=smoothstep(uWipe-.1,uWipe+.1,wx); float edge=exp(-pow((wx-uWipe)/.1,2.));
        vec3 film=texture2D(uBook,gl_FragCoord.xy/uRes).rgb; outgoingLight*=mix(.62,1.22,smoothstep(-.05,1.02,vW.y)); outgoingLight=mix(outgoingLight,film*${amount.toFixed(2)}+outgoingLight*${(1 - amount).toFixed(2)},f)+vec3(1.,.72,.38)*edge*1.1;\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'w' + amount; return m;
}
const face = windowed({ color: COPPER, metalness: .82, roughness: .34, clearcoat: .5, clearcoatRoughness: .25 }, 1), side = windowed({ color: '#a85f30', metalness: .9, roughness: .28 }, .5);
// The font's outlines, cleaned: no doubled points (they leave seams), and the largest outline is the letter, the others its holes.
function outline(c, size) {
  const clean = pts => pts.filter((p, i) => p.distanceTo(pts[(i + 1) % pts.length]) > size * .002), all = [];
  for (const s of font.generateShapes(c, size)) { const e = s.extractPoints(14); all.push(clean(e.shape), ...e.holes.map(clean)); }
  all.sort((a, b) => Math.abs(THREE.ShapeUtils.area(b)) - Math.abs(THREE.ShapeUtils.area(a))); const shape = new THREE.Shape(all[0]); shape.holes = all.slice(1).map(h => new THREE.Path(h)); return shape;
}
const glyph = (c, size, depth, bevel) => { const g = new THREE.ExtrudeGeometry(outline(c, size), { depth, curveSegments: 14, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * .8, bevelSegments: 4 }); g.translate(0, 0, -depth - bevel); g.computeBoundingBox(); return g; };
// Lays out a word with equal gaps between the drawn shapes; returns meshes with their left edge at x.
function word(text, cap, gap, depth, bevel, mats) {
  const probe = glyph('I', 1, .1, 0).boundingBox, size = cap / (probe.max.y - probe.min.y), group = new THREE.Group(); let x = 0;
  for (const c of text) { const g = glyph(c, size, depth, bevel), b = g.boundingBox; g.translate(-b.min.x, 0, 0); const m = new THREE.Mesh(g, mats); m.position.x = x; group.add(m); x += b.max.x - b.min.x + gap; }
  group.userData.width = x - gap; return group;
}
const sugi = word('SUGI', 1, .1, .34, .022, [face, side]), SW = sugi.userData.width; scene.add(sugi);
const cream = new THREE.MeshPhysicalMaterial({ color: CREAM, metalness: .1, roughness: .38, clearcoat: .6, clearcoatRoughness: .3 });
let cap = .2, prod; for (let i = 0; i < 6; i++) { prod = word('PRODUCTIONS', cap, cap * .32, .05, .007, cream); cap *= SW / prod.userData.width; } prod = word('PRODUCTIONS', cap, cap * .32, .05, .007, cream);
prod.position.y = -cap - .2; scene.add(prod); const BOTTOM = prod.position.y;

/* ---------- 3. the mark ---------- */
const MH = PORTRAIT ? 1.75 : 1 - BOTTOM + .1, MK = MH / 83, MX = PORTRAIT ? SW / 2 - 53 * MK : -.42 - 99 * MK, MY = PORTRAIT ? 1.34 + 91 * MK : 1.05 + 8.5 * MK; // svg units to world
const SIDES = 24, RINGS = 54, CAP = 9;
const strokes = MARK.map((s, i) => {
  const curve = new THREE.CubicBezierCurve3(...s.map(p => new THREE.Vector3(MX + p[0] * MK, MY - p[1] * MK, i === 2 || i === 3 ? -.02 : 0))), trunk = i < 4, r = (trunk ? 4.2 : 3.5) * MK, n = (RINGS + 1) * (SIDES + 1), g = new THREE.BufferGeometry(), idx = [];
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  for (let a = 0; a < RINGS; a++) for (let b = 0; b < SIDES; b++) { const q = a * (SIDES + 1) + b, w = q + SIDES + 1; idx.push(q, q + 1, w, w, q + 1, w + 1); } g.setIndex(idx);
  const m = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ vertexColors: true, metalness: trunk ? .7 : .25, roughness: .34, clearcoat: .7, clearcoatRoughness: .22, side: THREE.DoubleSide, emissive: trunk ? '#ff9a4a' : '#5cff9a', emissiveIntensity: 0 })); m.frustumCulled = false; scene.add(m);
  return { m, g, curve, L: curve.getLength(), r, trunk, t: P.strokes + i * P.stroke_gap, a: trunk ? COPPER.clone().multiplyScalar(1.1) : new THREE.Color('#7df09a'), b: trunk ? new THREE.Color('#9a5426') : new THREE.Color('#1fa65a') };
});
// Redraws a stroke as far as the brush has come, with round ends.
function paint(s, k) {
  const pos = s.g.attributes.position, nor = s.g.attributes.normal, col = s.g.attributes.color, Z = new THREE.Vector3(0, 0, 1), c = new THREE.Color(), v = new THREE.Vector3(); let i = 0;
  for (let a = 0; a <= RINGS; a++) {
    let u, off = 0; if (a < CAP) { u = 0; off = -Math.cos(a / CAP * Math.PI / 2); } else if (a > RINGS - CAP) { u = k; off = Math.sin((a - RINGS + CAP) / CAP * Math.PI / 2); } else u = k * (a - CAP) / (RINGS - 2 * CAP);
    const p = s.curve.getPointAt(clamp(u)), T = s.curve.getTangentAt(clamp(u)), B = new THREE.Vector3().crossVectors(Z, T).normalize(), q = Math.sqrt(Math.max(0, 1 - off * off)), r = s.r * mix(.35, 1, out3(lin(k, 0, .35))); c.copy(s.a).lerp(s.b, u);
    for (let b = 0; b <= SIDES; b++, i++) { const w = b / SIDES * Math.PI * 2; v.copy(B).multiplyScalar(Math.cos(w) * q).addScaledVector(Z, Math.sin(w) * q).addScaledVector(T, off); nor.setXYZ(i, v.x, v.y, v.z); pos.setXYZ(i, p.x + v.x * r, p.y + v.y * r, p.z + v.z * r * .8); col.setXYZ(i, c.r, c.g, c.b); }
  }
  pos.needsUpdate = nor.needsUpdate = col.needsUpdate = true;
}

/* ---------- light, air and loose pages ---------- */
{ // soft boxes reflected by the metal
  const e = new THREE.Scene(); e.background = new THREE.Color('#1a1030'); const box = (x, y, z, w, h, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); e.add(m); };
  box(0, 7, 5, 12, 2.4, '#fff0dc', 9); box(-8, 1, 4, 2, 9, '#ffc890', 6); box(8, 0, 5, 1.6, 9, '#b9a4ff', 5); box(3, -6, 6, 9, 1.6, '#ff8fb0', 2); box(0, 1, 10, 9, 5, '#fff6ea', 1.5); box(-3, 3, -8, 9, 4, '#7f6be0', 2.5);
  scene.environment = new THREE.PMREMGenerator(R).fromScene(e, .03).texture;
}
const key = new THREE.DirectionalLight('#fff0dc', 1.5); key.position.set(-2, 4, 5); scene.add(key); const sweep = new THREE.PointLight('#ffe2b8', 0, 0, 1.6); scene.add(sweep);
const quad = new THREE.PlaneGeometry(2, 2), FV = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,1.,1.); }';
const sky = new THREE.Mesh(quad, new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { c: { value: new THREE.Vector2(.5, .5) }, glow: { value: 0 }, burst: { value: 0 }, dawn: { value: 0 }, t: { value: 0 }, asp: { value: ASP } }, vertexShader: FV,
  fragmentShader: `varying vec2 v; uniform vec2 c; uniform float glow,burst,dawn,t,asp; float h(float x){return fract(sin(x*91.7)*4375.5);} float n(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(i),h(i+1.),f);}
    void main(){ vec2 d=(v-c)*vec2(asp,1.)/max(1.,asp*.62); float r=length(d), a=atan(d.y,d.x); vec3 col=mix(vec3(.060,.030,.125),vec3(.010,.006,.026),smoothstep(0.,.95,r));
      float ca=cos(a),sa=sin(a); float ray=n(ca*5.+t*.14+7.)*n(sa*6.-t*.11+3.)*n((ca+sa)*9.+t*.07+20.); col+=vec3(.55,.24,.30)*exp(-r*r*5.)*.17*glow+vec3(1.,.62,.36)*ray*exp(-r*2.)*smoothstep(0.,.35,r)*(.28*glow+1.3*burst)+vec3(1.,.66,.4)*exp(-r*r*9.)*.45*burst; float low=v.y+.12; col+=dawn*(vec3(.85,.30,.15)*exp(-low*low*9.)*.42+vec3(.55,.14,.28)*exp(-low*low*2.6)*.20+vec3(1.,.6,.34)*ray*exp(-r*1.4)*.35); gl_FragColor=vec4(col,1.); }` })); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);
const loose = Array.from({ length: 18 }, (_, i) => { // pages that come loose as the camera pulls back
  const g = new THREE.PlaneGeometry(.8, .45, 12, 1), p = g.attributes.position; if (PORTRAIT) g.scale(.62, 1.5, 1); const c = .25 + .5 * rnd(i + 3); for (let j = 0; j < p.count; j++) p.setZ(j, c * p.getX(j) ** 2 * 1.6); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: i % 3 ? colours[(i * 5) % colours.length] : sketches[i / 3 % sketches.length | 0], side: THREE.DoubleSide, roughness: .8, transparent: true, envMapIntensity: .5 })); scene.add(m); return m; });
const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, '#fff'); r.addColorStop(.35, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const motes = Array.from({ length: 70 }, (_, i) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: i % 4 ? '#ffcf96' : '#9be8b4', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); scene.add(m); return m; });
const needleShape = new THREE.Shape(); needleShape.moveTo(0, -1); needleShape.quadraticCurveTo(.42, 0, 0, 1); needleShape.quadraticCurveTo(-.42, 0, 0, -1);
const leaves = Array.from({ length: 64 }, (_, i) => { const m = new THREE.Mesh(new THREE.ShapeGeometry(needleShape, 6), new THREE.MeshStandardMaterial({ color: ['#35c46f', '#7df09a', '#1fa65a', '#e0a060'][i % 9 === 0 ? 3 : i % 3], side: THREE.DoubleSide, roughness: .5 })); m.visible = false; scene.add(m); return m; });
const tips = strokes.map(s => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: s.trunk ? '#ffb870' : '#9dffbe', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); scene.add(m); return m; });

// Storyboard pages folded into birds. They rise from behind the letters and fly off towards the light.
const birds = Array.from({ length: PORTRAIT ? 15 : 19 }, (_, i) => {
  const g = new THREE.Group(), mat = new THREE.MeshStandardMaterial({ color: i % 5 === 2 ? '#ffc48a' : '#fff1d8', side: THREE.DoubleSide, roughness: .75, flatShading: true, emissive: '#5a2c20', emissiveIntensity: .5 });
  const tri = v => { const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(v.flat(2), 3)); b.computeVertexNormals(); return new THREE.Mesh(b, mat); }; // flies towards +x
  const body = tri([[[1, .1, 0], [-.1, .12, .1], [-.1, -.14, 0]], [[1, .1, 0], [-.1, -.14, 0], [-.1, .12, -.1]], [[-.1, .1, .07], [-1, .28, 0], [-.1, -.12, 0]], [[-.1, .1, -.07], [-.1, -.12, 0], [-1, .28, 0]], [[1, .1, 0], [1.3, -.02, 0], [.9, .02, 0]]]);
  const wing = z => tri([[[.42, .08, 0], [-.38, .08, 0], [-.12, .08, z * 1.5]], [[.42, .08, 0], [-.12, .08, z * 1.5], [.22, .12, z * .75]]]), l = wing(1), r = wing(-1); g.add(body, l, r); g.userData = { l, r }; g.rotation.order = 'YZX'; scene.add(g); return g;
});
function flock(t) {
  birds.forEach((g, i) => {
    const s = t - HIT + 1.1 - 1.5 * rnd(i + 11), u = s / 4.6, v = .8 + .4 * rnd(i + 12); g.visible = s > 0; if (!g.visible) return;
    const at = u => [CX + (PORTRAIT ? -1.5 : -2.6) + 1.6 * (rnd(i + 13) - .5) + (PORTRAIT ? 3.1 : 5.4) * u * v + .5 * u * u, CY - 1.5 + 1.1 * rnd(i + 14) + (PORTRAIT ? 3.3 : 2.5) * (u * v) ** 1.25 + .05 * Math.sin(s * 1.9 + i), -.9 - 1.8 * rnd(i + 15) - 2.2 * u];
    const a = at(Math.max(0, u)), b = at(Math.max(0, u) + .02), dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2]; g.position.set(...a); g.rotation.set(.5 + .15 * Math.sin(s * 1.3 + i), -Math.atan2(dz, dx), Math.atan2(dy, Math.hypot(dx, dz)) * .8);
    const beat = s * (8.5 + 3 * rnd(i + 16)) + i, glide = .45 + .55 * ss(Math.sin(s * 1.4 + i * 2), -.4, .5), f = .25 + .75 * Math.sin(beat) * glide; g.userData.l.rotation.x = -f; g.userData.r.rotation.x = f; g.scale.setScalar(mix(.13, .22, rnd(i + 17)) * ss(s, 0, .5));
  });
}

/* ---------- camera ---------- */
const left = PORTRAIT ? 0 : MX + 10 * MK, top = PORTRAIT ? MY - 8 * MK : 1, CX = (left + SW) / 2, CY = (top + BOTTOM) / 2, FIT = (SW - left) / (PORTRAIT ? .74 : .68) / (2 * Math.tan(17.5 * Math.PI / 180) * ASP);
const uBox = sugi.children[1], START = new THREE.Vector3(uBox.position.x + uBox.geometry.boundingBox.max.x / 2, .125, 0), D0 = PORTRAIT ? .24 : .3;
function camera(t) {
  const k = lin(t, T1, HIT + .15), e = 1 - (1 - k) ** 2.1, a = ss(k, 0, .22), z = e * mix(a, 1, k), d = D0 * (FIT / D0) ** z * mix(1, .92, out3(lin(t, HIT - .4 * K, P.length + 1.2)));
  const m = ss(t, T1 + .2 * K, T1 + 1.45 * K), m2 = ss(t, P.strokes - .5 * K, HIT + .1), x = mix(mix(START.x, SW / 2, m), CX, m2), y = mix(mix(START.y, .45, m), CY, m2);
  const swing = Math.sin(Math.PI * lin(t, T1 + .12, HIT + .1) ** .75), yaw = -.72 * swing + .06 * ss(t, HIT - .5, HIT + 1) * (1 - lin(t, HIT + .2, P.length + .6)), pitch = -.3 * Math.sin(Math.PI * lin(t, T1 + .12, HIT - .2)), roll = -.1 * swing;
  cam.position.set(x + d * Math.sin(yaw) * Math.cos(pitch), y + d * Math.sin(pitch), d * Math.cos(yaw) * Math.cos(pitch)); cam.up.set(0, 1, 0); cam.lookAt(x, y, 0); cam.rotateZ(roll); return d;
}
function set(t) {
  camera(t); cam.updateMatrixWorld(); const c = new THREE.Vector3(SW / 2, .35, -1.5).project(cam); sky.material.uniforms.c.value.set(c.x / 2 + .5, c.y / 2 + .5);
  const burst = t < HIT ? ss(t, HIT - .12, HIT) : Math.exp(-(t - HIT) * 1.5); sky.material.uniforms.dawn.value = ss(t, HIT - 1.2, HIT + 1.6); flock(t); Object.assign(sky.material.uniforms.glow, { value: ss(t, T1, HIT) }); sky.material.uniforms.burst.value = burst; sky.material.uniforms.t.value = t;
  U.uWipe.value = mix(-.5, SW + .9, ss(t, HIT - .72 * K, HIT + .05)); scene.environmentRotation.set(0, mix(-1.5, .25, ss(t, T1, HIT + .6)) + .06 * (t - HIT), 0);
  const gleam = lin(t, HIT + .5, HIT + 2.2); sweep.position.set(mix(left - .8, SW + .9, gleam), .9, .75); sweep.intensity = 7 * Math.sin(Math.PI * gleam);
  prod.children.forEach((m, i) => { const k = lin(t, HIT - (.7 - i * .034) * K, HIT - (.7 - i * .034 - .36) * K); m.visible = k > 0; m.rotation.y = -Math.PI * .62 * (1 - back(k)); m.scale.setScalar(mix(.7, 1, out3(k))); });
  strokes.forEach((s, i) => { const k = lin(t, s.t, s.t + .3 * K); s.m.visible = k > 0; if (!k) { tips[i].visible = false; return; } const e = out3(k) * .6 + k * .4; paint(s, e); s.m.material.emissiveIntensity = .55 * (1 - ss(t, s.t + .1, s.t + .8)); const p = s.curve.getPointAt(e), q = 1 - ss(t, s.t + .2 * K, s.t + .5 * K); tips[i].visible = q > 0; tips[i].position.set(p.x, p.y, .12); tips[i].scale.setScalar(.34 * q + .001); tips[i].material.opacity = .9 * q; });
  loose.forEach((m, i) => { const s = (t - T1 - .05) / K - .9 * rnd(i + 40), side = i % 2 ? 1 : -1; m.visible = s > 0 && t < HIT + .3; m.position.set(SW / 2 + side * (.5 + 1.5 * rnd(i) + s * (.35 + .5 * rnd(i + 9))), .5 + 1.7 * (rnd(i + 20) - .42) - .16 * s * s + .1 * Math.sin(s * 3 + i), -1 - 1.6 * rnd(i + 30) - s * .55); m.rotation.set(s * (1 + rnd(i + 5)) + i, s * (1.3 * rnd(i + 6) - .5) + i * 2, s * .6 * side + i); m.material.opacity = ss(s, 0, .25) * (1 - ss(t, HIT - K, HIT - .1)) * .85; });
  motes.forEach((m, i) => { const z = mix(-3, 2.2, rnd(i)), w = 1 + Math.max(0, -z) * .3; m.position.set(CX + (rnd(i + 100) - .5) * 7.5 * w * (PORTRAIT ? .6 : 1) + .12 * Math.sin(t * .7 + i), CY + (rnd(i + 200) - .5) * 4 * w * (PORTRAIT ? 1.6 : 1) + .09 * (t - 3), z); m.scale.setScalar(mix(.012, .05, rnd(i + 300) ** 3)); m.material.opacity = ss(t, T1 + .5 * K, T1 + 1.8 * K) * (.25 + .5 * rnd(i + 400)) * (.7 + .3 * Math.sin(t * 2 + i * 3)); });
  leaves.forEach((m, i) => { const s0 = strokes[4 + i % 3], s = t - (i < 30 ? s0.t + .3 * rnd(i) : HIT - .02); m.visible = s > 0; if (s <= 0) return; const p = s0.curve.getPointAt(rnd(i + 50)), a = rnd(i + 60) * 6.283, v = (i < 30 ? .35 : .95) * (.3 + rnd(i + 70)), q = (1 - Math.exp(-2.6 * s)) / 2.6 * 2.2;
    m.position.set(p.x + Math.cos(a) * v * q + .1 * Math.sin(s * 1.7 + i) * s * .5, p.y + Math.sin(a) * v * q + .12 * q - .085 * s * s, .05 + rnd(i + 80) * .9 * q); m.rotation.set(s * (1 + 2 * rnd(i + 1)) + i, s * 1.5 * rnd(i + 2) + i, a + s); const z = mix(.03, .055, rnd(i + 90)) * ss(s, 0, .12) * (1 - ss(s, 1.5 + rnd(i), 2.6 + rnd(i) * 1.2)); m.scale.setScalar(Math.max(z, 1e-5)); });
}

/* ---------- putting a frame together: motion blur, glow, grade ---------- */
const fs = new THREE.Scene(), fc = new THREE.Camera(), fq = new THREE.Mesh(quad); fq.frustumCulled = false; fs.add(fq);
const pass = (mat, to, clear = true) => { fq.material = mat; R.autoClear = clear; R.setRenderTarget(to); R.render(fs, fc); R.autoClear = true; };
const shader = (uniforms, fragmentShader, o = {}) => new THREE.ShaderMaterial({ uniforms, vertexShader: FV, fragmentShader: 'varying vec2 v;' + fragmentShader, depthTest: false, depthWrite: false, ...o });
const add = shader({ m: { value: null }, k: { value: 1 } }, 'uniform sampler2D m; uniform float k; void main(){ gl_FragColor=vec4(min(texture2D(m,v).rgb,vec3(8.))*k,1.); }', { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });
const bright = shader({ m: { value: null }, k: { value: 0 } }, 'uniform sampler2D m; uniform float k; void main(){ vec3 c=texture2D(m,v).rgb; float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(.75,1.5,l)*k,1.); }');
const blur = shader({ m: { value: null }, d: { value: new THREE.Vector2() } }, 'uniform sampler2D m; uniform vec2 d; void main(){ vec3 s=vec3(0.); float w=0.; for(int i=-10;i<=10;i++){ float g=exp(-float(i*i)/36.); s+=texture2D(m,v+d*float(i)).rgb*g; w+=g; } gl_FragColor=vec4(s/w,1.); }');
const levels = [4, 12].map(k => [target(W / k | 0, H / k | 0), target(W / k | 0, H / k | 0)]);
const grade = shader({ m: { value: sum.texture }, a: { value: levels[0][0].texture }, b: { value: levels[1][0].texture }, fade: { value: 1 }, seed: { value: 0 }, asp: { value: ASP } }, `uniform sampler2D m,a,b; uniform float fade,seed,asp;
  float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+seed); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  void main(){ vec3 c=texture2D(m,v).rgb+texture2D(a,v).rgb*.30+texture2D(b,v).rgb*.45; vec2 d=(v-.5)*vec2(min(asp,1.2),min(1./asp,1.2)); c*=1.-.55*smoothstep(.25,.95,length(d)*1.25); c*=fade;
    vec3 x=max(c-.7,0.); c=min(c,.7)+.3*(1.-exp(-x/.3)); c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); c+=(h(gl_FragCoord.xy)-.5)*.022; gl_FragColor=vec4(c,1.); }`);
async function draw(t0, seed) {
  await load(t0, t0 + .6 / P.fps);
  R.setRenderTarget(sum); R.setClearColor(0, 1); R.clear();
  for (let s = 0; s < SUB; s++) {
    const t = t0 + (s + .5) / SUB * .6 / P.fps, jx = (s + .5) / SUB - .5, jy = ((s * .618034) % 1) - .5; // open shutter, with a shifted grid for smooth edges
    drawBook(t, jx, jy); let src = book;
    if (t >= T1) { set(t); cam.setViewOffset(W, H, jx, jy, W, H); R.setRenderTarget(shot); R.render(scene, cam); src = shot; }
    add.uniforms.m.value = src.texture; add.uniforms.k.value = 1 / SUB; pass(add, sum, false);
  }
  bright.uniforms.k.value = ss(t0, T1, T1 + 1.2); let from = sum;
  for (const [a, b] of levels) { bright.uniforms.m.value = sum.texture; pass(bright, b); for (const [x, y, p, q] of [[1, 0, b, a], [0, 1, a, b], [1, 0, b, a], [0, 1, a, b], [0, 0, b, a]]) { blur.uniforms.m.value = p.texture; blur.uniforms.d.value.set(x / a.width, y / a.height); pass(blur, q); } }
  grade.uniforms.fade.value = ss(t0, 0, .3); grade.uniforms.seed.value = seed; pass(grade, null); return R.domElement.toDataURL('image/jpeg', .96);
}
window.at = t => draw(t, .37); window.frame = i => draw(i / P.fps, (i * .137) % 1); window.ready = true;

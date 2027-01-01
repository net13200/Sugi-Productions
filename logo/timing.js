// When each page of the flipbook turns: slow at first, then faster, then steady. Shared by the picture and (through render.js) the score.
export function flips(P) {
  const out = []; let t = P.first_flip, gap = 0.27;
  while (t < P.hit) { out.push({ t, d: Math.max(0.24, gap * 1.9) }); t += gap; gap = Math.max(0.1, gap * 0.84); }
  return out;
}

// When each page of the flipbook turns: slow at first, then faster, then steady. Shared by the picture and (through render.js) the score.
export function flips(P) {
  const out = []; let t = P.first_flip, gap = 0.44;
  while (t < P.hit) { out.push({ t, d: Math.max(0.34, gap * 1.7) }); t += gap; gap = Math.max(0.17, gap * 0.85); }
  return out;
}

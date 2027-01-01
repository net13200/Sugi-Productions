// When each page of the flipbook turns: `land` in plan.json lists [from, every] in seconds, so that the new page is there on the beat.
// Shared by the picture, the page cutter and the score. Page k of the deck is on screen from flip k-1 until flip k is over.
export function flips(P) {
  const out = [];
  P.land.forEach(([a, gap], i) => { const end = P.land[i + 1]?.[0] ?? a + .01; for (let b = a; b < end - .001; b += gap || 1) { const d = gap >= .5 ? .56 : .36; out.push({ t: b - d * .62, d }); } });
  return out;
}
export const shows = (P, F = flips(P)) => Array.from({ length: F.length + 1 }, (_, k) => [k ? F[k - 1].t : 0, k < F.length ? F[k].t + F[k].d : P.hit + .3]);

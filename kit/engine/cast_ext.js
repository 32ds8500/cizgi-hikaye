// Cast extension: extra outfits + hat / beard / glasses / scarf overlays.
// Imports the concatenated toon.js (toonbase + roman), so it shares the exact
// same OUTFITS object and Pen helpers as the cast drawing code.
import { OUTFITS, headBlob, headCenter, INK, SKIN, mul, mix } from './toon.js';

export const EXTRA_OUTFITS = {
  adam:   { tunic: '#3b6ea8', skin: SKIN,    hair: '#3a2a20', hat: '#c2733a' },
  adam2:  { tunic: '#b8493f', skin: '#e8c39e', hair: '#25201c', moustache: '#3a2a20' },
  adam3:  { tunic: '#4f7a52', skin: '#f0cfae', hair: '#5a3a22', beard: '#6b4a30', glasses: true },
  kadin:  { tunic: '#c25a7a', skin: SKIN,    hair: '#2c1e18', dress: '#d97a9a' },
  kadin2: { tunic: '#6b5a8c', skin: '#f3d6bb', hair: '#4a3020', scarf: '#e8c85a' },
  nine:   { tunic: '#8c8f96', skin: '#eed3b8', hair: '#e6e2dc', shawl: '#7a6a9c' },
  dede:   { tunic: '#3f6a6f', skin: '#f0cfae', hair: '#e8e4dc', beard: '#e8e4dc', glasses: true },
  cocuk:  { tunic: '#e8a13a', skin: SKIN,    hair: '#5a3b2a', small: true },
};

// Runs after romanFront on the same Pen/canvas.
export function drawCastExtras(p, A, opts = {}) {
  const O = typeof A.outfit === 'string' ? OUTFITS[A.outfit] : A.outfit;
  if (!O) return;
  const seed = opts.seed ?? 3;
  const H = headBlob(seed, 118, opts.facing || 0), W = 2 * H.a, u = W / 100;
  const cx = 300, cy = headCenter(seed);
  p.rot = null;   // romanFront may leave a rotation on the Pen; extras use raw design coords

  if (O.beard) {
    const pts = [[cx - 0.72 * H.a, cy + 0.18 * H.b], [cx - 0.62 * H.a, cy + 0.72 * H.b], [cx, cy + 1.28 * H.b], [cx + 0.62 * H.a, cy + 0.72 * H.b], [cx + 0.72 * H.a, cy + 0.18 * H.b], [cx + 0.45 * H.a, cy + 0.52 * H.b], [cx, cy + 0.62 * H.b], [cx - 0.45 * H.a, cy + 0.52 * H.b]];
    p.poly(pts, O.beard, INK, 5 * u);
    p.stroke([[cx - 0.18 * H.a, cy + 0.5 * H.b], [cx + 0.18 * H.a, cy + 0.5 * H.b]], 3.4 * u, mul(O.beard, [0.6, 0.5, 0.6]));
  }
  if (O.moustache) p.poly([[cx - 0.32 * H.a, cy + 0.16 * H.b], [cx, cy + 0.06 * H.b], [cx + 0.32 * H.a, cy + 0.16 * H.b], [cx, cy + 0.34 * H.b]], O.moustache, INK, 3 * u);

  if (O.hat) {
    const hy = cy - 0.86 * H.b;
    p.ell(cx, hy + 0.22 * H.b, 1.18 * H.a, 0.18 * H.b, mul(O.hat, [0.85, 0.82, 0.85]), INK, 5 * u);
    const crown = [[cx - 0.72 * H.a, hy + 0.2 * H.b], [cx - 0.6 * H.a, hy - 0.92 * H.b], [cx + 0.6 * H.a, hy - 0.92 * H.b], [cx + 0.72 * H.a, hy + 0.2 * H.b]];
    p.shadedFill(crown, O.hat, mul(O.hat, [0.62, 0.6, 0.7]), opts.light ?? -2.1, 0.5 * H.a, 0.4);
    p.inkRing(crown, 5 * u, 2 * u);
    p.band([[cx - 0.72 * H.a, hy + 0.12 * H.b], [cx + 0.72 * H.a, hy + 0.12 * H.b]], mul(O.hat, [0.55, 0.45, 0.45]), 10 * u, 3 * u, 'round');
  }
  if (O.glasses) {
    const g = p.g;
    for (const s of [-1, 1]) {
      const ex = cx + s * 0.4 * H.a, ey = cy - 0.18 * H.b;
      g.save(); g.beginPath(); g.ellipse(ex, ey, 0.31 * H.a, 0.24 * H.b, 0, 0, Math.PI * 2);
      g.fillStyle = '#bfe6f2aa'; g.fill(); g.lineWidth = 5 * u; g.strokeStyle = INK; g.stroke(); g.restore();
    }
    p.stroke([[cx - 0.09 * H.a, cy - 0.18 * H.b], [cx + 0.09 * H.a, cy - 0.18 * H.b]], 4 * u, INK);
  }
  if (O.scarf || O.shawl) {
    const c = O.scarf || O.shawl;
    p.poly([[cx - 0.85 * H.a, cy + 0.95 * H.b], [cx + 0.85 * H.a, cy + 0.95 * H.b], [cx + 0.7 * H.a, cy + 1.55 * H.b], [cx - 0.7 * H.a, cy + 1.55 * H.b]], c, INK, 4 * u);
  }
}

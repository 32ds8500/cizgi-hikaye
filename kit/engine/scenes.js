// Procedural 2D scene painters for the comic-story engine.
// Everything is a pure function of (g, grade, camera, frame): no DOM reads, no timers.
// Scenes draw in a virtual landscape of WW x HH (GY = ground line); comic.js maps a
// camera window of that world onto the 1080x1920 portrait frame.
import { INK } from './toon.js';

export const WW = 2400, HH = 1350, GY = 900;

const rng = (seed) => { let s = seed >>> 0 || 1; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; };
const dark = (c, k) => { const n = parseInt(c.slice(1), 16); const f = (x) => Math.round(x * k); return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`; };
const light = (c, k) => { const n = parseInt(c.slice(1), 16); const f = (x) => Math.round(x + (255 - x) * k); return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`; };
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// Light presets: sky stops, sun colour, cloud colour, star density, ground grade.
export const GRADES = {
  day:    { sky: ['#49a2e8', '#a8dcff'], sun: '#fff3c4', sunR: 95, clouds: '#ffffff', stars: 0,   ground: 1.0,  tint: '#ffffff00' },
  day2:   { sky: ['#6f9fe0', '#d4e9ff'], sun: '#fff8dc', sunR: 80, clouds: '#f2f9ff', stars: 0,   ground: 0.95, tint: '#ffffff00' },
  golden: { sky: ['#ef8b4f', '#ffd89a'], sun: '#fff0b0', sunR: 130, clouds: '#ffd9b0', stars: 0,  ground: 0.78, tint: '#ffcc8822' },
  dusk:   { sky: ['#243a72', '#c46b8a'], sun: '#ffd0a0', sunR: 110, clouds: '#d9a4bb', stars: 0.5, ground: 0.55, tint: '#4a3a7a33' },
  night:  { sky: ['#0b1638', '#27407a'], sun: '#f4f6ff', sunR: 48,  clouds: '#7e8cb5', stars: 1,   ground: 0.38, tint: '#101a4033' },
  fa:     { sky: ['#7fc5d8', '#e8f6e0'], sun: '#ffffff', sunR: 70,  clouds: '#ffffff', stars: 0,   ground: 1.05, tint: '#ffffff00' },
};

function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function poly(g, pts, fill, stroke = INK, w = 6) { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.lineWidth = w; g.strokeStyle = stroke; g.lineJoin = 'round'; g.stroke(); } }
function ell(g, x, y, rx, ry, fill, stroke = INK, w = 5) { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.lineWidth = w; g.strokeStyle = stroke; g.stroke(); } }

// ---------- sky ----------
function skyLayer(g, GR, cam, f, sunX = 1780, sunY = 250) {
  const grad = g.createLinearGradient(0, 0, 0, GY);
  grad.addColorStop(0, GR.sky[0]); grad.addColorStop(1, GR.sky[1]);
  g.fillStyle = grad; g.fillRect(0, 0, WW, GY + 4);
  if (GR.stars > 0) {
    const r = rng(77);
    for (let i = 0; i < 150 * GR.stars; i++) {
      const x = r() * WW, y = r() * GY * 0.72, s = 1 + r() * 2.2;
      g.globalAlpha = 0.5 + 0.5 * Math.sin(f * 0.04 + i);
      g.fillStyle = '#ffffff'; g.fillRect(x, y, s, s);
    }
    g.globalAlpha = 1;
  }
  const sg = g.createRadialGradient(sunX, sunY, 4, sunX, sunY, GR.sunR * 2.6);
  sg.addColorStop(0, GR.sun); sg.addColorStop(0.35, GR.sun + 'cc'); sg.addColorStop(1, GR.sun + '00');
  g.fillStyle = sg; g.beginPath(); g.arc(sunX, sunY, GR.sunR * 2.6, 0, Math.PI * 2); g.fill();
  ell(g, sunX, sunY, GR.sunR, GR.sunR, GR.sun, null);
  // clouds (parallax with camera x)
  const r = rng(31);
  for (let i = 0; i < 9; i++) {
    const base = r() * WW, y = 130 + r() * 380, s = 0.6 + r() * 0.9;
    let x = ((base - cam.x * 0.12) % (WW + 500) + WW + 500) % (WW + 500) - 250;
    g.globalAlpha = 0.75;
    for (let k = 0; k < 4; k++) ell(g, x + k * 60 * s, y + Math.sin(k * 1.7) * 16 * s, (48 + (k % 2) * 26) * s, (26 + (k % 3) * 8) * s, GR.clouds, null);
    g.globalAlpha = 1;
  }
}

function ground(g, GR, col = '#6e9a4f', y = GY) {
  g.fillStyle = dark(col, GR.ground); g.fillRect(0, y, WW, HH - y + 10);
  g.strokeStyle = dark(col, GR.ground * 0.72); g.lineWidth = 7; g.beginPath(); g.moveTo(0, y); g.lineTo(WW, y); g.stroke();
  const r = rng(9);
  for (let i = 0; i < 130; i++) { const x = r() * WW, yy = y + 12 + r() * (HH - y); g.strokeStyle = dark(col, GR.ground * 0.8); g.lineWidth = 2 + r() * 3; g.beginPath(); g.moveTo(x, yy); g.lineTo(x + 6, yy - 9 - r() * 8); g.stroke(); }
}
function hills(g, GR, baseCol = '#5b8b57', y = GY - 90, seed = 5) {
  const r = rng(seed);
  for (let layer = 0; layer < 3; layer++) {
    const col = dark(baseCol, GR.ground * (0.62 + layer * 0.16));
    const pts = [[0, HH]];
    const yy = y - layer * 150;
    for (let x = 0; x <= WW + 100; x += 100) pts.push([x, yy + Math.sin(x * 0.004 + layer * 2) * 70 + (r() - 0.5) * 36]);
    pts.push([WW, HH]); poly(g, pts, col, null);
  }
}
function tree(g, x, y, s = 1, col = '#3e6b39') {
  g.fillStyle = dark('#7a4a28', 0.9); rr(g, x - 11 * s, y - 190 * s, 22 * s, 195 * s, 6 * s); g.fill();
  for (let k = 0; k < 5; k++) ell(g, x + (k - 2) * 28 * s, y - (200 + (k % 2) * 46) * s, 62 * s, 72 * s, dark(col, 0.85 + k * 0.04), INK, 4 * s);
}
function house(g, x, y, s = 1, wall = '#e8dcc0', roof = '#a94638') {
  poly(g, [[x - 105 * s, y], [x + 105 * s, y], [x + 105 * s, y - 170 * s], [x - 105 * s, y - 170 * s]], dark(wall, 0.95), INK, 6 * s);
  poly(g, [[x - 125 * s, y - 165 * s], [x + 125 * s, y - 165 * s], [x, y - 250 * s]], dark(roof, 0.95), INK, 6 * s);
  rr(g, x - 24 * s, y - 105 * s, 48 * s, 105 * s, 4 * s); g.fillStyle = '#5b3d22'; g.fill(); g.lineWidth = 4 * s; g.strokeStyle = INK; g.stroke();
  for (const q of [-1, 1]) { rr(g, x + q * 64 * s - 18 * s, y - 145 * s, 36 * s, 40 * s, 5 * s); g.fillStyle = '#ffe9a8'; g.fill(); g.stroke(); }
}
function water(g, GR, y = GY + 120) {
  const grad = g.createLinearGradient(0, y, 0, HH);
  grad.addColorStop(0, dark('#4e9bc0', GR.ground)); grad.addColorStop(1, dark('#1e4f77', GR.ground));
  g.fillStyle = grad; g.fillRect(0, y, WW, HH - y);
  for (let i = 0; i < 26; i++) { const yy = y + 18 + i * 16; g.strokeStyle = '#ffffff33'; g.lineWidth = 3; g.beginPath(); for (let x = 0; x < WW; x += 40) g.lineTo(x, yy + Math.sin(x * 0.01 + i) * 5); g.stroke(); }
}

// ---------- scenes ----------
const SCENES = {
  field(g, GR, cam, f) { skyLayer(g, GR, cam, f); hills(g, GR, '#669653', GY - 70, 5); ground(g, GR, '#7aa651'); const r = rng(12); for (let i = 0; i < 22; i++) { const x = r() * WW; tree(g, x, GY + 20, 0.5 + r() * 0.6); } },
  forest(g, GR, cam, f) { skyLayer(g, GR, cam, f, 400, 200); hills(g, GR, '#437049', GY - 130, 8); ground(g, GR, '#5c7c3e'); const r = rng(21); for (let i = 0; i < 26; i++) { const x = ((r() * WW - cam.x * 0.25) % WW + WW) % WW; tree(g, x, GY + 30 + r() * 30, 0.8 + r() * 1.1, '#2f5c35'); } },
  town(g, GR, cam, f) { skyLayer(g, GR, cam, f); hills(g, GR, '#80926b', GY - 60, 3); ground(g, GR, '#a9a08a'); const r = rng(4); for (let i = 0; i < 12; i++) house(g, 120 + i * 205, GY + 40 + r() * 20, 0.75 + r() * 0.5, ['#e8dcc0', '#d7b98f', '#cdd6df'][i % 3], ['#a94638', '#6b5a8c', '#4f7a63'][i % 3]); },
  sea(g, GR, cam, f) { skyLayer(g, GR, cam, f, 1650, 240); water(g, GR, GY - 100); hills(g, GR, '#6d8f6a', GY - 110, 11); const r = rng(33); for (let i = 0; i < 5; i++) { const x = 200 + i * 480 + Math.sin(f * 0.02 + i) * 4; ell(g, x, GY - 150, 150, 26, '#e8dfc8', INK, 4); } },
  desert(g, GR, cam, f) { skyLayer(g, GR, cam, f, 1800, 220); const r = rng(6); for (let layer = 0; layer < 3; layer++) { const pts = [[0, HH]]; for (let x = 0; x <= WW; x += 80) pts.push([x, GY - 140 + layer * 130 + Math.sin(x * 0.006 + layer) * 55]); pts.push([WW, HH]); poly(g, pts, dark(['#d9b477', '#c99a5e', '#b9854e'][layer], GR.ground), null); } const r2 = rng(2); for (let i = 0; i < 9; i++) { const x = r2() * WW; g.fillStyle = dark('#6c8f45', GR.ground); ell(g, x, GY + 120 + r2() * 90, 50, 24, dark('#6c8f45', GR.ground), null); } },
  room(g, GR, cam, f) { g.fillStyle = dark('#d8cbb2', GR.ground); g.fillRect(0, 0, WW, HH); poly(g, [[0, GY - 200], [WW, GY - 200], [WW, HH], [0, HH]], dark('#9c6b46', GR.ground), null); const r = rng(15); for (let i = 0; i < 14; i++) { const x = i * 180; g.strokeStyle = '#7a5233'; g.lineWidth = 4; g.beginPath(); g.moveTo(x, GY - 200); g.lineTo(x, HH); g.stroke(); } rr(g, 220, 180, 520, 420, 12); g.fillStyle = dark(GR.sky[0], 0.9); g.fill(); g.lineWidth = 12; g.strokeStyle = '#6b4a32'; g.stroke(); g.beginPath(); g.moveTo(480, 180); g.lineTo(480, 600); g.moveTo(220, 390); g.lineTo(740, 390); g.stroke();
  // swaying lamp: keeps the room shot alive (no frozen frames in QA)
  const sw = Math.sin(f * 0.06) * 9; g.strokeStyle = '#5b3d22'; g.lineWidth = 5;
  g.beginPath(); g.moveTo(1200, 0); g.lineTo(1200 + sw, 250); g.stroke();
  g.fillStyle = '#ffe9a8'; g.beginPath(); g.ellipse(1200 + sw, 280, 60, 36, 0, 0, Math.PI * 2); g.fill();
  g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.ellipse(1200 + sw, 280, 60, 36, 0, 0, Math.PI * 2); g.stroke(); },
  bridge(g, GR, cam, f) { skyLayer(g, GR, cam, f, 1760, 230); hills(g, GR, '#5f7d5a', GY - 120, 7); water(g, GR, GY + 130); g.fillStyle = dark('#7a5436', GR.ground); g.fillRect(0, GY - 20, WW, 70); for (let x = 0; x < WW; x += 180) { g.fillStyle = dark('#5b3d22', GR.ground); g.fillRect(x, GY - 110, 26, 120); } },
  sky(g, GR, cam, f) { skyLayer(g, GR, cam, f, 1500, 300); ground(g, GR, '#88a860', GY + 300); },
};

export const sceneNames = Object.keys(SCENES);
export function paintScene(name, g, GR, cam, f) { (SCENES[name] || SCENES.field)(g, GR, cam, f); }

// Screen-space grade overlay + vignette (called after the camera transform is reset).
export function grade(g, GR, flash = 0, W = 1080, H = 1920) {
  if (GR.tint && GR.tint !== '#ffffff00') { g.fillStyle = GR.tint; g.fillRect(0, 0, W, H); }
  const v = g.createRadialGradient(W / 2, H / 2, H * 0.28, W / 2, H / 2, H * 0.75);
  v.addColorStop(0, '#00000000'); v.addColorStop(1, '#0a051855');
  g.fillStyle = v; g.fillRect(0, 0, W, H);
  if (flash > 0) { g.fillStyle = `rgba(255,255,255,${clamp(flash)})`; g.fillRect(0, 0, W, H); }
}

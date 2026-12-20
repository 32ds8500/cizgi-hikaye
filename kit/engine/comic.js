// 2D comic-story engine: storyboard + background scenes + Pen-drawn cast + camera + grade.
// Pure function of frame f. Exposes window.renderFrame(f) / window.ready for tools/render.mjs.
import * as T from './toon.js';
import * as SC from './scenes.js';
import { EXTRA_OUTFITS, drawCastExtras } from './cast_ext.js';
Object.assign(T.OUTFITS, EXTRA_OUTFITS);
const OUTFIT_SMALL = { cocuk: 1 };
const EXPRS = new Set(['neutral', 'stern', 'grin', 'laugh', 'whistle', 'nervous', 'shock', 'relief', 'dazed', 'pained', 'smile', 'lick', 'snore', 'stubborn', 'squint']);

const W = 1080, H = 1920;
const canvas = document.getElementById('c');
canvas.width = W; canvas.height = H;
const g = canvas.getContext('2d');
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const _act = mk(600, 1000), ag = _act.getContext('2d');

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const ramp = (f, a, b) => b > a ? clamp((f - a) / (b - a)) : 1;

// ---------- demo storyboard (used when storyboard.json is absent) ----------
const DEMO = {
  fps: 30, total: 180,
  shots: [
    { id: 'hook', a: 0, b: 45, scene: 'field', grade: 'day', camera: { x: 1200, y: 675, zoom: 1 }, text: 'Bir adamın şapkası rüzgârla uçtu.', actors: [{ outfit: 'adam', x: 1080, y: 930, h: 560, expr: 'surprised', L: 'up', R: 'hang', anim: 'idle' }] },
    { id: 'chase', a: 46, b: 95, scene: 'town', grade: 'day2', camera: { x: 1250, y: 660, zoom: 1.05 }, text: 'Arkasından koştu.', actors: [{ outfit: 'adam2', x: 1050, y: 940, h: 540, expr: 'determined', anim: 'walk', walk: { from: 900, to: 1400, a: 46, b: 95 } }] },
    { id: 'find', a: 96, b: 140, scene: 'forest', grade: 'golden', camera: { x: 1180, y: 690, zoom: 1.15 }, text: 'Şapkayı bir ağaçta buldu.', actors: [{ outfit: 'kadin', x: 1120, y: 940, h: 540, expr: 'happy', anim: 'idle', L: 'point' }] },
    { id: 'twist', a: 141, b: 179, scene: 'bridge', grade: 'dusk', camera: { x: 1200, y: 675, zoom: 1 }, text: 'Ama şapka başka birinin başındaydı.', flash: 141, actors: [{ outfit: 'dede', x: 1080, y: 930, h: 560, expr: 'stubborn', anim: 'idle' }, { outfit: 'adam', x: 1320, y: 930, h: 540, expr: 'surprised', anim: 'idle' }] },
  ],
};

let ST = DEMO;
try {
  const res = await fetch('storyboard.json', { cache: 'no-store' });
  if (res.ok) ST = await res.json();
} catch (e) { /* demo fallback */ }
const SHOTS = ST.shots || DEMO.shots;
const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// ---------- cast ----------
function drawActor(A, f) {
  ag.clearRect(0, 0, 600, 1000);
  const seed = A.seed ?? 3;
  const anim = A.anim || 'idle';
  const t = f - (A.a ?? 0);
  // bob is a FRACTION of the head height (HH), not pixels
  let bob = Math.sin(f * 0.075 + seed * 2.1) * 0.012;
  let xShift = 0, step = 0, expr = EXPRS.has(A.expr) ? A.expr : 'neutral';
  if (anim === 'walk' && A.walk) {
    const k = ramp(f, A.walk.a, A.walk.b);
    A._x = lerp(A.walk.from, A.walk.to, k);
    step = f / 9; bob = Math.abs(Math.sin(f * 0.32)) * 0.03;
  }
  if (anim === 'shake') xShift = Math.sin(f * 0.85) * (A.amount ?? 8);
  if (anim === 'jump') bob -= Math.sin(Math.PI * clamp(t / (A.dur ?? 30))) * (A.jump ?? 0.45);
  if (anim === 'fall') bob += smooth(t / (A.dur ?? 30)) * (A.fall ?? 1.2);
  const blink = ((f + seed * 17) % 107) < 3 ? 1 : 0;
  const opts = {
    expr, blink, look: A.look || 0, facing: A.facing || 0, seed,
    L: A.L || 'hang', R: A.R || 'hang', tilt: A.tilt || 0,
    headTilt: (A.headTilt || 0) + Math.sin(f * 0.05 + seed) * 1.2,
    bob, step, light: A.light ?? -2.1, nohelmet: !!A.nohelmet, web: !!A.web,
  };
  const p = new T.Pen(ag);
  T.romanFront(p, A.outfit || 'civA', opts);
  drawCastExtras(p, A, opts);
  const small = (OUTFIT_SMALL[A.outfit] ? 0.78 : 1);
  return { xShift, x: A._x ?? A.x, y: A.y, h: (A.h || 540) * small };
}

// ---------- render ----------
function renderFrame(f) {
  const S = shotAt(f);
  const GR = SC.GRADES[S.grade || 'day'] || SC.GRADES.day;
  const C = S.camera || { x: 1200, y: 675, zoom: 1 };
  // gentle creeping camera on every hold
  const cx = C.x + Math.sin(f * 0.012) * (C.creep ?? 9);
  const cy = C.y + Math.cos(f * 0.009) * (C.creepY ?? 5);
  const zoom = C.zoom || 1;
  const vh = SC.HH / zoom, vw = vh * (W / H);
  const scale = W / vw;

  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = GR.sky[0]; g.fillRect(0, 0, W, H);
  g.setTransform(scale, 0, 0, scale, W / 2 - cx * scale, H / 2 - cy * scale);
  SC.paintScene(S.scene || 'field', g, GR, { x: cx, y: cy }, f);

  const acts = (S.actors || []).map((A) => drawActor(A, f));
  // depth sort: smaller (farther) first
  acts.sort((a, b) => b.h - a.h);
  for (const a of acts) {
    const w = a.h * 0.6;
    g.drawImage(_act, a.x + a.xShift - w / 2, a.y - a.h, w, a.h);
  }
  // foreground effects
  if (S.fx === 'leaves') {
    const r = (i) => ((i * 9301 + 49297) % 233280) / 233280;
    for (let i = 0; i < 14; i++) {
      const x = 850 + r(i) * 700, y = (r(i + 50) * SC.HH + f * (3 + r(i) * 4)) % SC.HH;
      g.save(); g.translate(x, y); g.rotate(f * 0.03 + i); g.scale(0.12, 0.12);
      T.fxLeaf(new T.Pen(g), i % 2 ? '#c47b32' : '#a86128'); g.restore();
    }
  }
  if (S.fx === 'dust') for (let i = 0; i < 5; i++) {
    g.save(); g.translate(1050 + i * 90, 930); g.scale(0.18, 0.18);
    T.fxDust(new T.Pen(g), ((f * 0.02 + i / 5) % 1), '#e8dcc4'); g.restore();
  }

  g.setTransform(1, 0, 0, 1, 0, 0);
  const flash = S.flash ? Math.max(0, 1 - (f - S.a) / 6) * 0.9 : 0;
  SC.grade(g, GR, flash, W, H);
}

window.renderFrame = renderFrame;
window.setStory = (st) => { ST = st; SHOTS.length = 0; SHOTS.push(...(st.shots || [])); };
window.story = ST;
window.ready = true;

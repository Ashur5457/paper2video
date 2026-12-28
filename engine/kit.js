// Drawing kit. Canvas 1920 x 1080. Drawing area of a scene: x 110-1810, y 200-900. Captions sit below y 945.
const C = V.palette, S = {};
let T = 0, DRAWN = new Set();
const cl = x => Math.max(0, Math.min(1, x)), ease = x => 1 - (1 - cl(x)) ** 3;
const L = (zh, en) => LANG == 'zh' ? zh : en;
const plain = s => String(s).replace(/<[^>]*>/g, '');
const ruler = document.createElement('canvas').getContext('2d');
const width = (s, size, w = 500) => (ruler.font = `${w} ${size}px P2V`, ruler.measureText(plain(s)).width);

// ---- basic shapes. o: {c colour, w weight, a anchor, o opacity, fit max width, free: axis tick, not a claim}
function tx(x, y, s, size = 40, o = {}) {
  if (!o.free) DRAWN.add(plain(s));
  if (o.fit) size = Math.min(size, size * o.fit / width(s, size, o.w));
  return `<text x="${x}" y="${y}" font-size="${size}" fill="${o.c || C.ink}" font-weight="${o.w || 500}" text-anchor="${o.a || 'start'}" opacity="${o.o ?? 1}">${s}</text>`;
}
const mid = (x, y, s, size, o = {}) => tx(x, y, s, size, {a: 'middle', ...o});
const rc = (x, y, w, h, f, o = {}) => `<rect x="${x}" y="${y}" width="${Math.max(0, w)}" height="${Math.max(0, h)}" rx="${o.r || 0}" fill="${f}" stroke="${o.s || 'none'}" stroke-width="${o.sw || 0}" opacity="${o.o ?? 1}"/>`;
const ci = (x, y, r, f, o = {}) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" stroke="${o.s || 'none'}" stroke-width="${o.sw || 0}" opacity="${o.o ?? 1}"/>`;
const path = (d, o = {}) => `<path d="${d}" fill="${o.f || 'none'}" stroke="${o.s || 'none'}" stroke-width="${o.sw || 0}" stroke-linejoin="round" stroke-linecap="round" opacity="${o.o ?? 1}"/>`;
const g = (o, s, tr = '') => o <= 0 ? '' : `<g opacity="${o}" transform="${tr}">${s}</g>`;
const panel = (x = 110, y = 210, w = 1700, h = 680) => rc(x, y, w, h, C.panel);
const mix = (a, b, k) => `color-mix(in srgb,${b} ${100 * cl(k)}%,${a})`;
const img = (file, x, y, w, h, o = 1) => `<image href="${JOB}img/${file}" x="${x}" y="${y}" width="${w}" height="${h}" opacity="${o}" preserveAspectRatio="xMidYMid meet"/>`;

// formula with the numbers lowered: chem('Na0.67MnO2'). Works inside tx() and mid().
const chem = s => s.replace(/(\d+(?:\.\d+)?)/g, '<tspan dy=".22em" font-size="72%">$1</tspan><tspan dy="-.16em">\u200b</tspan>');
const credit = (s, y = 925) => tx(110, y, s, 26, {c: C.muted, free: 1});

// ---- lab objects
const vial = (x, y, f, k = 1, level = .55) => g(1, rc(-38, -60, 76, 130, '#fff', {r: 14, s: C.ink, sw: 4}) + path(`M-34 ${66 - 120 * level}H34V56Q34 66 24 66H-24Q-34 66 -34 56Z`, {f}) + rc(-30, -84, 60, 26, C.ink, {r: 5}), `translate(${x} ${y}) scale(${k})`);
const beaker = (x, y, f, level, name, sub) => path(`M${x - 62} ${y - 90}H${x + 62}V${y + 80}Q${x + 62} ${y + 95} ${x + 47} ${y + 95}H${x - 47}Q${x - 62} ${y + 95} ${x - 62} ${y + 80}Z`, {f: '#fff', s: C.ink, sw: 5}) + rc(x - 54, y + 86 - 150 * level, 108, 150 * level, f, {r: 6}) + mid(x, y + 150, name, 40, {w: 700, fit: 190}) + mid(x, y + 202, sub, 36, {c: C.muted});
const plate = (x, y, z, n, f, k = 1) => { let s = rc(x, y, z, z, '#fff', {r: 14, s: C.ink, sw: 4}), d = z / 8.6; for (let i = 0; i < 64; i++) { const a = x + d * (.8 + i % 8), b = y + d * (.8 + (i >> 3)); s += ci(a, b, d * .36, '#e6eaed', {s: C.line, sw: 2}) + (i < n ? ci(a, b, d * .32 * k, typeof f == 'function' ? f(i) : f) : ''); } return s; };
const powder = (x, y, k, f) => path(`M${x - 14 * k} ${y}L${x} ${y - 18 * k}L${x + 15 * k} ${y}Z`, {f});
const drop = (x, y, k, f) => g(1, path('M0 -20C10 -4 14 4 14 10A14 14 0 0 1 -14 10C-14 4 -10 -4 0 -20Z', {f}), `translate(${x} ${y}) scale(${k})`);
const flame = (x, y, k) => g(1, path('M0 0C-26 -8 -26 -36 -8 -52C-8 -38 2 -40 0 -66C22 -46 32 -14 0 0Z', {f: C.warn}), `translate(${x} ${y}) scale(${k * (1 + .05 * Math.sin(T * 9 + x))})`);
const arrow = (x, y, len = 90) => path(`M${x} ${y}h${len}m-26 -24l26 24l-26 24`, {s: C.muted, sw: 9});

// ---- charts
// box {x, y, w, h}, ranges [min, max]; returns {X, Y, frame}
function axes(b, xr, yr, xt, yt, o = {}) {
  const X = v => b.x + (v - xr[0]) / (xr[1] - xr[0]) * b.w, Y = v => b.y + b.h - (v - yr[0]) / (yr[1] - yr[0]) * b.h;
  const frame = yt.map(v => path(`M${b.x} ${Y(v)}h${b.w}`, {s: C.line, sw: 2}) + tx(b.x - 18, Y(v) + 11, v + (o.yu || ''), 30, {a: 'end', c: C.muted, free: 1})).join('') + xt.map(v => mid(X(v), b.y + b.h + 46, v + (o.xu || ''), 30, {c: C.muted, free: 1})).join('');
  return {X, Y, frame};
}
// polyline through data points, drawn up to fraction k of the x range
function curve(ax, pts, k, colour, sw = 11) {
  const end = pts[0][0] + cl(k) * (pts.at(-1)[0] - pts[0][0]), at = ([x, y]) => `${ax.X(x).toFixed(1)} ${ax.Y(y).toFixed(1)}`;
  let d = 'M' + at(pts[0]);
  for (let i = 1; i < pts.length; i++) {
    const [a, b] = [pts[i - 1], pts[i]];
    if (end >= b[0]) { d += 'L' + at(b); continue; }
    if (end > a[0]) d += 'L' + at([end, a[1] + (b[1] - a[1]) * (end - a[0]) / (b[0] - a[0])]);
    break;
  }
  return path(d, {s: colour, sw});
}
// rows [[name, value, colour, label]]
const bars = (x, y, w, rows, max, k, h = 46, gap = 32) => rows.map(([n, v, c, lab], i) => { const q = ease(k * rows.length - i * .7), yy = y + i * (h + gap); return tx(x - 28, yy + h * .75, n, 38, {a: 'end', w: 600}) + rc(x, yy, w, h, C.bg) + rc(x, yy, w * v / max * q, h, c) + tx(x + w + 24, yy + h * .75, lab, 40, {w: 700, o: q}); }).join('');
// numbered or ticked rows that appear one by one. show(i) -> 0..1
const steps = (x, y, w, rows, show, o = {}) => rows.map((r, i) => g(show(i), rc(x, y + i * (o.pitch || 130), w, (o.pitch || 130) - 18, C.panel) + ci(x + 64, y + i * (o.pitch || 130) + ((o.pitch || 130) - 18) / 2, 34, C.accent) + mid(x + 64, y + i * (o.pitch || 130) + ((o.pitch || 130) - 18) / 2 + 15, i + 1, 42, {c: C.panel, w: 800, free: 1}) + tx(x + 130, y + i * (o.pitch || 130) + ((o.pitch || 130) - 18) / 2 + 16, r, 46, {w: 700, fit: w - 170}), `translate(${(1 - show(i)) * 40} 0)`)).join('');

// ---- timeline
const thinking = id => { const d = byScene[id].def.think || 0, l = byScene[id].lines.at(-1); return d ? cl((T - l.end) / d) : 0; };  // 0..1 through the quiet seconds after a question
const byScene = Object.fromEntries(CUES.scenes.map(s => [s.id, {...s, def: V.scenes.find(d => d.id == s.id), lines: CUES.lines.filter(l => l.scene == s.id)}]));
const caps = V.scenes.flatMap(s => s.lines.map(l => l[LANG].cap));
function clock(lines) {
  const at = (i, d, delay) => (T - lines[i].start - delay) / d;
  return {
    p: (i, d = .6, delay = 0) => ease(at(i, d, delay)),       // eased 0..1, starts `delay` s after line i starts
    lin: (i, d, delay = 0) => cl(at(i, d, delay)),            // same, constant speed
    part: (i, f, d = .5) => ease((T - lines[i].start - f * (lines[i].end - lines[i].start)) / d), // starts at fraction f of line i
    during: (i, d = .5) => ease(at(i, d, 0)) * (lines[i + 1] ? 1 - ease(at(i + 1, d, 0)) : 1),     // visible only while line i is spoken
  };
}
function caption(s) {
  const size = Math.min(46, 46 * 1720 / width(s, 46));
  if (size >= 36) return mid(960, 1031, s, size, {c: C.panel, free: 1});
  const cut = [...s.matchAll(/[ ，。；：、]/g)].map(m => m.index + 1).sort((a, b) => Math.abs(a - s.length / 2) - Math.abs(b - s.length / 2))[0];
  return mid(960, 1003, s.slice(0, cut).trim(), 38, {c: C.panel, free: 1}) + mid(960, 1053, s.slice(cut).trim(), 38, {c: C.panel, free: 1});
}
let last = '';
function draw(t) {
  T = t; DRAWN = new Set();
  const cue = CUES.scenes.filter(s => t >= s.start).at(-1), sc = byScene[cue.id], first = cue.id == CUES.scenes[0].id;
  if (typeof VIEWS != 'undefined') FADE = first ? 1 : cl((t - cue.start) / .35);
  const n = V.scenes.filter(s => s.step).findIndex(s => s.id == cue.id) + 1;
  const head = (n ? rc(110, 82, 96, 74, C.ink) + mid(158, 136, n, 46, {w: 800, c: C.panel, free: 1}) : '') + tx(n ? 236 : 110, 140, sc.def.title[LANG], 62, {w: 800, fit: n ? 1570 : 1700});
  let s = rc(0, 0, 1920, 1080, C.bg) + g(first ? 1 : cl((t - cue.start) / .35), head + S[cue.id](clock(sc.lines)));
  s += rc(0, 945, 1920, 135, C.ink) + rc(0, 939, 1920 * t / CUES.end, 6, C.accent);
  const i = CUES.lines.findIndex((l, j) => t >= l.start - .1 && t < Math.min(l.end + .5, (CUES.lines[j + 1]?.start ?? 1e9) - .1));
  return s + (i >= 0 ? caption(caps[i]) : '');
}
function render(t) {
  const views = () => typeof VIEWS == 'undefined' ? [] : Object.values(VIEWS);  // space.js is loaded only for jobs with 3D
  const before = views().some(w => w.seen);
  views().forEach(w => w.seen = false);
  const s = draw(t), changed = s != last;
  if (changed) document.getElementById('s').innerHTML = last = s;
  views().forEach(w => w.gl.domElement.style.display = w.seen ? '' : 'none');
  return changed || before || views().some(w => w.seen);
}
async function ready() {
  await Promise.all([400, 500, 600, 700, 800].map(w => document.fonts.load(`${w} 40px P2V`, '中A')));
  await Promise.all([...new Set((Object.values(S).join('').match(/img\('([^']+)'/g) || []).map(m => m.slice(5, -1)))].map(f => { const i = new Image(); i.src = JOB + 'img/' + f; return i.decode(); }));
  const lost = V.scenes.filter(s => !S[s.id]).map(s => s.id);
  if (lost.length) throw Error('no drawing for scene ' + lost);
}
function audit(t) {
  render(t);
  const seen = e => { let o = 1; for (; e.tagName != 'svg'; e = e.parentNode) o *= +(e.getAttribute('opacity') ?? 1); return o; };
  const all = [...document.querySelectorAll('rect,text')];
  const cards = all.map((e, z) => ({e, z})).filter(({e}) => e.tagName == 'rect' && seen(e) > .4).map(({e, z}) => ({z, r: e.getBoundingClientRect()})).filter(({r}) => r.width > 90 && r.height > 50 && r.width < 1900);
  const box = all.filter(e => e.tagName == 'text' && seen(e) > .4 && e.textContent.trim()).map(e => { const r = e.getBoundingClientRect(), h = r.height; return {n: all.indexOf(e), s: e.textContent, l: r.left, r: r.right, t: r.top + h * .25, b: r.bottom - h * .22, z: +e.getAttribute('font-size')}; });
  const bad = [];
  box.forEach((a, i) => {
    if (a.l < 20 || a.r > 1900 || a.t < 0 || a.b > 1080) bad.push(`"${a.s}" leaves the frame`);
    if (a.z < 26) bad.push(`"${a.s}" is too small (${a.z.toFixed(0)} px, needs 26)`);
    if (a.b > 945 && a.t < 945) bad.push(`"${a.s}" touches the caption bar`);
    const x = (a.l + a.r) / 2, y = (a.t + a.b) / 2;
    const on = cards.filter(({z, r}) => z < a.n && x > r.left && x < r.right && y > r.top && y < r.bottom).at(-1)?.r;  // the card drawn last under the middle of the text
    if (on && (a.l < on.left - 3 || a.r > on.right + 3 || a.t < on.top - 3 || a.b > on.bottom + 3)) bad.push(`"${a.s}" runs past the card it stands on`);
    box.slice(i + 1).forEach(b => { const w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.t, b.t); if (w > 3 && h > 3) bad.push(`"${a.s}" overlaps "${b.s}"`); });
  });
  return [CUES.scenes.filter(s => t >= s.start).at(-1).id, [...DRAWN], bad];
}

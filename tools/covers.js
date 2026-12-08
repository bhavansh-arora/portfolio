// Renders a unique illustrated cover for every blog article (1200x750 + 640 wide).
// Usage: serve ./public on :8080, run build.py first (writes tools/.og-blog.json), then:
//   node tools/covers.js [--all] [slug ...]
// Then: python3 tools/covers_webp.py  (converts the PNGs to WebP)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const W = 1200, H = 750;
const posts = JSON.parse(fs.readFileSync(path.join(__dirname, '.og-blog.json'), 'utf8'));
const outDir = path.join(__dirname, '.covers');
fs.mkdirSync(outDir, { recursive: true });

// ---------------------------------------------------------------- helpers
function hash(s) { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const f = (n) => Math.round(n * 10) / 10;

function ctx(a) {
  const r = rng(hash(a.slug));
  const side = r() < 0.5;            // mirror the main composition
  const X = (x, w = 0) => side ? x : W - x - w;
  const R = (lo, hi) => lo + (hi - lo) * r();
  const I = (lo, hi) => Math.floor(R(lo, hi + 1));
  return { a, r, R, I, X, side, hue: a.hue, label: esc(cap(a.kw)).replace(/\bAi\b/g, 'AI').replace(/\bSeo\b/g, 'SEO').replace(/\bseo\b/g, 'SEO').replace(/\bEv\b/g, 'EV').replace(/\bB2b\b/g, 'B2B') };
}

const glass = (x, y, w, h, rad = 20, o = 1, stroke = 'rgba(255,236,214,.16)', extra = '') =>
  `<g filter="url(#drop)" opacity="${o}" ${extra}><rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" rx="${rad}" fill="url(#glass)" stroke="${stroke}" stroke-width="1.2"/>` +
  `<rect x="${f(x + 1)}" y="${f(y + 1)}" width="${f(w - 2)}" height="${f(Math.min(h * 0.45, 90))}" rx="${rad}" fill="url(#sheen)"/></g>`;
const bar = (x, y, w, h = 10, fill = 'rgba(255,236,214,.16)') => `<rect x="${f(x)}" y="${f(y)}" width="${f(Math.max(w, 4))}" height="${h}" rx="${h / 2}" fill="${fill}"/>`;
const txt = (x, y, s, size = 22, fill = '#f6f1ea', weight = 500, family = 'Geist', extra = '') =>
  `<text x="${f(x)}" y="${f(y)}" font-family="${family}, sans-serif" font-size="${size}" font-weight="${weight}" fill="${fill}" ${extra}>${s}</text>`;
const serif = (x, y, s, size, fill = '#f6f1ea', extra = '') => `<text x="${f(x)}" y="${f(y)}" font-family="Instrument Serif, serif" font-size="${size}" fill="${fill}" ${extra}>${s}</text>`;
const check = (x, y, s = 1) => `<path d="M${x - 7 * s} ${y}l${5 * s} ${5 * s} ${10 * s}-${11 * s}" fill="none" stroke="#1a1410" stroke-width="${3 * s}" stroke-linecap="round" stroke-linejoin="round"/>`;
const stars = (x, y, n = 5, size = 22, fill = 'url(#ember)') => Array.from({ length: n }, (_, i) => {
  const cx = x + i * (size * 1.25), cy = y, p = [];
  for (let k = 0; k < 10; k++) { const ang = Math.PI / 5 * k - Math.PI / 2, rad = k % 2 ? size * 0.22 : size * 0.5; p.push(f(cx + Math.cos(ang) * rad) + ',' + f(cy + Math.sin(ang) * rad)); }
  return `<polygon points="${p.join(' ')}" fill="${fill}"/>`;
}).join('');
const lines = (x, y, w, n, R, gap = 22, o = 0.14) => Array.from({ length: n }, (_, i) => bar(x, y + i * gap, w * (i === n - 1 ? R(0.35, 0.6) : R(0.75, 1)), 9, `rgba(255,236,214,${o})`)).join('');
const chrome = (x, y, w) => `<circle cx="${x + 22}" cy="${y + 22}" r="6" fill="#ff6159"/><circle cx="${x + 42}" cy="${y + 22}" r="6" fill="#ffbd2e"/><circle cx="${x + 62}" cy="${y + 22}" r="6" fill="#28c941"/><line x1="${x}" y1="${y + 44}" x2="${x + w}" y2="${y + 44}" stroke="rgba(255,236,214,.1)"/>`;
const photo = (x, y, w, h, c, id) => {   // tiny landscape "photo"
  const sky = [['#2a1a3a', '#f29228'], ['#13263a', '#ffb565'], ['#3a1a14', '#ffd29a'], ['#1d2a22', '#e8c27a']][c % 4];
  return `<defs><linearGradient id="ph${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky[0]}"/><stop offset="1" stop-color="${sky[1]}"/></linearGradient><clipPath id="pc${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10"/></clipPath></defs>
  <g clip-path="url(#pc${id})"><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#ph${id})"/><circle cx="${x + w * 0.68}" cy="${y + h * 0.55}" r="${h * 0.16}" fill="#fff3dc" opacity=".9"/>
  <path d="M${x} ${y + h * 0.78} Q${x + w * 0.25} ${y + h * 0.5} ${x + w * 0.5} ${y + h * 0.72} T${x + w} ${y + h * 0.62} V${y + h} H${x}Z" fill="#0b0a09" opacity=".85"/>
  <path d="M${x} ${y + h * 0.9} Q${x + w * 0.4} ${y + h * 0.7} ${x + w} ${y + h * 0.86} V${y + h} H${x}Z" fill="#000" opacity=".6"/></g>`;
};

// ---------------------------------------------------------------- scenes
const S = {};

S.search = (c) => {
  const { X, R, label } = c, bx = X(170, 760);
  let s = glass(bx, 150, 760, 88, 44, 1, 'rgba(242,146,40,.45)');
  const gx = bx + 50, gy = 194, cols = ['#4285f4', '#34a853', '#fbbc05', '#ea4335'];
  cols.forEach((col, i) => { const a0 = i * Math.PI / 2, a1 = a0 + Math.PI / 2 - 0.15; s += `<path d="M${f(gx + 15 * Math.cos(a0))} ${f(gy + 15 * Math.sin(a0))} A15 15 0 0 1 ${f(gx + 15 * Math.cos(a1))} ${f(gy + 15 * Math.sin(a1))}" stroke="${col}" stroke-width="5" fill="none" stroke-linecap="round"/>`; });
  s += txt(bx + 86, 203, label.toLowerCase(), 27, '#f6f1ea', 400) + `<rect x="${bx + 92 + label.length * 13.4}" y="178" width="3" height="32" fill="#f29228"/>`;
  for (let i = 0; i < 3; i++) {
    const y = 268 + i * 118, hl = i === 0;
    s += glass(bx, y, 760, 100, 18, hl ? 1 : 0.75 - i * 0.12, hl ? 'rgba(242,146,40,.55)' : undefined);
    s += `<circle cx="${bx + 40}" cy="${y + 34}" r="12" fill="${hl ? 'url(#ember)' : 'rgba(255,236,214,.2)'}"/>` + bar(bx + 64, y + 22, R(120, 200), 8, 'rgba(255,236,214,.25)');
    s += bar(bx + 28, y + 52, R(380, 560), 13, hl ? 'url(#emberH)' : 'rgba(170,190,255,.35)') + bar(bx + 28, y + 76, R(300, 620), 8, 'rgba(255,236,214,.12)');
  }
  const cx = X(870, 250);
  s += `<g transform="rotate(${f(R(-5, 5))} ${cx + 125} 520)">` + glass(cx, 430, 250, 190, 22);
  let d = `M${cx + 24} 590`; const pts = []; for (let k = 0; k <= 6; k++) { const px = cx + 24 + k * 34, py = 590 - k * R(12, 22) - R(0, 10); pts.push([px, py]); d += ` L${f(px)} ${f(py)}`; }
  s += `<path d="${d} L${cx + 228} 604 L${cx + 24} 604Z" fill="url(#areaE)"/><path d="${d}" stroke="#ffb565" stroke-width="3" fill="none" stroke-linejoin="round"/><circle cx="${f(pts[6][0])}" cy="${f(pts[6][1])}" r="7" fill="#ffc27a" filter="url(#glow)"/>` + bar(cx + 24, 452, 90, 8, 'rgba(255,236,214,.3)') + '</g>';
  const ax = X(90, 270);
  s += `<g transform="rotate(${f(R(-6, 2))} ${ax} 600)">` + glass(ax, 560, 270, 120, 18, 1, `${c.hue}88`) + txt(ax + 22, 598, '✦ AI overview', 18, c.hue, 600) + lines(ax + 22, 618, 220, 2, R, 22, 0.18) + '</g>';
  return s;
};

S.cost = (c) => {
  const { X, R, I, label } = c, rx = X(150, 380);
  let s = `<g transform="rotate(${f(R(-6, -2))} ${rx + 190} 380)">` + glass(rx, 120, 380, 500, 22) + serif(rx + 34, 186, 'Quote', 44) + txt(rx + 34, 216, label, 15, '#b3aba1', 400);
  for (let i = 0; i < 5; i++) s += bar(rx + 34, 260 + i * 46, R(130, 200), 10, 'rgba(255,236,214,.18)') + bar(rx + 380 - 34 - 70, 260 + i * 46, 70, 10, 'rgba(255,236,214,.3)');
  s += `<line x1="${rx + 34}" y1="${505}" x2="${rx + 346}" y2="505" stroke="rgba(255,236,214,.2)" stroke-dasharray="6 6"/>` + txt(rx + 34, 560, 'Total', 22, '#f6f1ea', 600) + bar(rx + 236, 544, 110, 18, 'url(#emberH)') + '</g>';
  const base = 600, sx = X(600, 470), n = 4;
  for (let k = 0; k < n; k++) {
    const cx = sx + 60 + k * 118, h = 3 + k * I(2, 3) + I(0, 2);
    for (let j = 0; j < h; j++) { const y = base - j * 15; s += `<ellipse cx="${cx}" cy="${y + 8}" rx="56" ry="17" fill="#8a4a12"/><ellipse cx="${cx}" cy="${y}" rx="56" ry="17" fill="url(#coin)" stroke="#ffd29a" stroke-opacity=".5"/>`; }
  }
  const tx = X(820, 200);
  s += `<g transform="rotate(${f(R(8, 16))} ${tx + 100} 200)"><path d="M${tx} 130 h150 l50 70 l-50 70 h-150 a16 16 0 0 1 -16 -16 v-108 a16 16 0 0 1 16 -16z" fill="url(#glass)" stroke="rgba(242,146,40,.6)" stroke-width="1.5" filter="url(#drop)"/><circle cx="${tx + 165}" cy="200" r="10" fill="#0b0a09" stroke="rgba(255,236,214,.3)"/>${serif(tx + 30, 232, '$', 100, 'url(#ember)')}</g>`;
  return s;
};

S.speed = (c) => {
  const { X, R, label } = c, cx = X(600 - 0, 0) * 0 + (c.side ? 560 : 640), cy = 500, rad = 250, pct = R(0.82, 0.95);
  const arc = (p) => { const a = Math.PI + Math.PI * p; return [f(cx + rad * Math.cos(a)), f(cy + rad * Math.sin(a))]; };
  let s = glass(cx - 320, 170, 640, 460, 32, 0.9);
  s += `<path d="M${cx - rad} ${cy} A${rad} ${rad} 0 0 1 ${cx + rad} ${cy}" stroke="rgba(255,236,214,.1)" stroke-width="26" fill="none" stroke-linecap="round"/>`;
  const e = arc(pct); s += `<path d="M${cx - rad} ${cy} A${rad} ${rad} 0 0 1 ${e[0]} ${e[1]}" stroke="url(#emberH)" stroke-width="26" fill="none" stroke-linecap="round" filter="url(#glow)"/>`;
  for (let k = 0; k <= 20; k++) { const a = Math.PI + Math.PI * k / 20, r1 = rad - 34, r2 = rad - (k % 5 ? 46 : 58); s += `<line x1="${f(cx + r1 * Math.cos(a))}" y1="${f(cy + r1 * Math.sin(a))}" x2="${f(cx + r2 * Math.cos(a))}" y2="${f(cy + r2 * Math.sin(a))}" stroke="rgba(255,236,214,${k % 5 ? .18 : .4})" stroke-width="2"/>`; }
  const na = Math.PI + Math.PI * pct; s += `<line x1="${cx}" y1="${cy}" x2="${f(cx + (rad - 70) * Math.cos(na))}" y2="${f(cy + (rad - 70) * Math.sin(na))}" stroke="#ffc27a" stroke-width="6" stroke-linecap="round"/><circle cx="${cx}" cy="${cy}" r="18" fill="url(#ember)"/>`;
  s += serif(cx - 60, cy - 70, 'Fast', 64, '#f6f1ea') + txt(cx - 150, 590, label, 18, '#b3aba1', 400, 'Geist', `textLength="300" lengthAdjust="spacingAndGlyphs"`);
  ['LCP', 'INP', 'CLS'].forEach((m, i) => { const x = X(110, 170) + (c.side ? 0 : 0); const y = 200 + i * 92; s += glass(c.side ? 960 : 70, y, 170, 70, 16) + `<circle cx="${(c.side ? 960 : 70) + 30}" cy="${y + 35}" r="8" fill="#7fcf9a" filter="url(#glow)"/>` + txt((c.side ? 960 : 70) + 50, y + 43, m, 22, '#f6f1ea', 600) + bar((c.side ? 960 : 70) + 110, y + 30, 40, 10, 'rgba(127,207,154,.5)'); });
  return s;
};

S.camera = (c) => {
  const { X, R, I } = c, ax = c.side ? 800 : 400, ay = 360, rad = 210;
  let s = `<circle cx="${ax}" cy="${ay}" r="${rad + 26}" fill="url(#glass)" stroke="rgba(255,236,214,.18)" stroke-width="2" filter="url(#drop)"/><circle cx="${ax}" cy="${ay}" r="${rad}" fill="#0d0b0a" stroke="rgba(242,146,40,.4)" stroke-width="3"/>`;
  const blades = 7, open = R(0.32, 0.5), rot = R(0, 60);
  for (let k = 0; k < blades; k++) {
    const a = (k / blades) * Math.PI * 2 + rot * Math.PI / 180, a2 = a + Math.PI * 2 / blades * 1.25;
    const p1 = [ax + rad * Math.cos(a), ay + rad * Math.sin(a)], p2 = [ax + rad * Math.cos(a2), ay + rad * Math.sin(a2)], p3 = [ax + rad * open * Math.cos(a2 + 0.9), ay + rad * open * Math.sin(a2 + 0.9)];
    s += `<path d="M${f(p1[0])} ${f(p1[1])} A${rad} ${rad} 0 0 1 ${f(p2[0])} ${f(p2[1])} L${f(p3[0])} ${f(p3[1])}Z" fill="${k % 2 ? '#1b1714' : '#221d19'}" stroke="rgba(255,236,214,.12)"/>`;
  }
  s += `<circle cx="${ax}" cy="${ay}" r="${f(rad * open * 0.7)}" fill="url(#lens)"/><circle cx="${ax - rad * open * 0.25}" cy="${ay - rad * open * 0.3}" r="${f(rad * open * 0.16)}" fill="#fff" opacity=".35"/>`;
  const px = c.side ? 110 : 690, base = I(0, 3);
  [[-10, 0], [-2, 1], [7, 2]].forEach(([rot2, k]) => {
    const x = px + k * 70, y = 170 + k * 60;
    s += `<g transform="rotate(${rot2 + R(-3, 3)} ${x + 160} ${y + 140})">` + glass(x, y, 320, 270, 14, 1) + photo(x + 14, y + 14, 292, 200, base + k, c.a.slug.length + k) + bar(x + 18, y + 236, R(120, 200), 9, 'rgba(255,236,214,.25)') + '</g>';
  });
  return s;
};

S.coach = (c) => {
  const { X, R, I, label } = c, ox = c.side ? 120 : 520;
  let s = '';
  for (let k = 0; k < 5; k++) {
    const x = ox + k * 92, top = 600 - (k + 1) * 66, w = 110;
    s += `<path d="M${x} ${top} l${w} 0 l0 ${600 - top} l-${w} 0z" fill="${k === 4 ? 'url(#emberV)' : `rgba(255,236,214,${0.05 + k * 0.025})`}" stroke="rgba(255,236,214,.18)"/>` + `<path d="M${x} ${top} l20 -14 l${w} 0 l-20 14z" fill="rgba(255,236,214,${0.12 + k * 0.04})"/><path d="M${x + w} ${top} l20 -14 l0 ${600 - top} l-20 14z" fill="rgba(0,0,0,.35)"/>`;
  }
  const tx = ox + 4 * 92 + 65, ty = 600 - 5 * 66 - 40;
  s += `<circle cx="${tx}" cy="${ty}" r="34" fill="none" stroke="#f29228" stroke-opacity=".4"/><circle cx="${tx}" cy="${ty}" r="54" fill="none" stroke="#f29228" stroke-opacity=".18"/><circle cx="${tx}" cy="${ty}" r="14" fill="#ffc27a" filter="url(#glow)"/>`;
  const cx = c.side ? 760 : 110;
  s += glass(cx, 130, 330, 360, 22) + txt(cx + 26, 178, label.length > 26 ? label.slice(0, 25) + '…' : label, 17, '#f6f1ea', 600) + txt(cx + 26, 204, 'Pick a time', 14, '#b3aba1', 400);
  const sel = I(5, 18);
  for (let i = 0; i < 20; i++) { const x = cx + 40 + (i % 5) * 62, y = 250 + Math.floor(i / 5) * 52; s += i === sel ? `<circle cx="${x}" cy="${y}" r="20" fill="url(#ember)"/>` + check(x, y, .8) : `<circle cx="${x}" cy="${y}" r="5" fill="rgba(255,236,214,${R(0.12, 0.3)})"/>`; }
  s += `<rect x="${cx + 26}" y="${438}" width="150" height="34" rx="17" fill="rgba(127,207,154,.15)" stroke="rgba(127,207,154,.4)"/>` + txt(cx + 46, 461, 'Booked ✓', 16, '#7fcf9a', 600);
  return s;
};

S.solar = (c) => {
  const { R, I, label } = c, sx = c.side ? 880 : 320, sy = 210;
  let s = '';
  for (let k = 4; k >= 1; k--) s += `<circle cx="${sx}" cy="${sy}" r="${110 + k * 42}" fill="none" stroke="#f29228" stroke-opacity="${0.06 * (5 - k)}" stroke-dasharray="${k % 2 ? '2 10' : 'none'}"/>`;
  s += `<circle cx="${sx}" cy="${sy}" r="110" fill="url(#sun)" filter="url(#glow)"/>`;
  const px = c.side ? 140 : 560, py = 420, cols = 5, rows = 3, cw = 96, ch = 54, sk = 40;
  s += `<g filter="url(#drop)">`;
  for (let rI = 0; rI < rows; rI++) for (let cI = 0; cI < cols; cI++) {
    const x = px + cI * cw + rI * sk, y = py + rI * ch, lit = R(0, 1) > 0.7;
    s += `<path d="M${x} ${y} l${cw - 6} 0 l${sk} ${ch - 6} l-${cw - 6} 0z" fill="${lit ? '#2a3a5a' : '#172033'}" stroke="rgba(160,190,255,.35)"/>`;
    if (lit) s += `<path d="M${x + 10} ${y + 4} l30 0 l14 ${ch - 16} l-30 0z" fill="#fff" opacity=".12"/>`;
  }
  s += `</g><rect x="${px + 40}" y="${py + rows * ch}" width="${cols * cw}" height="10" rx="5" fill="rgba(255,236,214,.08)"/>`;
  const gx = c.side ? 150 : 780;
  s += glass(gx, 120, 300, 200, 20) + txt(gx + 22, 158, label.length > 28 ? label.slice(0, 27) + '…' : label, 16, '#f6f1ea', 600);
  for (let k = 0; k < 9; k++) { const h = 20 + k * R(6, 12); s += `<rect x="${gx + 24 + k * 29}" y="${300 - h}" width="18" height="${f(h)}" rx="4" fill="${k > 6 ? 'url(#emberV)' : 'rgba(255,236,214,.18)'}"/>`; }
  return s;
};

S.local = (c) => {
  const { R, I, label } = c, mx = 150, my = 110, mw = 900, mh = 500;
  let s = glass(mx, my, mw, mh, 30) + `<clipPath id="mapc"><rect x="${mx}" y="${my}" width="${mw}" height="${mh}" rx="30"/></clipPath><g clip-path="url(#mapc)">`;
  s += `<path d="M${mx} ${my + R(250, 380)} C${mx + 300} ${my + R(150, 300)} ${mx + 600} ${my + R(300, 450)} ${mx + mw} ${my + R(200, 320)}" stroke="rgba(110,160,220,.28)" stroke-width="28" fill="none"/>`;
  for (let k = 0; k < 3; k++) s += `<ellipse cx="${f(mx + R(80, mw - 80))}" cy="${f(my + R(80, mh - 80))}" rx="${f(R(50, 110))}" ry="${f(R(30, 70))}" fill="rgba(127,207,154,.12)"/>`;
  for (let k = 0; k < 9; k++) { const v = k % 2; const p = v ? `M${f(mx + R(0, mw))} ${my} L${f(mx + R(0, mw))} ${my + mh}` : `M${mx} ${f(my + R(0, mh))} L${mx + mw} ${f(my + R(0, mh))}`; s += `<path d="${p}" stroke="rgba(255,236,214,${R(0.06, 0.14)})" stroke-width="${I(4, 12)}"/>`; }
  s += '</g>';
  const px = c.side ? 560 : 640, py = 330;
  s += `<ellipse cx="${px}" cy="${py + 92}" rx="48" ry="14" fill="#000" opacity=".5"/>`;
  [70, 110, 150].forEach((r2, i) => { s += `<ellipse cx="${px}" cy="${py + 92}" rx="${r2}" ry="${r2 * 0.3}" fill="none" stroke="#f29228" stroke-opacity="${0.4 - i * 0.12}"/>`; });
  s += `<path d="M${px} ${py + 90} C${px - 20} ${py + 50} ${px - 64} ${py + 20} ${px - 64} ${py - 26} a64 64 0 0 1 128 0 C${px + 64} ${py + 20} ${px + 20} ${py + 50} ${px} ${py + 90}z" fill="url(#emberV)" filter="url(#glow)"/><circle cx="${px}" cy="${py - 26}" r="24" fill="#1a1410"/>`;
  const rx = c.side ? 800 : 90;
  s += `<g transform="rotate(${f(R(-4, 4))} ${rx + 150} 560)">` + glass(rx, 500, 310, 150, 20) + stars(rx + 34, 540, 5, 24) + txt(rx + 24, 590, label.length > 28 ? label.slice(0, 27) + '…' : label, 16, '#f6f1ea', 600) + lines(rx + 24, 610, 250, 2, R, 18, 0.16) + '</g>';
  return s;
};

S.design = (c) => {
  const { X, R, I, label } = c, bx = c.side ? 130 : 230;
  let s = glass(bx, 100, 840, 540, 26) + chrome(bx, 100, 840);
  s += serif(bx + 60, 250, label.length > 22 ? label.slice(0, 21) + '…' : label, 38, '#f6f1ea') + lines(bx + 60, 290, 380, 3, R, 24, 0.14);
  s += `<rect x="${bx + 60}" y="380" width="190" height="56" rx="28" fill="url(#emberH)" filter="url(#glow)"/>` + bar(bx + 92, 402, 110, 12, 'rgba(26,20,16,.55)') + `<rect x="${bx + 268}" y="380" width="150" height="56" rx="28" fill="none" stroke="rgba(255,236,214,.3)"/>`;
  s += photo(bx + 500, 170, 300, 270, I(0, 3), 'd' + c.a.slug.length);
  for (let k = 0; k < 3; k++) s += `<rect x="${bx + 60 + k * 250}" y="480" width="230" height="120" rx="14" fill="rgba(255,236,214,.05)" stroke="rgba(255,236,214,.1)"/>` + bar(bx + 82 + k * 250, 506, R(80, 150), 9, 'rgba(255,236,214,.25)') + lines(bx + 82 + k * 250, 534, 180, 2, R, 20, 0.12);
  const cx = bx + 210, cy = 420;
  s += `<circle cx="${cx}" cy="${cy}" r="30" fill="none" stroke="#ffc27a" stroke-opacity=".5"/><circle cx="${cx}" cy="${cy}" r="52" fill="none" stroke="#ffc27a" stroke-opacity=".2"/>`;
  s += `<path d="M${cx} ${cy} l0 46 l12 -11 l10 22 l9 -4 l-10 -22 l17 -1z" fill="#f6f1ea" stroke="#0b0a09" stroke-width="2"/>`;
  return s;
};

S.commerce = (c) => {
  const { R, I, label } = c, ox = c.side ? 110 : 330;
  let s = '';
  for (let k = 0; k < 3; k++) {
    const x = ox + k * 250, y = 150 + (k === 1 ? -30 : 0);
    s += glass(x, y, 230, 330, 20) + photo(x + 14, y + 14, 202, 190, I(0, 3) + k, 'c' + k + c.a.slug.length) + bar(x + 18, y + 230, R(110, 170), 10, 'rgba(255,236,214,.3)') + bar(x + 18, y + 254, 60, 14, 'url(#emberH)') + `<rect x="${x + 156}" y="${y + 280}" width="58" height="34" rx="17" fill="rgba(242,146,40,.15)" stroke="rgba(242,146,40,.5)"/>`;
  }
  const cx = c.side ? 860 : 120;
  s += `<g transform="rotate(${f(R(-12, -6))} ${cx + 160} 560)"><rect x="${cx}" y="480" width="330" height="200" rx="22" fill="url(#card)" filter="url(#drop)"/><rect x="${cx + 28}" y="530" width="54" height="40" rx="8" fill="#ffe2b0" opacity=".85"/>` +
    txt(cx + 28, 620, '•••• •••• •••• ' + (1000 + I(0, 8999)), 22, '#1a1410', 600) + txt(cx + 28, 652, label.length > 24 ? label.slice(0, 23) + '…' : label, 14, '#3a2410', 500) + '</g>';
  const bx = c.side ? 940 : 1000;
  s += `<circle cx="${bx}" cy="150" r="46" fill="url(#glass)" stroke="rgba(255,236,214,.2)" filter="url(#drop)"/><path d="M${bx - 22} ${138} h8 l8 26 h22 l6 -18 h-32" fill="none" stroke="#f6f1ea" stroke-width="3" stroke-linejoin="round"/><circle cx="${bx + 24}" cy="${120}" r="16" fill="url(#ember)"/>` + txt(bx + 19, 126, String(I(1, 9)), 16, '#1a1410', 700);
  return s;
};

S.ai = (c) => {
  const { R, I, label } = c, px = c.side ? 130 : 640;
  let s = glass(px, 110, 430, 530, 28) + `<circle cx="${px + 40}" cy="152" r="16" fill="url(#ember)"/>` + txt(px + 66, 160, label.length > 26 ? label.slice(0, 25) + '…' : label, 17, '#f6f1ea', 600);
  let y = 200;
  for (let k = 0; k < 5; k++) {
    const me = k % 2 === 1, w = R(170, 300), h = I(1, 2) * 22 + 26, x = me ? px + 430 - 24 - w : px + 24;
    s += `<rect x="${f(x)}" y="${y}" width="${f(w)}" height="${h}" rx="16" fill="${me ? 'url(#emberH)' : 'rgba(255,236,214,.08)'}" stroke="${me ? 'none' : 'rgba(255,236,214,.12)'}"/>`;
    s += lines(x + 16, y + 16, w - 32, Math.round((h - 26) / 22) + 1, R, 18, me ? 0.0 : 0.2).replace(/rgba\(255,236,214,0\)/g, 'rgba(26,20,16,.35)');
    y += h + 18;
  }
  const nx = c.side ? 820 : 360, ny = 380, nodes = [];
  for (let k = 0; k < 9; k++) nodes.push([nx + R(-200, 200), ny + R(-230, 230)]);
  nodes.push([nx, ny]);
  nodes.forEach((n, i) => nodes.forEach((m, j) => { if (j > i && Math.hypot(n[0] - m[0], n[1] - m[1]) < 260) s += `<line x1="${f(n[0])}" y1="${f(n[1])}" x2="${f(m[0])}" y2="${f(m[1])}" stroke="${c.hue}" stroke-opacity=".35"/>`; }));
  nodes.forEach((n, i) => { s += i === 9 ? `<circle cx="${nx}" cy="${ny}" r="34" fill="url(#ember)" filter="url(#glow)"/><text x="${nx - 12}" y="${ny + 13}" font-family="Geist" font-size="34" fill="#1a1410">✦</text>` : `<circle cx="${f(n[0])}" cy="${f(n[1])}" r="${f(R(6, 12))}" fill="${i % 3 ? c.hue : '#ffc27a'}" filter="url(#glow)"/>`; });
  return s;
};

S.app = (c) => {
  const { R, I, label } = c;
  const phone = (x, y, rot, k) => {
    let s = `<g transform="rotate(${rot} ${x + 130} ${y + 270})"><rect x="${x}" y="${y}" width="260" height="540" rx="40" fill="#0d0b0a" stroke="rgba(255,236,214,.22)" stroke-width="2" filter="url(#drop)"/><rect x="${x + 12}" y="${y + 12}" width="236" height="516" rx="30" fill="#141210"/><rect x="${x + 95}" y="${y + 24}" width="70" height="20" rx="10" fill="#000"/>`;
    s += photo(x + 26, y + 62, 208, 150, k, 'a' + k + c.a.slug.length) + bar(x + 26, y + 232, 150, 12, 'rgba(255,236,214,.35)') + lines(x + 26, y + 258, 200, 2, R, 20, 0.15);
    for (let i = 0; i < 3; i++) s += `<rect x="${x + 26}" y="${y + 310 + i * 62}" width="208" height="50" rx="12" fill="rgba(255,236,214,.05)"/><circle cx="${x + 50}" cy="${y + 335 + i * 62}" r="12" fill="${i === 0 ? 'url(#ember)' : 'rgba(255,236,214,.15)'}"/>` + bar(x + 72, y + 330 + i * 62, R(80, 140), 9, 'rgba(255,236,214,.2)');
    return s + `<rect x="${x + 26}" y="${y + 496}" width="208" height="14" rx="7" fill="url(#emberH)"/></g>`;
  };
  const b = c.side ? 300 : 560;
  return phone(b, 120, -8, I(0, 3)) + phone(b + 220, 90, 6, I(0, 3) + 1) + glass(c.side ? 830 : 120, 500, 260, 90, 18) + txt((c.side ? 830 : 120) + 22, 552, label.length > 22 ? label.slice(0, 21) + '…' : label, 16, '#f6f1ea', 600);
};

S.checklist = (c) => {
  const { R, I, label } = c, dx = c.side ? 150 : 590;
  let s = `<g transform="rotate(${f(R(-4, 4))} ${dx + 230} 380)">` + glass(dx, 100, 460, 560, 24) + serif(dx + 36, 172, 'Checklist', 46) + txt(dx + 36, 204, label.length > 34 ? label.slice(0, 33) + '…' : label, 16, '#b3aba1', 400);
  const done = I(3, 5);
  for (let k = 0; k < 7; k++) {
    const y = 250 + k * 56, ok = k < done;
    s += `<rect x="${dx + 36}" y="${y}" width="30" height="30" rx="8" fill="${ok ? 'url(#ember)' : 'none'}" stroke="${ok ? 'none' : 'rgba(255,236,214,.3)'}" stroke-width="2"/>` + (ok ? check(dx + 51, y + 15, .9) : '') + bar(dx + 86, y + 10, R(180, 320), 10, `rgba(255,236,214,${ok ? .14 : .26})`);
  }
  s += '</g>';
  const rx = c.side ? 820 : 170, ry = 300, p = done / 7;
  s += glass(rx, ry - 140, 240, 280, 24) + `<circle cx="${rx + 120}" cy="${ry}" r="72" fill="none" stroke="rgba(255,236,214,.1)" stroke-width="14"/><circle cx="${rx + 120}" cy="${ry}" r="72" fill="none" stroke="url(#emberH)" stroke-width="14" stroke-linecap="round" stroke-dasharray="${f(452 * p)} 452" transform="rotate(-90 ${rx + 120} ${ry})"/>` + serif(rx + 84, ry + 16, Math.round(p * 100) + '%', 44);
  return s;
};

S.secure = (c) => {
  const { R, label } = c, sx = c.side ? 760 : 440;
  let s = `<path d="M${sx} 120 L${sx + 190} 190 V370 C${sx + 190} 500 ${sx + 100} 580 ${sx} 630 C${sx - 100} 580 ${sx - 190} 500 ${sx - 190} 370 V190Z" fill="url(#glass)" stroke="rgba(242,146,40,.55)" stroke-width="2" filter="url(#drop)"/>`;
  s += `<path d="M${sx} 175 L${sx + 135} 225 V370 C${sx + 135} 465 ${sx + 70} 525 ${sx} 562 C${sx - 70} 525 ${sx - 135} 465 ${sx - 135} 370 V225Z" fill="url(#emberV)" opacity=".9"/>`;
  s += `<rect x="${sx - 52}" y="350" width="104" height="90" rx="14" fill="#1a1410"/><path d="M${sx - 32} 350 v-30 a32 32 0 0 1 64 0 v30" fill="none" stroke="#1a1410" stroke-width="14"/><circle cx="${sx}" cy="388" r="11" fill="#ffc27a"/><rect x="${sx - 4}" y="392" width="8" height="26" rx="4" fill="#ffc27a"/>`;
  const bx = c.side ? 90 : 650;
  s += glass(bx, 200, 460, 76, 38) + `<circle cx="${bx + 40}" cy="238" r="14" fill="rgba(127,207,154,.2)" stroke="#7fcf9a"/>` + txt(bx + 70, 247, 'yourbrand.com', 24, '#f6f1ea', 500) + txt(bx + 252, 247, '', 24);
  s += glass(bx + 30, 320, 400, 210, 22) + txt(bx + 58, 362, label.length > 30 ? label.slice(0, 29) + '…' : label, 17, '#f6f1ea', 600);
  ['Domain', 'Hosting', 'Code & content'].forEach((t, i) => { s += `<circle cx="${bx + 68}" cy="${404 + i * 40}" r="11" fill="url(#ember)"/>` + check(bx + 68, 404 + i * 40, .55) + txt(bx + 92, 410 + i * 40, t, 17, '#b3aba1', 400) + bar(bx + 300, 400 + i * 40, 100, 9, 'rgba(127,207,154,.45)'); });
  return s;
};

S.timeline = (c) => {
  const { R, I, label } = c, y = 400;
  let s = `<line x1="120" y1="${y}" x2="1080" y2="${y}" stroke="rgba(255,236,214,.14)" stroke-width="4"/><line x1="120" y1="${y}" x2="${f(R(600, 900))}" y2="${y}" stroke="url(#emberH)" stroke-width="4"/>`;
  const names = ['Call', 'Preview', 'Build', 'Review', 'Launch'];
  names.forEach((n, i) => {
    const x = 160 + i * 220, up = i % 2 === 0, done = i < 3;
    s += `<circle cx="${x}" cy="${y}" r="${done ? 16 : 12}" fill="${done ? 'url(#ember)' : '#0b0a09'}" stroke="${done ? 'none' : 'rgba(255,236,214,.4)'}" stroke-width="3" ${done ? 'filter="url(#glow)"' : ''}/>`;
    const cy = up ? y - 200 : y + 50;
    s += glass(x - 90, cy, 180, 150, 18) + txt(x - 66, cy + 44, 'Week ' + (i + 1), 15, '#b3aba1', 400) + serif(x - 66, cy + 92, n, 40) + bar(x - 66, cy + 114, R(60, 120), 8, 'rgba(255,236,214,.16)');
  });
  s += glass(c.side ? 760 : 120, 610, 320, 70, 35) + txt((c.side ? 760 : 120) + 30, 654, label.length > 30 ? label.slice(0, 29) + '…' : label, 17, '#f6f1ea', 600);
  return s;
};

S.reviews = (c) => {
  const { R, I, label } = c;
  let s = serif(c.side ? 110 : 760, 500, '“', 480, 'url(#emberV)', 'opacity=".9"');
  for (let k = 0; k < 3; k++) {
    const x = (c.side ? 520 : 140) + (k % 2) * 60, y = 120 + k * 175;
    s += `<g transform="rotate(${f(R(-3, 3))} ${x + 250} ${y + 70})">` + glass(x, y, 500, 150, 20, 1 - k * 0.1) + `<circle cx="${x + 46}" cy="${y + 50}" r="24" fill="${k === 0 ? 'url(#ember)' : c.hue}" opacity=".9"/>` + stars(x + 92, y + 42, 5, 20) + lines(x + 92, y + 72, 360, 2, R, 22, 0.16) + '</g>';
  }
  s += glass(c.side ? 120 : 740, 560, 330, 70, 35) + txt((c.side ? 120 : 740) + 30, 603, label.length > 30 ? label.slice(0, 29) + '…' : label, 17, '#f6f1ea', 600);
  return s;
};

S.form = (c) => {
  const { R, I, label } = c, fx = c.side ? 170 : 560;
  let s = glass(fx, 90, 470, 570, 26) + serif(fx + 36, 160, 'Let’s talk', 46) + txt(fx + 36, 192, label.length > 34 ? label.slice(0, 33) + '…' : label, 16, '#b3aba1', 400);
  const fields = I(3, 4);
  for (let k = 0; k < fields; k++) { const y = 225 + k * 78; s += bar(fx + 36, y, R(70, 120), 8, 'rgba(255,236,214,.3)') + `<rect x="${fx + 36}" y="${y + 18}" width="398" height="44" rx="12" fill="rgba(255,236,214,.04)" stroke="${k === 1 ? 'rgba(242,146,40,.6)' : 'rgba(255,236,214,.14)'}"/>` + (k === 1 ? `<rect x="${fx + 56}" y="${y + 30}" width="2" height="20" fill="#f29228"/>` : bar(fx + 56, y + 36, R(100, 220), 9, 'rgba(255,236,214,.2)')); }
  s += `<rect x="${fx + 36}" y="${225 + fields * 78 + 10}" width="398" height="56" rx="28" fill="url(#emberH)" filter="url(#glow)"/>` + bar(fx + 175, 225 + fields * 78 + 33, 120, 12, 'rgba(26,20,16,.5)');
  const tx = c.side ? 690 : 140;
  s += `<g transform="rotate(${f(R(-5, 5))} ${tx + 170} 560)">` + glass(tx, 500, 340, 100, 20, 1, 'rgba(127,207,154,.4)') + `<circle cx="${tx + 46}" cy="550" r="22" fill="rgba(127,207,154,.18)"/><path d="M${tx + 36} 550 l7 7 l14 -15" fill="none" stroke="#7fcf9a" stroke-width="3.5" stroke-linecap="round"/>` + txt(tx + 84, 543, 'New enquiry', 19, '#f6f1ea', 600) + bar(tx + 84, 558, 180, 8, 'rgba(255,236,214,.18)') + '</g>';
  return s;
};

S.copy = (c) => {
  const { R, I, label } = c, dx = c.side ? 150 : 430;
  let s = `<g transform="rotate(${f(R(-3, 3))} ${dx + 310} 380)">` + glass(dx, 100, 620, 540, 24);
  s += serif(dx + 50, 230, 'Aa', 130, 'url(#emberV)') + serif(dx + 230, 200, label.length > 22 ? label.slice(0, 21) + '…' : label, 38, '#f6f1ea') + lines(dx + 232, 230, 320, 2, R, 22, 0.16);
  for (let k = 0; k < 3; k++) s += lines(dx + 50, 300 + k * 104, 520, 3, R, 24, 0.13);
  s += `<rect x="${dx + 50}" y="${290 + I(0, 2) * 104}" width="${f(R(160, 280))}" height="12" rx="6" fill="rgba(242,146,40,.45)"/></g>`;
  const px = c.side ? 860 : 220, py = 420;
  s += `<g transform="rotate(35 ${px} ${py})"><rect x="${px - 18}" y="${py - 190}" width="36" height="250" rx="10" fill="url(#emberV)" filter="url(#drop)"/><path d="M${px - 18} ${py + 60} L${px} ${py + 115} L${px + 18} ${py + 60}Z" fill="#ffe2bf"/><rect x="${px - 18}" y="${py - 190}" width="36" height="40" rx="10" fill="#2a2420"/></g>`;
  return s;
};

S.browser = (c) => {
  const { R, I, label } = c;
  let s = '';
  [[c.side ? 300 : 120, 210, 0.5], [c.side ? 200 : 220, 150, 0.75], [c.side ? 100 : 320, 90, 1]].forEach(([x, y, o], k) => {
    s += glass(x, y, 780, 500, 24, o) + chrome(x, y, 780);
    if (k === 2) s += photo(x + 30, y + 70, 360, 260, I(0, 3), 'b' + c.a.slug.length) + serif(x + 420, y + 140, label.length > 18 ? label.slice(0, 17) + '…' : label, 36) + lines(x + 422, y + 170, 300, 3, R, 22, 0.15) + `<rect x="${x + 422}" y="${y + 260}" width="160" height="46" rx="23" fill="url(#emberH)"/>` + lines(x + 30, y + 360, 720, 3, R, 26, 0.1);
  });
  return s;
};

S.analytics = (c) => {
  const { R, I, label } = c, dx = c.side ? 110 : 250;
  let s = glass(dx, 90, 840, 560, 28) + chrome(dx, 90, 840) + txt(dx + 36, 180, label.length > 36 ? label.slice(0, 35) + '…' : label, 20, '#f6f1ea', 600) + txt(dx + 36, 206, 'Last 90 days', 14, '#b3aba1', 400);
  ['Clicks', 'Impressions', 'Position'].forEach((t, i) => { const x = dx + 36 + i * 178; s += `<rect x="${x}" y="232" width="164" height="86" rx="14" fill="rgba(255,236,214,.05)" stroke="${i === 0 ? 'rgba(242,146,40,.5)' : 'rgba(255,236,214,.1)'}"/>` + txt(x + 16, 260, t, 13, '#b3aba1', 400) + bar(x + 16, 280, R(70, 120), 16, i === 0 ? 'url(#emberH)' : 'rgba(255,236,214,.3)'); });
  const cx0 = dx + 36, cw = 520, cy0 = 600, chh = 240; let d = `M${cx0} ${cy0 - 30}`, d2 = `M${cx0} ${cy0 - 60}`;
  for (let k = 1; k <= 12; k++) { d += ` L${f(cx0 + k * cw / 12)} ${f(cy0 - 30 - k * R(8, 16) - R(0, 14))}`; d2 += ` L${f(cx0 + k * cw / 12)} ${f(cy0 - 60 - k * R(2, 7) - R(0, 18))}`; }
  for (let g = 0; g < 4; g++) s += `<line x1="${cx0}" y1="${cy0 - g * 60}" x2="${cx0 + cw}" y2="${cy0 - g * 60}" stroke="rgba(255,236,214,.06)"/>`;
  s += `<path d="${d} L${cx0 + cw} ${cy0} L${cx0} ${cy0}Z" fill="url(#areaE)"/><path d="${d}" fill="none" stroke="#ffb565" stroke-width="3"/><path d="${d2}" fill="none" stroke="${c.hue}" stroke-width="2.5" stroke-dasharray="6 6"/>`;
  const px = dx + 690, py = 450, rr = 92, parts = [R(.35, .5), R(.2, .3)]; parts.push(1 - parts[0] - parts[1]); let a0 = -Math.PI / 2;
  parts.forEach((pp, i) => { const a1 = a0 + pp * Math.PI * 2; s += `<path d="M${f(px + rr * Math.cos(a0))} ${f(py + rr * Math.sin(a0))} A${rr} ${rr} 0 ${pp > .5 ? 1 : 0} 1 ${f(px + rr * Math.cos(a1 - .04))} ${f(py + rr * Math.sin(a1 - .04))}" fill="none" stroke="${['url(#emberH)', c.hue, 'rgba(255,236,214,.25)'][i]}" stroke-width="26"/>`; a0 = a1; });
  s += serif(px - 34, py + 14, I(40, 70) + '%', 40);
  return s;
};

function pick(a) {
  const s = a.slug;
  const rules = [
    [/form|inquiry/, 'form'], [/speed|vitals|animations-performance/, 'speed'], [/how-long|timeline/, 'timeline'],
    [/cost|pricing|packages|stripe|payments/, 'cost'], [/review|testimonial|trust/, 'reviews'], [/calculator|incentive/, 'cost'],
    [/solar|battery|ev-charger/, 'solar'], [/chatbot|automation|whatsapp/, 'ai'], [/mobile-app|app-cost|mobile-first/, 'app'],
    [/ecommerce|buy-existing/, 'commerce'], [/booking|discovery-call/, 'coach'],
    [/seo|search|keyword|schema|title-tags|google-business|internal-linking|ranks/, 'search'],
    [/photograph|wedding|videograph|portfolio|venue/, 'camera'], [/coach|lead-magnet|niche/, 'coach'],
    [/checklist|brief|pages-should|signs-you|choose-a|must-haves/, 'checklist'], [/ownership|domain|maintenance|accessibility/, 'secure'],
    [/copywriting|blog|about-page|call-to-action/, 'copy'], [/homepage|conversion|landing-page|interior|design/, 'design'],
    [/local|salon|dental|clinic|restaurant|trades|barber|school|manufacturer|fitness|mortgage/, 'local'],
  ];
  const alt = { search: 'analytics', coach: 'design', local: 'browser' }, flip = (hash(s + 'v') % 2) === 0;
  for (const [re, k] of rules) if (re.test(s)) return alt[k] && flip ? alt[k] : k;
  return 'browser';
}

function svg(a) {
  const c = ctx(a), scene = pick(a);
  const g1 = [c.R(0.55, 0.9) * W, c.R(0.1, 0.4) * H], g2 = [c.R(0, 0.35) * W, c.R(0.6, 1) * H];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
<defs>
  <linearGradient id="glass" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="#2a2521" stop-opacity=".92"/><stop offset="1" stop-color="#14110f" stop-opacity=".92"/></linearGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <linearGradient id="ember" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffc27a"/><stop offset=".5" stop-color="#f29228"/><stop offset="1" stop-color="#ff6a1a"/></linearGradient>
  <linearGradient id="emberH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff6a1a"/><stop offset=".55" stop-color="#f29228"/><stop offset="1" stop-color="#ffc27a"/></linearGradient>
  <linearGradient id="emberV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd29a"/><stop offset=".45" stop-color="#f29228"/><stop offset="1" stop-color="#c2500f"/></linearGradient>
  <linearGradient id="areaE" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f29228" stop-opacity=".45"/><stop offset="1" stop-color="#f29228" stop-opacity="0"/></linearGradient>
  <linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd29a"/><stop offset=".55" stop-color="#f29228"/><stop offset="1" stop-color="#d0601a"/></linearGradient>
  <radialGradient id="coin" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#ffe2b0"/><stop offset=".6" stop-color="#f29228"/><stop offset="1" stop-color="#b8560f"/></radialGradient>
  <radialGradient id="sun" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#fff3dc"/><stop offset=".35" stop-color="#ffc27a"/><stop offset="1" stop-color="#ff6a1a"/></radialGradient>
  <radialGradient id="lens" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="${a.hue}"/><stop offset=".55" stop-color="#1b2433"/><stop offset="1" stop-color="#050505"/></radialGradient>
  <radialGradient id="gE"><stop offset="0" stop-color="#ff7a1e" stop-opacity=".55"/><stop offset="1" stop-color="#ff7a1e" stop-opacity="0"/></radialGradient>
  <radialGradient id="gH"><stop offset="0" stop-color="${a.hue}" stop-opacity=".45"/><stop offset="1" stop-color="${a.hue}" stop-opacity="0"/></radialGradient>
  <radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
  <radialGradient id="gm" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <mask id="gridm"><rect width="${W}" height="${H}" fill="url(#gm)"/></mask>
  <pattern id="grid" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M50 0H0V50" fill="none" stroke="rgba(255,236,214,.07)"/></pattern>
  <filter id="drop" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="26" stdDeviation="26" flood-color="#000" flood-opacity=".65"/></filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="${hash(a.slug) % 999}"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .07 0"/></filter>
</defs>
<rect width="${W}" height="${H}" fill="#0b0a09"/>
<circle cx="${f(g1[0])}" cy="${f(g1[1])}" r="${f(c.R(420, 560))}" fill="url(#gE)"/>
<circle cx="${f(g2[0])}" cy="${f(g2[1])}" r="${f(c.R(380, 520))}" fill="url(#gH)"/>
<rect width="${W}" height="${H}" fill="url(#grid)" mask="url(#gridm)"/>
${S[scene](c)}
<rect width="${W}" height="${H}" fill="url(#vig)"/>
<rect width="${W}" height="${H}" filter="url(#grain)"/>
</svg>`;
}

(async () => {
  const args = process.argv.slice(2), all = args.includes('--all'), only = args.filter((x) => !x.startsWith('--'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('http://localhost:8080/404.html');
  let n = 0; const used = {};
  for (const a of posts) {
    if (only.length && !only.includes(a.slug)) continue;
    const out = path.join(outDir, a.slug + '.png');
    if (!all && !only.length && fs.existsSync(out)) continue;
    used[pick(a)] = (used[pick(a)] || 0) + 1;
    await p.setContent(`<html><head><link rel="stylesheet" href="http://localhost:8080/assets/css/site.css"></head><body style="margin:0;background:#0b0a09">${svg(a)}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(60);
    await p.screenshot({ path: out, clip: { x: 0, y: 0, width: W, height: H } });
    n++;
  }
  console.log('covers rendered:', n, JSON.stringify(used));
  await b.close();
})();

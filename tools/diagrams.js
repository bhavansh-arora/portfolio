// Renders an explanatory diagram cover for every blog article (1200x750), built from the
// article's own section headings: flows, mind maps, cycles, funnels, timelines, comparisons...
// Each article gets its own palette and layout so neighbouring covers never look alike.
// Usage: serve ./public on :8080, run build.py first (writes tools/.og-blog.json), then:
//   node tools/diagrams.js [slug ...]
// Then: python3 tools/covers_webp.py  (converts the PNGs to WebP)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const W = 1200, H = 750;
const posts = JSON.parse(fs.readFileSync(path.join(__dirname, '.og-blog.json'), 'utf8'));
const outDir = path.join(__dirname, '.covers');
fs.mkdirSync(outDir, { recursive: true });

function hash(s) { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const fixCase = (s) => s.replace(/\b(ai|seo|ev|b2b|gbp|ux|ui|cta|faq|url|ssl|cms|crm|roi|diy)\b/gi, (m) => m.toUpperCase())
  .replace(/\bwordpress\b/gi, 'WordPress').replace(/\bgoogle\b/g, 'Google').replace(/\binstagram\b/gi, 'Instagram')
  .replace(/\bwix\b/gi, 'Wix').replace(/\bwhatsapp\b/gi, 'WhatsApp').replace(/\blinkedin\b/gi, 'LinkedIn').replace(/\bsquarespace\b/gi, 'Squarespace').replace(/\bshopify\b/gi, 'Shopify');
const cap = (s) => fixCase(s.charAt(0).toUpperCase() + s.slice(1));

// ---------------------------------------------------------------- palettes (light and dark, deliberately varied)
const PAL = [
  { n: 'cream', bg: '#f4efe6', ink: '#1d1a16', a: '#e4572e', b: '#2e86ab', card: '#fffdf8', onA: '#fff' },
  { n: 'mint', bg: '#e3f2ea', ink: '#12312a', a: '#1f9d74', b: '#f2a541', card: '#ffffff', onA: '#fff' },
  { n: 'sky', bg: '#e6eefb', ink: '#14213d', a: '#3a6ea5', b: '#ff6b6b', card: '#ffffff', onA: '#fff' },
  { n: 'lilac', bg: '#efe9fb', ink: '#241a3a', a: '#7b5cd6', b: '#ffb703', card: '#ffffff', onA: '#fff' },
  { n: 'navy', bg: '#0f1b2d', ink: '#eef3fb', a: '#4cc9f0', b: '#f72585', card: '#182a45', onA: '#0f1b2d', dark: 1 },
  { n: 'forest', bg: '#0f2a22', ink: '#eaf5ef', a: '#80ed99', b: '#ffd166', card: '#173a2f', onA: '#0f2a22', dark: 1 },
  { n: 'sand', bg: '#f6e7d8', ink: '#3a2318', a: '#c8553d', b: '#2a9d8f', card: '#fffaf4', onA: '#fff' },
  { n: 'charcoal', bg: '#151515', ink: '#f2f2f2', a: '#c6f432', b: '#9b87ff', card: '#232323', onA: '#151515', dark: 1 },
  { n: 'blush', bg: '#fbe9e7', ink: '#3b1f2b', a: '#e5677d', b: '#3d5a80', card: '#ffffff', onA: '#fff' },
  { n: 'butter', bg: '#fff4cc', ink: '#2b2412', a: '#f08a24', b: '#3a86ff', card: '#fffdf3', onA: '#fff' },
  { n: 'teal', bg: '#0b2b33', ink: '#e8f6f8', a: '#2ec4b6', b: '#ff9f1c', card: '#12404a', onA: '#0b2b33', dark: 1 },
  { n: 'white', bg: '#ffffff', ink: '#111827', a: '#2563eb', b: '#10b981', card: '#f3f6fb', onA: '#fff' },
];

// ---------------------------------------------------------------- icons (24px stroke glyphs)
const IC = {
  search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
  chart: '<path d="M5 20V11M11 20V5M17 20v-7M3 20h18"/>',
  bolt: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
  camera: '<rect x="3" y="7" width="18" height="13" rx="2"/><circle cx="12" cy="13.5" r="3.5"/><path d="M8 7l2-3h4l2 3"/>',
  pin: '<path d="M12 22s7-6.5 7-12a7 7 0 10-14 0c0 5.5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
  star: '<path d="M12 3l2.8 5.8 6.2.9-4.5 4.4 1 6.2L12 17.4 6.5 20.3l1-6.2L3 9.7l6.2-.9z"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
  phone: '<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18h2"/>',
  pen: '<path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/>',
  cart: '<path d="M3 4h2l2.5 11h11L21 7H6.2"/><circle cx="9" cy="19.5" r="1.5"/><circle cx="17" cy="19.5" r="1.5"/>',
  chat: '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  check: '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.5 2.5L16 9.5"/>',
  layers: '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
  heart: '<path d="M12 20s-8-5-8-11a4.5 4.5 0 018-2.8A4.5 4.5 0 0120 9c0 6-8 11-8 11z"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9L7 7M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4.5-6.5 8-6.5s7 2 8 6.5"/>',
  bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 00-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0012 3z"/>',
  link: '<path d="M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 00-5.7 0l-3 3a4 4 0 005.7 5.7l1-1"/>',
  image: '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/>',
  code: '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  doc: '<path d="M6 2h8l5 5v15H6z"/><path d="M14 2v5h5M9 13h7M9 17h7"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  trend: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
  lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 018 0v4"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5"/>',
  home: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>',
  layout: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 9v12"/>',
  mega: '<path d="M3 10v4h3l7 5V5L6 10z"/><path d="M17 8a5 5 0 010 8"/>',
  users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5"/><path d="M16 4.6a3.5 3.5 0 010 6.8M18 14.8c1.8.8 3 2.6 3.5 5.2"/>',
  flag: '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
  warn: '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
  rocket: '<path d="M12 3c4 2 6 6 5 11l-3 3h-4l-3-3c-1-5 1-9 5-11z"/><circle cx="12" cy="10" r="2"/><path d="M8 17l-3 4M16 17l3 4"/>',
};
const ICON_RULES = [
  [/search|seo|rank|keyword|google|serp|found/i, 'search'], [/speed|fast|load|performance|core web/i, 'bolt'],
  [/photo|image|picture|gallery|portfolio|visual/i, 'camera'], [/local|map|area|location|city|near|venue/i, 'pin'],
  [/review|testimonial|proof|trust|social proof/i, 'star'], [/secur|privacy|https|ssl|protect|safe|legal|gdpr/i, 'shield'],
  [/mobile|phone|app/i, 'phone'], [/write|copy|content|blog|headline|words|description|title/i, 'pen'],
  [/shop|store|product|checkout|cart|sell|e-?commerce/i, 'cart'], [/chat|message|whatsapp|question|call|talk/i, 'chat'],
  [/time|long|week|month|fast|when|how often|schedule/i, 'clock'], [/check|audit|test|before you|launch/i, 'check'],
  [/structure|stack|platform|architecture|template|page/i, 'layers'], [/domain|host|global|international|web/i, 'globe'],
  [/brand|story|personality|attitude|love|wedding/i, 'heart'], [/tool|tech|setup|automat|integrat|maintain|update/i, 'gear'],
  [/email|newsletter|inbox|follow/i, 'mail'], [/client|customer|audience|who|people|visitor/i, 'users'],
  [/idea|why|what|tip|insight|answer/i, 'bulb'], [/link|backlink|citation/i, 'link'], [/code|schema|markup|html|technical/i, 'code'],
  [/goal|cta|convert|conversion|lead|book|enquir|inquir/i, 'target'], [/analytics|measure|track|data|metric|result/i, 'chart'],
  [/grow|trend|scale|more|improve|boost/i, 'trend'], [/plan|calendar|date|season/i, 'calendar'], [/solar|energy|sun|panel/i, 'sun'],
  [/home|homepage|house|roof/i, 'home'], [/design|layout|look|style|colou?r|font/i, 'layout'], [/social|ads?\b|promot|market/i, 'mega'],
  [/mistake|avoid|wrong|risk|problem|hurt|don't|thin/i, 'warn'], [/start|first|step 1|launch|kick/i, 'rocket'], [/stage|foundation|basic/i, 'flag'],
];
const iconFor = (t, k) => { for (const [re, n] of ICON_RULES) if (re.test(t)) return n; const keys = Object.keys(IC); return keys[k % keys.length]; };
const svgIcon = (n, size, col, sw = 1.9) => `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="${col}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round">${IC[n]}</svg>`;

// ---------------------------------------------------------------- content
function clean(h) {
  let s = h.replace(/^(step\s*\d+(\s*(and|&|-)\s*\d+)?\s*[:.\-–]\s*|stage\s*\d+(\s*(and|&)\s*\d+)?\s*[:.\-–]\s*|\d+\.\s*)/i, '').replace(/["“”]/g, '').trim();
  s = cap(s);
  if (s.length > 44) { s = s.slice(0, 44).replace(/\s+\S*$/, '').replace(/[,:;\-–]$/, '') + '…'; }
  return s;
}
function heads(a, k) {
  const skip = /^(see it|examples?\b|faq|frequently|in summary|summary|the bottom line|final thoughts|wrapping up)/i;
  let h = a.heads.filter((x) => !skip.test(x) && !/budget|\$|price|pricing|cost/i.test(x));
  if (h.length < 3) h = h.concat(a.heads.filter((x) => !h.includes(x) && !/budget|\$/i.test(x)));
  if (h.length <= k) return h.map(clean);
  return Array.from({ length: k }, (_, j) => h[Math.round(j * (h.length - 1) / (k - 1))]).map(clean);
}

// ---------------------------------------------------------------- layouts
// Each returns HTML positioned inside the diagram box (w x h). P = palette.
const L = {};
const T = (P) => P.dark ? 'rgba(255,255,255,.62)' : 'rgba(0,0,0,.55)';
const cardCss = (P, r) => `background:${P.card};border-radius:${r}px;${P.dark ? 'border:1px solid rgba(255,255,255,.08);' : 'box-shadow:0 1px 0 rgba(0,0,0,.04),0 18px 40px -18px rgba(0,0,0,.25);'}`;
const num = (i, P, size = 40, bg = P.a) => `<span style="flex:none;width:${size}px;height:${size}px;border-radius:50%;background:${bg};color:${bg === P.a ? P.onA : '#fff'};display:grid;place-items:center;font:700 ${Math.round(size * 0.45)}px Geist,sans-serif">${i + 1}</span>`;
const arrowDefs = (P, id, col) => `<defs><marker id="${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="${col}"/></marker></defs>`;

L.flow = (a, P, w, h, r) => {   // numbered steps in a wave, connected by arrows
  const hs = heads(a, 5), k = hs.length, gap = 34, cw = (w - gap * (k - 1)) / k, ch = 230;
  let out = `<svg width="${w}" height="${h}" style="position:absolute;inset:0;overflow:visible">${arrowDefs(P, 'fa', P.b)}`;
  const ys = hs.map((_, i) => (h - ch) / 2 + (i % 2 ? 50 : -50));
  for (let i = 0; i < k - 1; i++) {
    const x1 = (i + 1) * cw + i * gap - 4, x2 = x1 + gap + 8, y1 = ys[i] + ch / 2, y2 = ys[i + 1] + ch / 2;
    out += `<path d="M${x1} ${y1} C${x1 + 30} ${y1}, ${x2 - 30} ${y2}, ${x2} ${y2}" stroke="${P.b}" stroke-width="3" fill="none" stroke-dasharray="2 7" stroke-linecap="round" marker-end="url(#fa)"/>`;
  }
  out += '</svg>';
  hs.forEach((t, i) => {
    out += `<div style="position:absolute;left:${i * (cw + gap)}px;top:${ys[i]}px;width:${cw}px;height:${ch}px;${cardCss(P, r)};padding:24px 22px;display:flex;flex-direction:column;gap:18px">
      <div style="display:flex;align-items:center;justify-content:space-between">${num(i, P, 42)}${svgIcon(iconFor(t, i), 30, P.b)}</div>
      <div style="font:600 23px/1.22 Geist,sans-serif;color:${P.ink};letter-spacing:-.01em">${esc(t)}</div></div>`;
  });
  return out;
};

L.ladder = (a, P, w, h, r) => {   // rising staircase of steps
  const hs = heads(a, 5), k = hs.length, gap = 16, rh = (h - gap * (k - 1)) / k, step = 46;
  let out = `<div style="position:absolute;left:18px;top:${rh / 2}px;bottom:${rh / 2}px;width:3px;background:${P.b};opacity:.5;border-radius:3px"></div>`;
  hs.forEach((t, i) => {
    const x = i * step;
    out += `<div style="position:absolute;left:${x}px;top:${i * (rh + gap)}px;width:${w - (k - 1) * step}px;height:${rh}px;${cardCss(P, r)};display:flex;align-items:center;gap:20px;padding:0 26px">
      ${num(i, P, 44)}<div style="font:600 24px/1.2 Geist,sans-serif;color:${P.ink};flex:1">${esc(t)}</div>${svgIcon(iconFor(t, i), 30, P.b)}</div>`;
  });
  return out;
};

L.mindmap = (a, P, w, h, r) => {   // central topic with branches to each section
  const hs = heads(a, 6), k = hs.length, left = Math.ceil(k / 2), nw = 300, cx = w / 2, cy = h / 2;
  const pos = hs.map((_, i) => { const side = i < left ? 0 : 1, j = side ? i - left : i, n = side ? k - left : left; return { side, y: (j + 0.5) * h / n }; });
  let out = `<svg width="${w}" height="${h}" style="position:absolute;inset:0">`;
  pos.forEach((p) => {
    const x2 = p.side ? w - nw : nw, x1 = p.side ? cx + 120 : cx - 120;
    out += `<path d="M${x1} ${cy} C${(x1 + x2) / 2} ${cy}, ${(x1 + x2) / 2} ${p.y}, ${x2} ${p.y}" stroke="${p.side ? P.b : P.a}" stroke-width="3" fill="none"/><circle cx="${x2}" cy="${p.y}" r="6" fill="${p.side ? P.b : P.a}"/>`;
  });
  out += '</svg>';
  out += `<div style="position:absolute;left:${cx - 125}px;top:${cy - 80}px;width:250px;height:160px;border-radius:${Math.max(r, 24)}px;background:${P.a};color:${P.onA};display:grid;place-items:center;text-align:center;padding:18px">
    <div>${svgIcon(iconFor(a.kw, 0), 40, P.onA, 2)}<div style="font:700 24px/1.15 Geist,sans-serif;margin-top:10px">${esc(cap(a.kw))}</div></div></div>`;
  hs.forEach((t, i) => {
    const p = pos[i];
    out += `<div style="position:absolute;${p.side ? 'right' : 'left'}:0;top:${p.y - 44}px;width:${nw - 18}px;min-height:88px;${cardCss(P, r)};display:flex;align-items:center;gap:14px;padding:14px 18px;${p.side ? 'margin-right:0' : ''}">
      ${svgIcon(iconFor(t, i), 28, p.side ? P.b : P.a)}<div style="font:600 20px/1.22 Geist,sans-serif;color:${P.ink}">${esc(t)}</div></div>`;
  });
  return out;
};

L.cycle = (a, P, w, h, r) => {   // repeating loop
  const hs = heads(a, 5), k = hs.length, cx = w / 2, cy = h / 2, R = Math.min(w, h) / 2 - 92;
  const ang = hs.map((_, i) => -Math.PI / 2 + i * 2 * Math.PI / k);
  let out = `<svg width="${w}" height="${h}" style="position:absolute;inset:0;overflow:visible">${arrowDefs(P, 'ca', P.b)}<circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="${P.b}" stroke-opacity=".18" stroke-width="22"/>`;
  for (let i = 0; i < k; i++) {
    const a0 = ang[i] + 0.36, a1 = ang[i] + 2 * Math.PI / k - 0.36;
    out += `<path d="M${cx + R * Math.cos(a0)} ${cy + R * Math.sin(a0)} A${R} ${R} 0 0 1 ${cx + R * Math.cos(a1)} ${cy + R * Math.sin(a1)}" stroke="${P.b}" stroke-width="3.5" fill="none" marker-end="url(#ca)"/>`;
  }
  out += '</svg>';
  out += `<div style="position:absolute;left:${cx - 95}px;top:${cy - 95}px;width:190px;height:190px;border-radius:50%;background:${P.a};color:${P.onA};display:grid;place-items:center;text-align:center;padding:24px;font:700 22px/1.15 Geist,sans-serif">${esc(cap(a.kw))}</div>`;
  hs.forEach((t, i) => {
    const x = cx + R * Math.cos(ang[i]), y = cy + R * Math.sin(ang[i]);
    out += `<div style="position:absolute;left:${x - 110}px;top:${y - 46}px;width:220px;min-height:92px;${cardCss(P, r)};padding:12px 16px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;text-align:center">
      ${svgIcon(iconFor(t, i), 26, P.a)}<div style="font:600 18px/1.2 Geist,sans-serif;color:${P.ink}">${esc(t)}</div></div>`;
  });
  return out;
};

L.compare = (a, P, w, h, r) => {   // A vs B with shared criteria in the middle
  const parts = a.kw.split(/\s+vs\.?\s+/i), A = cap(parts[0] || 'Option A'), B = cap(parts[1] || 'Option B');
  const hs = heads(a, 5), k = hs.length, cw = 270, mid = w - 2 * cw - 2 * 80, rh = 64, gap = (h - k * rh) / (k + 1);
  let out = `<svg width="${w}" height="${h}" style="position:absolute;inset:0">`;
  hs.forEach((_, i) => {
    const y = gap + i * (rh + gap) + rh / 2;
    out += `<path d="M${cw} ${h / 2} C${cw + 50} ${h / 2}, ${cw + 30} ${y}, ${cw + 80} ${y}" stroke="${P.a}" stroke-width="2.5" fill="none"/><path d="M${w - cw} ${h / 2} C${w - cw - 50} ${h / 2}, ${w - cw - 30} ${y}, ${w - cw - 80} ${y}" stroke="${P.b}" stroke-width="2.5" fill="none"/>`;
  });
  out += '</svg>';
  const side = (x, label, col, ic) => `<div style="position:absolute;left:${x}px;top:${h / 2 - 140}px;width:${cw}px;height:280px;border-radius:${Math.max(r, 18)}px;background:${col};color:#fff;display:flex;flex-direction:column;justify-content:space-between;padding:28px">
    ${svgIcon(ic, 46, '#fff', 2)}<div style="font:700 36px/1.05 Geist,sans-serif;letter-spacing:-.02em">${esc(label)}</div></div>`;
  out += side(0, A, P.a, iconFor(A, 0)) + side(w - cw, B, P.b, iconFor(B, 3));
  hs.forEach((t, i) => {
    out += `<div style="position:absolute;left:${cw + 80}px;top:${gap + i * (rh + gap)}px;width:${mid}px;height:${rh}px;${cardCss(P, r)};display:flex;align-items:center;justify-content:center;gap:12px;padding:0 18px;text-align:center;font:600 19px/1.15 Geist,sans-serif;color:${P.ink}">${esc(t)}</div>`;
  });
  return out;
};

L.timeline = (a, P, w, h, r) => {   // milestones along a line
  const hs = heads(a, 6), k = hs.length, step = w / k, cy = h / 2;
  let out = `<div style="position:absolute;left:0;right:0;top:${cy - 3}px;height:6px;border-radius:6px;background:linear-gradient(90deg,${P.a},${P.b})"></div>`;
  hs.forEach((t, i) => {
    const x = step * (i + 0.5), up = i % 2 === 0, cw = Math.min(step * 1.6, 230);
    out += `<div style="position:absolute;left:${x - 24}px;top:${cy - 24}px;width:48px;height:48px;border-radius:50%;background:${P.bg};border:5px solid ${i % 2 ? P.b : P.a};display:grid;place-items:center;font:700 18px Geist,sans-serif;color:${P.ink}">${i + 1}</div>
      <div style="position:absolute;left:${x - 1.5}px;top:${up ? cy - 74 : cy + 26}px;width:3px;height:48px;background:${i % 2 ? P.b : P.a};opacity:.6"></div>
      <div style="position:absolute;left:${x - cw / 2}px;${up ? `bottom:${h - cy + 72}px` : `top:${cy + 72}px`};width:${cw}px;${cardCss(P, r)};padding:16px 16px;text-align:center">
        <div style="display:flex;justify-content:center;margin-bottom:8px">${svgIcon(iconFor(t, i), 26, i % 2 ? P.b : P.a)}</div>
        <div style="font:600 18px/1.22 Geist,sans-serif;color:${P.ink}">${esc(t)}</div></div>`;
  });
  return out;
};

L.funnel = (a, P, w, h, r) => {   // narrowing stages
  const hs = heads(a, 4), k = hs.length, gap = 12, lh = (h - gap * (k - 1)) / k;
  let out = '';
  hs.forEach((t, i) => {
    const top = w * (1 - i * 0.16), bot = w * (1 - (i + 1) * 0.16), inset = (top - bot) / 2;
    const mix = i / Math.max(1, k - 1);
    out += `<div style="position:absolute;left:${(w - top) / 2}px;top:${i * (lh + gap)}px;width:${top}px;height:${lh}px;clip-path:polygon(0 0,100% 0,${top - inset}px 100%,${inset}px 100%);background:color-mix(in srgb, ${P.b} ${Math.round(mix * 100)}%, ${P.a});display:flex;align-items:center;justify-content:center;gap:16px;color:#fff;padding:0 ${inset + 30}px">
      ${svgIcon(iconFor(t, i), 30, '#fff', 2)}<div style="font:650 24px/1.18 Geist,sans-serif">${esc(t)}</div></div>`;
  });
  return out;
};

L.checklist = (a, P, w, h, r) => {   // a checklist card
  const hs = heads(a, 6), k = hs.length;
  let rows = hs.map((t, i) => `<div style="display:flex;align-items:center;gap:18px;padding:14px 0;${i ? `border-top:1px dashed ${P.dark ? 'rgba(255,255,255,.14)' : 'rgba(0,0,0,.12)'}` : ''}">
      <span style="flex:none;width:34px;height:34px;border-radius:${Math.min(r, 10)}px;background:${i < k - 1 ? P.a : 'transparent'};border:2.5px solid ${P.a};display:grid;place-items:center">${i < k - 1 ? `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="${P.onA}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>` : ''}</span>
      <div style="font:600 22px/1.2 Geist,sans-serif;color:${P.ink};flex:1">${esc(t)}</div>${svgIcon(iconFor(t, i), 24, P.b)}</div>`).join('');
  return `<div style="position:absolute;left:34px;top:22px;width:${w - 60}px;height:${h - 30}px;border-radius:${r + 6}px;background:${P.b};opacity:.25;transform:rotate(3deg)"></div>
    <div style="position:absolute;left:10px;top:10px;width:${w - 50}px;${cardCss(P, r + 6)};padding:22px 34px">${rows}</div>`;
};

L.grid = (a, P, w, h, r) => {   // a grid of idea cards
  const hs = heads(a, 6), k = hs.length, cols = k <= 4 ? 2 : 3, rows = Math.ceil(k / cols), gap = 22;
  const cw = (w - gap * (cols - 1)) / cols, ch = (h - gap * (rows - 1)) / rows;
  return hs.map((t, i) => {
    const c = i % cols, rw = Math.floor(i / cols), col = (i + rw) % 2 ? P.b : P.a;
    return `<div style="position:absolute;left:${c * (cw + gap)}px;top:${rw * (ch + gap)}px;width:${cw}px;height:${ch}px;${cardCss(P, r)};padding:24px;display:flex;flex-direction:column;justify-content:space-between">
      <div style="display:flex;justify-content:space-between;align-items:flex-start"><span style="width:58px;height:58px;border-radius:${Math.min(r, 16)}px;background:color-mix(in srgb, ${col} 16%, transparent);display:grid;place-items:center">${svgIcon(iconFor(t, i), 30, col)}</span><span style="font:600 15px Geist,sans-serif;color:${T(P)}">0${i + 1}</span></div>
      <div style="font:600 22px/1.2 Geist,sans-serif;color:${P.ink}">${esc(t)}</div></div>`;
  }).join('');
};

L.pyramid = (a, P, w, h, r) => {   // foundations up to the peak
  const hs = heads(a, 4), k = hs.length, pw = Math.min(330, w * 0.48), gap = 8, lh = (h - gap * (k - 1)) / k;
  let out = `<svg width="${w}" height="${h}" style="position:absolute;inset:0">`;
  hs.forEach((_, i) => { const y = i * (lh + gap) + lh / 2; out += `<path d="M${pw / 2 + (pw / 2) * ((i + 0.6) / k)} ${y} H${pw + 40}" stroke="${P.ink}" stroke-opacity=".3" stroke-width="2" stroke-dasharray="3 6"/>`; });
  out += '</svg>';
  hs.forEach((t, i) => {
    const y = i * (lh + gap), t0 = pw * (i / k), t1 = pw * ((i + 1) / k), mix = i / Math.max(1, k - 1);
    out += `<div style="position:absolute;left:0;top:${y}px;width:${pw}px;height:${lh}px;clip-path:polygon(${(pw - t0) / 2}px 0,${(pw + t0) / 2}px 0,${(pw + t1) / 2}px 100%,${(pw - t1) / 2}px 100%);background:color-mix(in srgb, ${P.a} ${Math.round(mix * 100)}%, ${P.b});display:flex;align-items:flex-end;justify-content:center;padding-bottom:12px;color:#fff;font:700 20px Geist,sans-serif">${i ? i + 1 : ''}</div>
      <div style="position:absolute;left:${pw + 48}px;top:${y + lh / 2 - 40}px;width:${w - pw - 48}px;min-height:80px;${cardCss(P, r)};display:flex;align-items:center;gap:16px;padding:12px 20px">${svgIcon(iconFor(t, i), 28, i % 2 ? P.a : P.b)}<div style="font:600 21px/1.2 Geist,sans-serif;color:${P.ink}">${esc(t)}</div></div>`;
  });
  return out;
};

L.split = (a, P, w, h, r) => {   // big "anatomy" card: a mock page with labelled callouts
  const hs = heads(a, 5), k = hs.length, mw = Math.min(400, w * 0.42), mh = h - 20;
  const blocks = [[0.08, 0.10, 0.5, 0.06], [0.08, 0.22, 0.84, 0.24], [0.08, 0.52, 0.4, 0.16], [0.52, 0.52, 0.4, 0.16], [0.08, 0.76, 0.84, 0.12]];
  let mock = `<div style="position:absolute;left:0;top:10px;width:${mw}px;height:${mh}px;${cardCss(P, r + 4)};overflow:hidden">
    <div style="height:34px;display:flex;gap:7px;align-items:center;padding:0 14px;border-bottom:1px solid ${P.dark ? 'rgba(255,255,255,.08)' : 'rgba(0,0,0,.07)'}"><i style="width:10px;height:10px;border-radius:50%;background:${P.a}"></i><i style="width:10px;height:10px;border-radius:50%;background:${P.b}"></i><i style="width:10px;height:10px;border-radius:50%;background:${T(P)};opacity:.4"></i></div>`;
  blocks.slice(0, k).forEach(([x, y, bw, bh], i) => {
    mock += `<div style="position:absolute;left:${x * mw}px;top:${34 + y * (mh - 34)}px;width:${bw * mw}px;height:${bh * (mh - 34)}px;border-radius:${Math.min(r, 10)}px;background:color-mix(in srgb, ${i % 2 ? P.b : P.a} ${i === 1 ? 26 : 18}%, transparent);border:2px solid ${i % 2 ? P.b : P.a}"></div>
      <div style="position:absolute;left:${x * mw + 8}px;top:${34 + y * (mh - 34) + 6}px;width:24px;height:24px;border-radius:50%;background:${i % 2 ? P.b : P.a};color:#fff;display:grid;place-items:center;font:700 13px Geist,sans-serif">${i + 1}</div>`;
  });
  mock += '</div>';
  const lx = mw + 50, lw = w - lx, gap = 14, rh = (h - gap * (k - 1)) / k;
  let svg = `<svg width="${w}" height="${h}" style="position:absolute;inset:0">`;
  let labels = '';
  hs.forEach((t, i) => {
    const [x, y, bw, bh] = blocks[i], sx = (x + bw) * mw, sy = 10 + 34 + (y + bh / 2) * (mh - 34), ty = i * (rh + gap) + rh / 2;
    svg += `<path d="M${sx} ${sy} C${lx - 20} ${sy}, ${sx + 20} ${ty}, ${lx} ${ty}" stroke="${i % 2 ? P.b : P.a}" stroke-width="2.5" fill="none"/><circle cx="${sx}" cy="${sy}" r="5" fill="${i % 2 ? P.b : P.a}"/>`;
    labels += `<div style="position:absolute;left:${lx}px;top:${i * (rh + gap)}px;width:${lw}px;height:${rh}px;${cardCss(P, r)};display:flex;align-items:center;gap:14px;padding:0 20px">${num(i, P, 32, i % 2 ? P.b : P.a)}<div style="font:600 20px/1.2 Geist,sans-serif;color:${P.ink}">${esc(t)}</div></div>`;
  });
  return mock + svg + '</svg>' + labels;
};

const SIDE = { ladder: 1, cycle: 1, funnel: 1, checklist: 1, pyramid: 1, split: 0 };

function pickLayout(a, i) {
  const s = a.slug + ' ' + a.kw;
  if (/-vs-|\bvs\b/.test(s)) return 'compare';
  if (/funnel|lead-gen|conversion|booking/.test(s)) return 'funnel';
  if (/checklist|must-have|signs|mistakes|audit|launch/.test(s)) return 'checklist';
  if (/how-long|timeline|redesign|process|week/.test(s)) return 'timeline';
  if (/maintenance|update|cycle|content-calendar|workflow|repeat/.test(s)) return 'cycle';
  if (/anatomy|homepage|landing-page|about-page|page-design|website-design/.test(s)) return 'split';
  if (/foundation|basics|hierarchy|strategy|pillar|brand/.test(s)) return 'pyramid';
  if (/ideas|examples|tips|inspiration|features/.test(s)) return 'grid';
  const numbered = a.heads.filter((x) => /^(step\s*\d|\d+\.)/i.test(x)).length >= 3;
  const pool = numbered ? ['flow', 'ladder'] : ['mindmap', 'grid', 'flow', 'ladder', 'cycle', 'split', 'timeline', 'pyramid'];
  return pool[(i * 5 + hash(a.slug)) % pool.length];
}

const DECOR = [
  (P) => `<div style="position:absolute;right:-180px;top:-200px;width:560px;height:560px;border-radius:50%;background:${P.b};opacity:${P.dark ? .16 : .14}"></div><div style="position:absolute;left:-120px;bottom:-160px;width:340px;height:340px;border-radius:50%;border:40px solid ${P.a};opacity:.12"></div>`,
  (P) => `<div style="position:absolute;inset:0;background-image:radial-gradient(${P.ink} 1.4px, transparent 1.6px);background-size:26px 26px;opacity:.09"></div>`,
  (P) => `<div style="position:absolute;inset:0;background-image:linear-gradient(${P.ink} 1px,transparent 1px),linear-gradient(90deg,${P.ink} 1px,transparent 1px);background-size:48px 48px;opacity:.05"></div><div style="position:absolute;right:-80px;bottom:-120px;width:420px;height:420px;border-radius:50%;background:${P.a};opacity:.12"></div>`,
  (P) => `<div style="position:absolute;right:0;top:0;width:46%;height:100%;background:repeating-linear-gradient(-45deg, ${P.b} 0 2px, transparent 2px 22px);opacity:.08"></div>`,
  (P) => `<svg width="${W}" height="${H}" style="position:absolute;inset:0;opacity:.18"><path d="M-20 ${H * 0.8} C ${W * 0.3} ${H * 0.55}, ${W * 0.6} ${H * 1.05}, ${W + 20} ${H * 0.7}" stroke="${P.a}" stroke-width="60" fill="none"/><path d="M-20 ${H * 0.95} C ${W * 0.35} ${H * 0.75}, ${W * 0.65} ${H * 1.1}, ${W + 20} ${H * 0.85}" stroke="${P.b}" stroke-width="30" fill="none"/></svg>`,
];

function page(a, i) {
  const P = PAL[(i * 7 + 3) % PAL.length], layout = pickLayout(a, i), side = SIDE[layout], hsh = hash(a.slug);
  const r = [6, 14, 22, 18][hsh % 4], serifTitle = (hsh >>> 3) % 2 === 0, deco = DECOR[(i + (hsh >>> 5)) % DECOR.length](P);
  const title = esc(cap(a.kw));
  const tStyle = serifTitle ? `font:400 ${side ? 66 : 62}px/1 'Instrument Serif',serif;letter-spacing:-.01em` : `font:700 ${side ? 50 : 48}px/1.04 Geist,sans-serif;letter-spacing:-.035em`;
  const CAT = { local: 'Local business', coaches: 'For coaches', photographers: 'For photographers', seo: 'SEO & AI search', strategy: 'Website strategy', solar: 'Solar & energy', design: 'Web design', tech: 'Tech & tools' };
  const pill = `<span style="align-self:flex-start;display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border-radius:99px;background:${P.a};color:${P.onA};font:600 14px Geist,sans-serif;letter-spacing:.08em;text-transform:uppercase">${esc(CAT[a.key] || a.cat)}</span>`;
  const sub = `<div style="font:500 17px/1.4 Geist,sans-serif;color:${T(P)};margin-top:14px">${heads(a, 9).length} key ideas, explained visually</div>`;
  let head, box;
  if (side) {
    head = `<div style="position:absolute;left:60px;top:0;bottom:0;width:340px;display:flex;flex-direction:column;justify-content:center;gap:22px">${pill}<div style="${tStyle};color:${P.ink}">${title}</div>${sub}</div>`;
    box = { x: 450, y: 70, w: 700, h: 610 };
  } else {
    head = `<div style="position:absolute;left:60px;top:52px;right:60px;display:flex;align-items:flex-end;justify-content:space-between;gap:40px"><div style="display:flex;flex-direction:column;gap:18px;max-width:820px">${pill}<div style="${tStyle};color:${P.ink}">${title}</div></div></div>`;
    box = { x: 60, y: 238, w: 1080, h: 452 };
  }
  const body = L[layout](a, P, box.w, box.h, r);
  return { layout, pal: P.n, html: `<div style="position:relative;width:${W}px;height:${H}px;overflow:hidden;background:${P.bg}">${deco}${head}
    <div style="position:absolute;left:${box.x}px;top:${box.y}px;width:${box.w}px;height:${box.h}px">${body}</div>
    <div style="position:absolute;right:28px;bottom:20px;font:600 13px Geist,sans-serif;letter-spacing:.06em;color:${T(P)};opacity:.7">CODEBUNNY.NET</div></div>` };
}

(async () => {
  const only = process.argv.slice(2).filter((x) => !x.startsWith('--'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('http://localhost:8080/404.html');
  const used = {}, pals = {};
  let n = 0;
  for (const [i, a] of posts.entries()) {
    if (only.length && !only.includes(a.slug)) continue;
    const pg = page(a, i);
    used[pg.layout] = (used[pg.layout] || 0) + 1; pals[pg.pal] = (pals[pg.pal] || 0) + 1;
    await p.setContent(`<html><head><link rel="stylesheet" href="http://localhost:8080/assets/css/site.css"></head><body style="margin:0">${pg.html}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(40);
    await p.screenshot({ path: path.join(outDir, a.slug + '.png'), clip: { x: 0, y: 0, width: W, height: H } });
    n++;
  }
  console.log('diagrams rendered:', n, JSON.stringify(used), JSON.stringify(pals));
  await b.close();
})();

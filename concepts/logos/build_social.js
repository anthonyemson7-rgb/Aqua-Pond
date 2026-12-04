// Builds the social media kit in social/ from the logo SVGs in files/.
// Run from this folder: node build_social.js
// Each image is drawn in a page at its exact pixel size and screenshotted.
// Ripples spread out from the lily pad across the background, continuing the two rings in the mark.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const here = __dirname;
const out = path.join(here, 'social');
fs.mkdirSync(out, { recursive: true });
const svg = (f) => 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(here, 'files', f)).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(here, 'fonts', 'inter-latin-wght-normal.woff2')).toString('base64');

const DEEP = '#12291F', MINT = '#6FD3A0', GREEN = '#2E7D57';

// Logo geometry in SVG units: [file, viewBox w, viewBox h, mark centre x, mark centre y, mark unit scale]
const LOGO = {
  wide:    ['aquapond-logo-reversed.svg', 256, 64, 32, 32, 1],
  stacked: ['aquapond-logo-stacked-reversed.svg', 182, 158, 91, 48, 1.5],
  mark:    ['aquapond-mark-reversed.svg', 64, 64, 32, 32, 1],
  markLight: ['aquapond-mark-colour.svg', 64, 64, 32, 32, 1],
  wideLight: ['aquapond-logo-colour.svg', 256, 64, 32, 32, 1],
};

// Ripples: the mark's rings sit at r=22 and r=29. Carry on outwards, wider apart and fading, like rings on water.
function ripples(cx, cy, unit, W, H, colour, start = 40, maxOpacity = 0.13) {
  const far = Math.hypot(Math.max(cx, W - cx), Math.max(cy, H - cy));
  let s = '';
  for (let r = start, i = 0; r * unit < far; r += 12, i++) {
    const o = Math.max(0.03, maxOpacity - i * 0.014);
    s += `<circle cx="${cx}" cy="${cy}" r="${(r * unit).toFixed(1)}" fill="none" stroke="${colour}" stroke-opacity="${o.toFixed(3)}" stroke-width="${(2.5 * unit).toFixed(1)}"/>`;
  }
  return `<svg width="${W}" height="${H}" style="position:absolute;inset:0">${s}</svg>`;
}

// A design: logo kind, its width in px, its top-left, optional url line and background.
function page({ W, H, kind, lw, x, y, url, urlSize, bg = DEEP, ring = MINT, rings = true, transparent = false }) {
  const [file, vw, vh, mx, my, ms] = LOGO[kind];
  const k = lw / vw, lh = vh * k;
  if (x === 'c') x = (W - lw) / 2;
  if (y === 'c') y = (H - lh - (url ? urlSize * 2.2 : 0)) / 2;
  const cx = x + mx * k, cy = y + my * k, unit = ms * k;
  const urlHtml = url
    ? `<div style="position:absolute;left:0;right:0;top:${y + lh + urlSize * 1.1}px;text-align:${kind === 'wide' ? 'left' : 'center'};${kind === 'wide' ? `left:${x + 82 * k}px;` : ''}font:600 ${urlSize}px/1 Inter;letter-spacing:.01em;color:${MINT}">aquapond.co.uk</div>`
    : '';
  return `<!doctype html><html><head><style>@font-face{font-family:Inter;font-weight:100 900;src:url(${font}) format("woff2")}
html,body{margin:0;width:${W}px;height:${H}px;overflow:hidden;background:${transparent ? 'transparent' : bg}}</style></head><body>
${rings ? ripples(cx, cy, unit, W, H, ring) : ''}
<img src="${svg(file)}" style="position:absolute;left:${x}px;top:${y}px;width:${lw}px;height:${lh}px">${urlHtml}</body></html>`;
}

const items = [
  // Profile pictures: platforms crop to a circle, so the mark stays inside the middle 70%. No background ripples: it is shown small.
  ['profile-picture-dark-1080.png', { W: 1080, H: 1080, kind: 'mark', lw: 700, x: 'c', y: 'c', rings: false }],
  ['profile-picture-light-1080.png', { W: 1080, H: 1080, kind: 'markLight', lw: 700, x: 'c', y: 'c', bg: '#FFFFFF', rings: false }],
  // Covers and banners. Profile pictures sit over the bottom-left on LinkedIn and X, so the logo stays clear of it.
  ['facebook-cover-1640x624.png', { W: 1640, H: 624, kind: 'wide', lw: 820, x: 'c', y: 'c', url: true, urlSize: 34 }],
  ['x-twitter-header-1500x500.png', { W: 1500, H: 500, kind: 'wide', lw: 720, x: 'c', y: 'c', url: true, urlSize: 30 }],
  ['linkedin-company-cover-1128x191.png', { W: 1128, H: 191, kind: 'wide', lw: 440, x: 600, y: 'c' }],
  ['linkedin-personal-banner-1584x396.png', { W: 1584, H: 396, kind: 'wide', lw: 720, x: 760, y: 'c', url: true, urlSize: 28 }],
  ['youtube-banner-2560x1440.png', { W: 2560, H: 1440, kind: 'wide', lw: 1100, x: 'c', y: 'c', url: true, urlSize: 44 }],
  ['google-business-cover-1024x576.png', { W: 1024, H: 576, kind: 'wide', lw: 640, x: 'c', y: 'c', url: true, urlSize: 26 }],
  // Posts and stories.
  ['instagram-facebook-post-1080x1350.png', { W: 1080, H: 1350, kind: 'stacked', lw: 640, x: 'c', y: 'c', url: true, urlSize: 40 }],
  ['instagram-facebook-square-post-1080x1080.png', { W: 1080, H: 1080, kind: 'stacked', lw: 580, x: 'c', y: 'c', url: true, urlSize: 36 }],
  ['story-1080x1920.png', { W: 1080, H: 1920, kind: 'stacked', lw: 700, x: 'c', y: 'c', url: true, urlSize: 44 }],
  // Email signature: the colour logo on a transparent background, at 1x and 2x (for sharp screens).
  ['email-signature-600x150.png', { W: 600, H: 150, kind: 'wideLight', lw: 600, x: 0, y: 0, rings: false, transparent: true }],
  ['email-signature-1200x300.png', { W: 1200, H: 300, kind: 'wideLight', lw: 1200, x: 0, y: 0, rings: false, transparent: true }],
];

(async () => {
  const b = await chromium.launch();
  for (const [name, d] of items) {
    const p = await b.newPage({ viewport: { width: d.W, height: d.H }, deviceScaleFactor: 1 });
    await p.setContent(page(d));
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(out, name), omitBackground: !!d.transparent });
    await p.close();
    console.log(name);
  }
  await b.close();
})();

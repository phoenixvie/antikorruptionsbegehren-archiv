// Erzeugt site-src/assets/social-card.png (1200×630) und apple-touch-icon.png (180×180)
// Aufruf: node tools/make_social_card.js
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const A = path.join(__dirname, '..', 'site-src', 'assets');
const font = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(A, 'fonts', f)).toString('base64');
const icons = fs.readFileSync(path.join(__dirname, '..', 'site-src', 'icons.py'), 'utf8');
const hero = icons.split("HERO = f'''")[1].split("'''")[0]
  .replace(/\{S\}/g, 'stroke="#111" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"')
  .replace(/\{(BLUE)\}/g, '#5cbfeb').replace(/\{(RED)\}/g, '#e2564f').replace(/\{(WHITE)\}/g, '#ffffff').replace(/\{(SHADOW)\}/g, '#e3e3e3');
const css = `@font-face{font-family:M;src:url(${font('montserrat-latin-wght-normal.woff2')})}@font-face{font-family:O;src:url(${font('open-sans-latin-wght-normal.woff2')})}
*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#f2f2f2;font-family:O;color:#111;position:relative;overflow:hidden}`;
const card = `<style>${css}
.bar{position:absolute;left:0;right:0;bottom:0;height:14px;background:linear-gradient(90deg,#5cbfeb 0 50%,#e2564f 50%)}
.l{position:absolute;left:72px;top:70px;width:640px}.k{font:600 22px M;letter-spacing:.08em;text-transform:uppercase;color:#555}
h1{font:700 74px/1.04 M;margin:22px 0 26px;letter-spacing:-.02em}p{font-size:28px;line-height:1.4;color:#333}
.s{display:flex;gap:34px;margin-top:34px;font:700 34px M}.s span{display:block;font:400 18px O;color:#555;margin-top:4px}
.r{position:absolute;right:50px;top:95px;width:440px}</style>
<div class="l"><div class="k">Inoffizielles Archiv · 2021–2026</div><h1>Antikorruptions&shy;begehren</h1>
<p>Rechtsstaat &amp; Anti-Korruptionsvolksbegehren: alle Forderungen, Parteien-Check, Bilanz.</p>
<div class="s"><div>72<span>Forderungen</span></div><div>307.629<span>Unterschriften</span></div><div>5 Parteien<span>im Check</span></div></div></div>
<div class="r">${hero}</div><div class="bar"></div>`;
const fav = fs.readFileSync(path.join(A, 'favicon.svg'), 'utf8');
const touch = `<style>*{margin:0}body{width:180px;height:180px;background:#f2f2f2;display:grid;place-items:center}svg{width:140px;height:140px}</style>${fav}`;
(async () => {
  const b = await chromium.launch();
  let p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(card); await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(A, 'social-card.png') });
  p = await b.newPage({ viewport: { width: 180, height: 180 } });
  await p.setContent(touch); await p.screenshot({ path: path.join(A, 'apple-touch-icon.png') });
  await b.close(); console.log('ok');
})();

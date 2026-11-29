// node render.cjs <html> <outdir> <breite> <höhe> [fps] [zeiten-kommagetrennt]
// Ohne Zeiten: alle Einzelbilder (JPEG) für die gesamte Länge; mit Zeiten: Standbilder (PNG).
// NOCAP=1 blendet die Untertitel aus (für das Vorschaubild).
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [file, out, w, h, fpsArg, times] = process.argv.slice(2); const fps = parseFloat(fpsArg || '25');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.goto('file://' + path.resolve(file)); await p.evaluate(() => document.fonts.ready);
  if (process.env.NOCAP) await p.evaluate(() => { window.nocap = true; });
  const total = await p.evaluate(() => window.total);
  const list = times ? times.split(',').map(Number) : Array.from({ length: Math.ceil(total * fps) }, (_, i) => i / fps);
  for (let i = 0; i < list.length; i++) {
    await p.evaluate(t => window.seek(t), list[i]);
    const name = times ? `${out}/st-${list[i]}.png` : `${out}/${String(i).padStart(5, '0')}.jpg`;
    await p.screenshot(times ? { path: name } : { path: name, type: 'jpeg', quality: 90 });
  }
  await b.close(); console.log('frames', list.length, 'total', total);
})();

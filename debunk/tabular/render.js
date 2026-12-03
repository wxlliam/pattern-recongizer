// Render-check a tabular report: node render.js <report.html> <outdir>
// Screenshots at 1200 and 390 px, light and dark; console errors; horizontal scroll; SVG text contrast.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [file, outdir] = process.argv.slice(2);
  const browser = await chromium.launch();
  const res = [];
  for (const width of [1200, 390]) {
    for (const scheme of ['light', 'dark']) {
      const ctx = await browser.newContext({ viewport: { width, height: 900 }, colorScheme: scheme });
      const page = await ctx.newPage();
      const errs = [];
      page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.text()); });
      page.on('pageerror', e => errs.push(String(e)));
      await page.goto('file://' + path.resolve(file));
      const m = await page.evaluate(() => {
        const d = document.documentElement;
        const wide = [...document.querySelectorAll('body *')].filter(e => {
          const r = e.getBoundingClientRect(); return r.right > window.innerWidth + 1 && !e.closest('.scroll');
        }).slice(0, 5).map(e => e.tagName + '.' + e.className + ':' + Math.round(e.getBoundingClientRect().right));
        const bg = getComputedStyle(document.body).backgroundColor;
        const t = document.querySelector('svg text');
        const fill = t ? getComputedStyle(t).fill : null;
        const minFont = [...document.querySelectorAll('figure svg')].map(s => s.getBoundingClientRect().width / s.viewBox.baseVal.width * 11);
        return { scrollW: d.scrollWidth, clientW: d.clientWidth, wide, bg, svgTextFill: fill,
                 svgFontPx: minFont.length ? Math.min(...minFont).toFixed(1) : null, figs: minFont.length };
      });
      const shot = path.join(outdir, `rep-${width}-${scheme}.png`);
      await page.screenshot({ path: shot, fullPage: true });
      // also a viewport shot at the first figure
      const fig = await page.$('figure');
      if (fig) await fig.screenshot({ path: path.join(outdir, `fig-${width}-${scheme}.png`) });
      res.push({ width, scheme, errs, ...m, hscroll: m.scrollW > m.clientW });
      await ctx.close();
    }
  }
  console.log(JSON.stringify(res, null, 1));
  await browser.close();
})();

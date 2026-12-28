// Turns the SVG diagrams into PNG files and one PDF. Needs Playwright with Chromium.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const at = (name) => path.join(__dirname, name);
const names = fs.readdirSync(__dirname).filter((f) => /^\d.*\.svg$/.test(f)).sort();

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
  const svgs = names.map((n) => fs.readFileSync(at(n), 'utf8'));
  for (const [i, svg] of svgs.entries()) {
    await page.setContent(`<style>body{margin:0}svg{width:1280px;height:800px;display:block}</style>${svg}`);
    await page.screenshot({ path: at(names[i].replace('.svg', '.png')) });
  }
  await page.setContent(`<style>@page{size:320mm 200mm;margin:0}body{margin:0}section{break-after:page;height:199.8mm;overflow:hidden}
    section:last-child{break-after:auto}</style>${svgs.map((s) => `<section>${s}</section>`).join('')}`);
  await page.pdf({ path: at('advmax-wiring-diagrams.pdf'), preferCSSPageSize: true, printBackground: true });
  await browser.close();
})();

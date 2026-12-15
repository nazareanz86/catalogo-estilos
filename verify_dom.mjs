import { chromium } from 'playwright';
import fs from 'fs';

const filePath = 'file:///Users/nazmini/Documents/catalogo-estilos/catalogo.html';

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

await page.goto(filePath, { waitUntil: 'networkidle' });

// Wait for DOM to be fully ready
await page.waitForTimeout(3000);
await page.evaluate(() => {
  window.scrollTo(0, document.body.scrollHeight);
});
await page.evaluate(() => {
  window.scrollTo(0, document.body.scrollHeight);
});

const results = await page.evaluate(() => {
  const getRect = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return { found: false };
    const r = el.getBoundingClientRect();
    const cs = window.getComputedStyle(el);
    return {
      found: true,
      x: Math.round(r.x),
      y: Math.round(r.y),
      width: Math.round(r.width),
      height: Math.round(r.height),
      display: cs.display,
      gridTemplateColumns: cs.gridTemplateColumns,
      maxHeight: cs.maxHeight,
      height: Math.round(r.height),
      overflow: cs.overflow,
      className: el.className,
      id: el.id,
      innerHTML: el.innerHTML.substring(0, 200)
    };
  };

  const getChildren = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return [];
    return Array.from(el.children).map(c => ({
      tag: c.tagName,
      className: c.className,
      id: c.id,
      text: c.textContent?.substring(0, 80),
      display: window.getComputedStyle(c).display,
      rect: c.getBoundingClientRect()
    }));
  };

  return {
    scannerRef: getRect('#scanner-ref'),
    comboPanel: getRect('#font-combo-panel'),
    topToolsGrid: getRect('.top-tools-grid'),
    gridArtisticos: getRect('#grid-artisticos'),
    explGrid: getRect('main > section:nth-of-type(3) > div[style*="grid"]'), // explanatory grid
    card1: getRect('#grid-artisticos > div:first-child, [data-style="1"]'),
    card2: getRect('#grid-artisticos > div:nth-child(2), [data-style="2"]'),
    card11: getRect('#grid-artisticos > div:nth-child(11), [data-style="11"]'),
    card12: getRect('#grid-artisticos > div:nth-child(12), [data-style="12"]'),
    topToolsGridChildren: getChildren('.top-tools-grid'),
    scannerRefChildren: getChildren('#scanner-ref'),
    comboPanelChildren: getChildren('#font-combo-panel')
  };
});

console.log('=== DOM INSPECTION RESULTS ===');
console.log(JSON.stringify(results, null, 2));

// Verification checks
const checks = {
  comboPanelHeight: results.comboPanel.found && results.comboPanel.height > 300,
  comboPanelRight: results.comboPanel.found && results.comboPanel.x > 700,
  card1Width: results.card1.found && results.card1.width < 350,
  card2Width: results.card2.found && results.card2.width < 350,
  card12Width: results.card12.found && results.card12.width < 350,
  gridArtisticosGrid: results.gridArtisticos.found && results.gridArtisticos.gridTemplateColumns?.includes('minmax'),
  topToolsGridGrid: results.topToolsGrid.found && results.topToolsGrid.gridTemplateColumns?.includes('minmax')
};

console.log('\n=== VERIFICATION CHECKS ===');
console.log(JSON.stringify(checks, null, 2));

const allPassed = Object.values(checks).every(v => v === true);
console.log('\n=== ALL CHECKS PASSED:', allPassed, '===');

await browser.close();

if (!allPassed) {
  process.exit(1);
}
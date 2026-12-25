// Opens the published report in a headless browser and saves a picture of every page.
// Usage: node look_at_report.mjs <file from "metal_shop.py embed"> <output folder>
// It uses Power BI's embed token for development testing, so a "free trial" bar shows on top. Prints no ids.
import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { mkdirSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const [, , file, out] = process.argv;
const embed = JSON.parse(readFileSync(file, 'utf8'));
const client = readFileSync(createRequire(import.meta.url).resolve('powerbi-client/dist/powerbi.min.js'), 'utf8');
mkdirSync(out, { recursive: true });
const html = '<!doctype html><style>body{margin:0;background:#fcfbf7}#r{width:1280px;height:760px}iframe{border:0}</style><div id="r"></div><script src="/client.js"></script>';
const server = createServer((q, a) => { a.setHeader('content-type', q.url === '/client.js' ? 'text/javascript' : 'text/html'); a.end(q.url === '/client.js' ? client : html); }).listen(0);
const browser = await chromium.launch();
const tab = await browser.newPage({ viewport: { width: 1280, height: 760 }, deviceScaleFactor: 1.5 });
let bad = 0;
for (const [i, [page, name]] of embed.pages.entries()) {
  await tab.goto(`http://localhost:${server.address().port}/`);
  const errors = await tab.evaluate(({ embed, page }) => new Promise((done) => {
    const errors = [];
    const report = window.powerbi.embed(document.getElementById('r'), { type: 'report', tokenType: 1, accessToken: embed.token, embedUrl: embed.embedUrl, id: embed.id, pageName: page,
      settings: { panes: { filters: { visible: false }, pageNavigation: { visible: false } }, layoutType: 0 } });
    report.on('error', (e) => errors.push(`${e.detail?.message}: ${e.detail?.detailedMessage ?? ''}`));
    report.on('rendered', () => setTimeout(() => done(errors), 4000));
    setTimeout(() => done([...errors, 'not rendered in 90 seconds']), 90000);
  }), { embed, page });
  const words = (await Promise.all(tab.frames().map((f) => f.evaluate(() => document.body?.innerText ?? '').catch(() => '')))).join('\n');
  for (const m of new Set(words.match(/(Can.t display|See details|Error fetching|Something.s wrong|couldn.t load)[^\n]*/g) ?? [])) errors.push(m);
  await tab.screenshot({ path: `${out}/${i + 1}-${name.replace(/\W+/g, '-').toLowerCase()}.png` });
  console.log(`${name}: ${errors.length ? errors.join(' | ').replace(/[0-9a-f]{8}-[0-9a-f-]{27}/g, '<id>') : 'fine'}`); bad += errors.length;
}
await browser.close(); server.close();
process.exitCode = bad ? 1 : 0;

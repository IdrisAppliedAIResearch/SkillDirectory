#!/usr/bin/env node
// Still frames of a motion deck: every slide's end frame (reduced motion, 2x) as a PNG, and optionally a PDF with one 16:9 page
// per slide. For reviewing a deck slide by slide, and for sharing a document version of it.
//   node snap.mjs <deck.html> <outdir> [--pdf out.pdf] [--slides=1,3]
// A scene can set stage.still = () => {...} to pose its slide for the capture (an audio slide seeked to its outcome, say).
// Needs Playwright (playwright, playwright-core or @playwright/test, local or global) and a Chromium: Playwright's own
// (npx playwright install chromium), an installed Google Chrome, or one named by CHROME_PATH.
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { existsSync, mkdirSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , file, outDir, ...rest] = process.argv;
if (!file || !outDir) { console.error('usage: node snap.mjs <deck.html> <outdir> [--pdf out.pdf] [--slides=1,3]'); process.exit(1); }
const pdfAt = rest.indexOf('--pdf'), pdfOut = pdfAt >= 0 ? resolve(rest[pdfAt + 1]) : null;
const pick = (rest.find((a) => a.startsWith('--slides=')) || '').slice(9).split(',').filter(Boolean).map(Number);

// ---- find Playwright: next to the deck's working directory, then the global npm root
const req = createRequire(import.meta.url);
const roots = [join(process.cwd(), 'node_modules')];
try { roots.push(execSync('npm root -g', { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim()); } catch {}
let chromium = null;
for (const r of roots) for (const dir of ['playwright', 'playwright-core', '@playwright/test', '@playwright/mcp/node_modules/playwright-core']) {
  if (chromium || !existsSync(join(r, dir))) continue;
  try { chromium = req(join(r, dir)).chromium; } catch {}
}
if (!chromium) { console.error('Playwright not found. Install it: npm i -g playwright && npx playwright install chromium'); process.exit(1); }

// ---- find a browser: Playwright's default, CHROME_PATH, the newest Chromium in Playwright's cache, or an installed Chrome
const cached = () => {
  const names = new Set(['chrome-headless-shell', 'Chromium', 'chrome', 'Google Chrome for Testing']);
  const found = [];
  const walk = (d, depth) => {
    if (depth > 5) return;
    let items = []; try { items = readdirSync(d); } catch { return; }
    for (const n of items) {
      const p = join(d, n); let s; try { s = statSync(p); } catch { continue; }
      if (s.isDirectory()) walk(p, depth + 1); else if (names.has(n) && s.mode & 0o111) found.push(p);
    }
  };
  for (const c of [join(homedir(), 'Library/Caches/ms-playwright'), join(homedir(), '.cache/ms-playwright')]) walk(c, 0);
  return found.sort().reverse();
};
const tries = [{}, ...(process.env.CHROME_PATH ? [{ executablePath: process.env.CHROME_PATH }] : []), ...cached().map((executablePath) => ({ executablePath })), { channel: 'chrome' }];
let browser = null, lastErr = null;
for (const opt of tries) { try { browser = await chromium.launch(opt); break; } catch (e) { lastErr = e; } }
if (!browser) { console.error('No browser could start:', lastErr?.message?.split('\n')[0]); process.exit(1); }

// ---- capture
mkdirSync(outDir, { recursive: true });
const page = await (await browser.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2, reducedMotion: 'reduce' })).newPage();
const errors = []; page.on('pageerror', (e) => errors.push(e.message));
await page.goto(pathToFileURL(resolve(file)).href); await page.waitForTimeout(1500);
await page.addStyleTag({ content: '.progress { display: none !important; }' });
const n = await page.evaluate(() => document.querySelectorAll('section[data-slide]').length);
const shots = [];
for (let i = 0; i < n; i += 1) {
  if (pick.length && !pick.includes(i + 1)) continue;
  await page.evaluate((k) => { if (window.motionDeck) window.motionDeck.go(k, true); else { const d = document.getElementById('deck'); d.scrollTo({ left: k * d.clientWidth, behavior: 'instant' }); } }, i);
  await page.waitForTimeout(1600);
  const posed = await page.evaluate((k) => { const st = window.motionDeck && window.motionDeck.stages[k]; if (st && st.still) { st.still(); return true; } return false; }, i);
  if (posed) await page.waitForTimeout(400);
  const path = resolve(outDir, `slide-${String(i + 1).padStart(2, '0')}.png`);
  await page.screenshot({ path }); shots.push(path);
}
if (pdfOut) {
  const html = `<!doctype html><html><head><style>@page{size:1600px 900px;margin:0}html,body{margin:0}img{display:block;width:1600px;height:900px;break-after:page}</style></head><body>${shots.map((s) => `<img src="${pathToFileURL(s).href}">`).join('')}</body></html>`;
  const doc = resolve(outDir, 'pages.html'); writeFileSync(doc, html);
  const p2 = await browser.newPage();
  await p2.goto(pathToFileURL(doc).href); await p2.waitForTimeout(800);
  await p2.pdf({ path: pdfOut, width: '1600px', height: '900px', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
}
console.log(JSON.stringify({ slides: shots.length, pdf: pdfOut, errors }));
await browser.close();

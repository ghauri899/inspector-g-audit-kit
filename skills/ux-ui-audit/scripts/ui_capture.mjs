#!/usr/bin/env node
/**
 * ui_capture.mjs - screenshots and quick layout checks of a running web app, for the ux-ui-audit skill.
 *
 * Usage:
 *   node ui_capture.mjs --base http://localhost:3000 --pages /,/login,/dashboard --out audit-output/evidence/ui
 *        [--project <project root>] [--storage auth.json] [--widths 375,768,1440] [--schemes light,dark]
 *        [--chrome /path/to/chrome]   (use an installed Chrome instead of Playwright's own browser)
 *
 * - Uses Playwright from the audited project (node_modules) or a global install. It does not install anything.
 * - --storage: a Playwright storageState file for a logged-in TEST account (create it yourself; never use real
 *   customer accounts). Without it, protected pages will show the login screen.
 * - Writes PNG screenshots and ui-report.md with per page: HTTP status, console errors, horizontal overflow,
 *   tap targets smaller than 24x24 px, images without alt, and page title.
 * - Read-only: only loads pages. Never clicks buttons or submits forms.
 * - Only point it at local or staging URLs the user approved.
 */
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';

const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, arr) => {
  if (a.startsWith('--')) acc.push([a.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : 'true']);
  return acc;
}, []));
if (!args.base || args.help) {
  console.log('Usage: node ui_capture.mjs --base <url> --pages /,/login --out <dir> [--project <dir>] [--storage auth.json] [--widths 375,768,1440] [--schemes light,dark]');
  process.exit(args.help ? 0 : 1);
}
const out = path.resolve(args.out || 'audit-output/evidence/ui');
const pages = (args.pages || '/').split(',').map(s => s.trim()).filter(Boolean);
const widths = (args.widths || '375,768,1440').split(',').map(Number);
const schemes = (args.schemes || 'light,dark').split(',');

let playwright;
for (const base of [args.project && path.join(path.resolve(args.project), 'package.json'), path.join(process.cwd(), 'package.json'), import.meta.url]) {
  if (!base) continue;
  try { playwright = createRequire(base)('playwright'); break; } catch {}
  try { playwright = createRequire(base)('@playwright/test'); break; } catch {}
  try { playwright = createRequire(base)('playwright-core'); break; } catch {}
}
if (!playwright) {
  console.error('Playwright not found in the project or globally. Ask the user before installing it (npm i -D playwright && npx playwright install chromium).');
  process.exit(2);
}

fs.mkdirSync(out, { recursive: true });
const browser = await playwright.chromium.launch(args.chrome ? { executablePath: args.chrome } : {});
const rows = [];
for (const scheme of schemes) {
  for (const w of widths) {
    const ctx = await browser.newContext({
      viewport: { width: w, height: w < 600 ? 812 : 900 }, colorScheme: scheme,
      deviceScaleFactor: 1, ...(args.storage ? { storageState: args.storage } : {}),
    });
    for (const p of pages) {
      const page = await ctx.newPage();
      const errors = [];
      page.on('console', m => { if (m.type() === 'error') errors.push(m.text().slice(0, 160)); });
      page.on('pageerror', e => errors.push(String(e).slice(0, 160)));
      let status = '-';
      try {
        const res = await page.goto(new URL(p, args.base).toString(), { waitUntil: 'networkidle', timeout: 30000 });
        status = res ? res.status() : '-';
      } catch (e) { errors.push('navigation: ' + String(e).slice(0, 120)); }
      const m = await page.evaluate(() => {
        const de = document.documentElement;
        const small = [...document.querySelectorAll('a,button,input,select,textarea,[role=button],[onclick]')]
          .filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && (r.width < 24 || r.height < 24); })
          .slice(0, 8).map(el => (el.innerText || el.getAttribute('aria-label') || el.tagName).trim().slice(0, 30));
        return {
          title: document.title,
          overflow: de.scrollWidth - de.clientWidth,
          small, smallCount: small.length,
          imgNoAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length,
          lang: de.getAttribute('lang') || '',
        };
      }).catch(() => ({ title: '', overflow: 0, small: [], smallCount: 0, imgNoAlt: 0, lang: '' }));
      const name = `${(p.replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '') || 'home')}-${w}-${scheme}.png`;
      await page.screenshot({ path: path.join(out, name), fullPage: true }).catch(() => {});
      rows.push({ p, w, scheme, status, name, errors, ...m });
      await page.close();
    }
    await ctx.close();
  }
}
await browser.close();

let md = `# UI capture: ${args.base}\n\nRead every screenshot. Numbers below are leads.\n\n| Page | Width | Scheme | Status | Title | Horizontal overflow px | Tap targets < 24px | Images without alt | Console errors | Screenshot |\n|---|---|---|---|---|---|---|---|---|---|\n`;
for (const r of rows) {
  md += `| ${r.p} | ${r.w} | ${r.scheme} | ${r.status} | ${(r.title || '').replace(/\|/g, '/')} | ${r.overflow > 0 ? '**' + r.overflow + '**' : 0} | ${r.smallCount ? r.smallCount + ' (' + r.small.join(', ').replace(/\|/g, '/') + ')' : 0} | ${r.imgNoAlt} | ${r.errors.length} | ${r.name} |\n`;
}
const errs = rows.filter(r => r.errors.length);
if (errs.length) {
  md += `\n## Console errors\n`;
  for (const r of errs) md += `- ${r.p} @ ${r.w}px ${r.scheme}: ${r.errors.slice(0, 3).join(' / ').replace(/\n/g, ' ')}\n`;
}
fs.writeFileSync(path.join(out, 'ui-report.md'), md);
console.log(`Wrote ${rows.length} screenshots and ${path.join(out, 'ui-report.md')}`);

// Previews of the GitHub profile from its README as it is, turned into HTML by GitHub itself, in a page that imitates the
// profile: dark, light, a phone, and a reader who asks for less motion. Prints what each preview loaded.
// Usage: node preview.mjs <sport-extract frontend dir> <profile repo dir> <out dir>
import { execFileSync } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [frontend, repo, out] = process.argv.slice(2);
const { chromium } = await import(pathToFileURL(path.join(frontend, 'node_modules', 'playwright-core', 'index.mjs')).href);
const source = await readFile(path.join(repo, 'README.md'), 'utf-8');
const html = execFileSync('gh', ['api', 'markdown', '--input', '-'], { input: JSON.stringify({ text: source, mode: 'markdown' }), encoding: 'utf-8' });
// This service wraps the image of a <picture> in a link, which hides its sources; the page of a repository does not.
const readme = html.replace(/<a [^>]*>(<img [^>]*>)<\/a>(?=\s*<\/picture>)/g, '$1').replace(/(src|srcset|href)="assets\//g, (_, attribute) => `${attribute}="${pathToFileURL(path.join(repo, 'assets')).href}/`);
const page = theme => {
  const c = theme === 'dark'
    ? { bg: '#0d1117', line: '#3d444d', text: '#f0f6fc', muted: '#9198a1', link: '#4493f8', avatar: '#212830' }
    : { bg: '#ffffff', line: '#d1d9e0', text: '#1f2328', muted: '#59636e', link: '#0969da', avatar: '#eaeef2' };
  return `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>
body { margin: 0; background: ${c.bg}; color: ${c.text}; font: 16px/1.5 -apple-system, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }
.wrap { display: flex; gap: 24px; padding: 32px; width: 1216px; margin: 0 auto; }
aside { width: 296px; flex: none; font-size: 14px; }
.avatar { width: 296px; height: 296px; border-radius: 50%; background: ${c.avatar}; box-sizing: border-box; border: 1px solid ${c.line}; }
aside h1 { font-size: 24px; margin: 16px 0 0; } aside .login { color: ${c.muted}; font-size: 20px; font-weight: 300; }
main { flex: 1; min-width: 0; }
.box { border: 1px solid ${c.line}; border-radius: 6px; padding: 24px; }
.file { font: 12px ui-monospace, Consolas, monospace; margin-bottom: 16px; }
.box img { max-width: 100%; box-sizing: content-box; }
.box p { margin: 0 0 16px; } .box p:last-child { margin: 0; } .box h3 { font-size: 20px; font-weight: 600; line-height: 1.25; margin: 24px 0 16px; }
.box a { color: ${c.link}; text-decoration: underline; } .box .anchor { display: none; }
@media (max-width: 767px) { .wrap { display: block; width: auto; padding: 16px; } aside { display: none; } .box { padding: 24px; } }
</style><div class="wrap"><aside><div class="avatar"></div><h1>Lucas Remery</h1><div class="login">ThaoK31</div>
<p>Full-stack developer · Master's student at Ynov · Work-study at SII</p></aside>
<main><div class="box"><div class="file">ThaoK31 / README.md</div>${readme}</div></main></div>`;
};

// A page of its own on disk: a page made from a string may not read local files (the images).
for (const theme of ['dark', 'light']) await writeFile(path.join(out, `preview-${theme}.html`), page(theme), 'utf-8');
const views = [['dark', 'dark', 1280, 'no-preference'], ['light', 'light', 1280, 'no-preference'], ['mobile-dark', 'dark', 390, 'no-preference'],
  ['mobile-light', 'light', 390, 'reduce'], ['still', 'dark', 1280, 'reduce']];
const browser = await chromium.launch();
// The setting of the browser itself: the one that a page emulates does not reach the images drawn in SVG.
const calm = await chromium.launch({ args: ['--force-prefers-reduced-motion'] });
await Promise.all(views.map(async ([name, colorScheme, width, reducedMotion]) => {
  const tab = await (reducedMotion === 'reduce' ? calm : browser).newPage({ viewport: { width, height: 3600 }, deviceScaleFactor: width < 600 ? 3 : 1.5, colorScheme, reducedMotion });
  await tab.goto(pathToFileURL(path.join(out, `preview-${colorScheme}.html`)).href);
  await tab.waitForTimeout(reducedMotion === 'reduce' ? 800 : 7500); // every picture has played once
  const loaded = await tab.locator('.box img').evaluateAll(images => images.map(image => `${image.currentSrc.split('/').pop()} ${image.naturalWidth ? Math.round(image.width) : 'MISSING'}`));
  await tab.locator('main').screenshot({ path: path.join(out, `preview-${name}.png`) });
  console.log(`${name}: ${loaded.join(', ')}`);
}));
await Promise.all([browser.close(), calm.close()]);

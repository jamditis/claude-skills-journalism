// Renders docs/<page>/og-image.png, the 1200x630 picture that link previews use.
//
// The title and description come from the page's own Open Graph tags, so edit
// the page and render again. CARDS holds only what the page does not state.
//
// Usage: node scripts/render-preview-images.mjs [page ...]
// Set CHROMIUM_PATH to use a Chromium other than Playwright's own download.

import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const DOCS = fileURLToPath(new URL('../docs', import.meta.url));
const CARDS = {
  'agent-fleet-coordinator': {
    kind: 'Operations skill', group: 'Newsroom agent ops',
    accent: '#c67b3c', light: '#f3c49a', paper: '#17231f', deep: '#0d1412',
  },
  'create-capture-tutorial': {
    kind: 'Video skill', group: 'Video toolkit',
    accent: '#4f46e5', light: '#c7d2fe', paper: '#151626', deep: '#0b0c13',
  },
  'web-design-picker': {
    kind: 'Design and production skill', group: 'Agent skills',
    accent: '#e85d04', light: '#ffc299', paper: '#12355b', deep: '#0a1626',
  },
};

const FONTS = 'https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,700;1,9..144,900&family=Plus+Jakarta+Sans:wght@400;600&display=block';

function shell(css, body) {
  return `<!doctype html><link rel="stylesheet" href="${FONTS}"><style>
    *{box-sizing:border-box;margin:0}
    body{width:1200px;height:630px;position:relative;overflow:hidden;font-family:"Plus Jakarta Sans"}
    h1{font-family:Fraunces}
    ${css}</style>${body}`;
}

function skillCard({ title, description }, { kind, group, accent, light, paper, deep }) {
  return shell(`
    body{background:linear-gradient(145deg,${paper},${deep} 60%);border-top:7px solid ${accent};padding:65px 80px;color:#fffdf7}
    .grid{position:absolute;inset:0;background:linear-gradient(#ffffff0d 1px,transparent 1px) 0 65px/72px 72px,linear-gradient(90deg,#ffffff0d 1px,transparent 1px)/72px 72px;mask:linear-gradient(120deg,transparent 35%,#000)}
    .ring{position:absolute;left:1070px;top:78px;border:1px solid ${accent}55;border-radius:50%;translate:-50% -50%}
    .kind{display:inline-block;padding:7px 16px;border:1px solid ${accent};border-radius:20px;background:${accent}26;color:${light};font-size:17px;font-weight:600}
    h1{font-size:84px;font-weight:700;font-variation-settings:"opsz" 48;line-height:1;letter-spacing:-.04em;margin:31px 0 28px}
    .about{max-width:660px;font-size:27px;line-height:37px;color:#fffdf7c4}
    footer{position:absolute;right:80px;bottom:73px;display:flex;gap:24px;align-items:baseline;font-size:16px;color:#fffdf799}
    footer b{font-family:"Liberation Mono",monospace;font-size:15px;color:${light}}`,
  `<div class="grid"></div>${[214, 346, 480].map((d) => `<div class="ring" style="width:${d}px;height:${d}px"></div>`).join('')}
    <p class="kind">${kind}</p><h1>${title}</h1><p class="about">${description}</p>
    <footer><span>${group}</span><b>skills.amditis.tech</b></footer>`);
}

function homeCard() {
  return shell(`
    body{background:#ede6d4;color:#121212;padding:80px}
    .kind{font-size:11px;font-weight:600;letter-spacing:.4em;color:#121212b3}
    h1{font-size:100px;font-weight:300;line-height:.88;letter-spacing:-.02em;margin:26px 0 90px}
    h1 i{font-weight:900}
    .about{max-width:720px;font-size:23px;line-height:34px;color:#121212b3}
    footer{position:absolute;left:80px;bottom:60px;font-size:16px;font-weight:600;color:#3d4b40}`,
  `<p class="kind">AGENT SKILLS COLLECTION</p><h1>Skills for<br><i>journalism.</i></h1>
    <p class="about">Skills, plugins, and hooks for journalists, researchers, academics, and media professionals.</p>
    <footer>skills.amditis.tech</footer>`);
}

function openGraph(name) {
  const html = readFileSync(join(DOCS, name, 'index.html'), 'utf8');
  const read = (key) => html.match(new RegExp(`<meta property="og:${key}" content="([^"]+)">`, 'u'))[1];
  return { title: read('title'), description: read('description') };
}

const names = process.argv.length > 2 ? process.argv.slice(2) : ['home', ...Object.keys(CARDS)];
const browser = await chromium.launch(
  process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {},
);
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
for (const name of names) {
  const home = name === 'home';
  await page.setContent(home ? homeCard() : skillCard(openGraph(name), CARDS[name]), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const path = join(DOCS, home ? '' : name, 'og-image.png');
  await page.screenshot({ path });
  console.log(path);
}
await browser.close();

import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const DOCS = fileURLToPath(new URL('../docs', import.meta.url));
const SITE = 'https://skills.amditis.tech/';

test('every indexed docs page declares a 1200x630 preview image that exists', () => {
  const pages = readdirSync(DOCS, { recursive: true }).filter((file) => /(^|[\\/])index\.html$/u.test(file));
  assert.ok(pages.length > 1);
  for (const file of pages) {
    const html = readFileSync(join(DOCS, file), 'utf8');
    if (html.includes('<meta name="robots" content="noindex">')) continue;
    const image = html.match(/<meta property="og:image" content="([^"]+)">/u)?.[1];
    assert.ok(image?.startsWith(SITE), `${file}: no og:image on ${SITE}`);
    assert.ok(html.includes(`<meta name="twitter:image" content="${image}">`), `${file}: twitter:image differs`);
    const png = readFileSync(join(DOCS, image.slice(SITE.length)));
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [1200, 630], `${file}: image size`);
  }
});

// Renders figures/src/*.mmd to figures/*.png with the Mermaid already used by this repository and headless Chrome/Edge.
//   node figures/render.mjs        (run from docs/research; src -> *.png, src-vi -> vi/*.png)
import { readdirSync, readFileSync, writeFileSync, mkdtempSync, existsSync } from 'node:fs';
import { join, resolve, dirname, basename } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';

const here = dirname(fileURLToPath(import.meta.url));
const mermaidJs = createRequire(import.meta.url).resolve('mermaid/dist/mermaid.min.js');
const chrome = [process.env.CHROME_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium']
  .filter(Boolean).find((p) => existsSync(p));
const tmp = mkdtempSync(join(tmpdir(), 'fig-'));
// Chart size in CSS pixels; the PNG is twice as large.
const SIZE = { 'fig2-workflow': [1250, 900], 'fig3-sequence': [1150, 1150], 'fig4-states': [1500, 900], 'fig5-evaluation': [1200, 700] };

for (const [src, out] of [['src', '.'], ['src-vi', 'vi']])
for (const f of readdirSync(join(here, src)).filter((x) => x.endsWith('.mmd'))) {
  const name = basename(f, '.mmd');
  const [w, h] = SIZE[name] ?? [1400, 900];
  const html = `<!doctype html><meta charset="utf-8"><style>body{margin:8px;background:#fff;font-family:Arial}
    #d svg{max-width:none!important;width:${w - 16}px;height:auto;max-height:${h - 16}px}</style>
    <pre class="mermaid" id="d">${readFileSync(join(here, src, f), 'utf8').replace(/</g, '&lt;')}</pre>
    <script src="${pathToFileURL(mermaidJs)}"></script>
    <script>mermaid.initialize({startOnLoad:true,theme:'neutral',fontFamily:'Arial',flowchart:{htmlLabels:true,nodeSpacing:24,rankSpacing:30,subGraphTitleMargin:{top:2,bottom:4}},sequence:{mirrorActors:false}});</script>`;
  const page = join(tmp, `${src}-${name}.html`);
  writeFileSync(page, html);
  execFileSync(chrome, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
    `--window-size=${w},${h}`, '--virtual-time-budget=8000', `--screenshot=${resolve(here, out, `${name}.png`)}`,
    pathToFileURL(page).href], { stdio: 'ignore' });
  console.log(src, name);
}

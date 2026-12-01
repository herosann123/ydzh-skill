#!/usr/bin/env node
/**
 * render.mjs — 用本机 Chrome 把 HTML 渲染成整页长图（无 npm 依赖，走 CDP）
 *
 * 用法:
 *   node render.mjs <page.html> [out.png] [width=1500] [scale=1]
 *
 * 说明:
 *   - 超长页面（> 12000px）会自动分块截图，再调用 stitch.py 拼接。
 *   - 失败时设置环境变量 CHROME 指向 chrome.exe / msedge.exe。
 */
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const CHROME_CANDIDATES = [
  process.env.CHROME,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  'C:/Users/' + (process.env.USERNAME || '') + '/AppData/Local/Google/Chrome/Application/chrome.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
].filter(Boolean);

const [input, output = 'output.png', widthArg = '1500', scaleArg = '1'] = process.argv.slice(2);
if (!input) {
  console.error('usage: node render.mjs <page.html> [out.png] [width=1500] [scale=1]');
  process.exit(1);
}
const width = Number(widthArg);
const scale = Number(scaleArg);
const file = path.resolve(input);
if (!existsSync(file)) {
  console.error(`input not found: ${file}`);
  process.exit(1);
}

const chrome = CHROME_CANDIDATES.find((p) => existsSync(p));
if (!chrome) {
  console.error('Chrome/Edge not found. Set CHROME=/path/to/chrome.exe');
  process.exit(1);
}

const userDir = mkdtempSync(path.join(tmpdir(), 'detail-render-'));
const portFile = path.join(userDir, 'DevToolsActivePort');
const child = spawn(
  chrome,
  [
    '--headless=new',
    '--disable-gpu',
    '--hide-scrollbars',
    '--mute-audio',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
    '--allow-file-access-from-files',
    '--force-color-profile=srgb',
    `--user-data-dir=${userDir}`,
    '--remote-debugging-port=0',
    'about:blank',
  ],
  { stdio: 'ignore' }
);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function getPort() {
  for (let i = 0; i < 150; i++) {
    if (existsSync(portFile)) {
      const port = readFileSync(portFile, 'utf8').split(/\r?\n/)[0].trim();
      if (port) return Number(port);
    }
    await sleep(100);
  }
  throw new Error('Chrome DevTools port not available');
}

let ws;
let msgId = 0;
const pending = new Map();

function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const id = ++msgId;
    pending.set(id, { resolve, reject, method });
    ws.send(JSON.stringify({ id, method, params }));
  });
}

async function main() {
  const port = await getPort();
  const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const page = list.find((t) => t.type === 'page');
  if (!page) throw new Error('no page target');

  ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = reject;
  });
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject, method } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(`${method}: ${msg.error.message}`));
      else resolve(msg.result);
    }
  };

  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', {
    width,
    height: 1400,
    deviceScaleFactor: scale,
    mobile: false,
  });

  await send('Page.navigate', { url: pathToFileURL(file).href });
  await sleep(400);

  // 关掉动画/过渡，避免截到淡入中间态
  await send('Runtime.evaluate', {
    expression: `(() => {
      const s = document.createElement('style');
      s.textContent = '*,*::before,*::after{animation:none!important;transition:none!important}';
      document.head.appendChild(s);
    })()`,
  });

  // 等字体和图片就绪
  const readyExpr = `(async () => {
    document.querySelectorAll('img[loading="lazy"]').forEach(img => { img.loading = 'eager'; });
    if (document.readyState !== 'complete') {
      await new Promise(r => window.addEventListener('load', r, { once: true }));
    }
    await document.fonts.ready;
    await Promise.all([...document.images].map(img => img.complete ? null : new Promise(r => {
      img.addEventListener('load', r, { once: true });
      img.addEventListener('error', r, { once: true });
    })));
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    return true;
  })()`;
  await send('Runtime.evaluate', { expression: readyExpr, awaitPromise: true, returnByValue: true });
  await sleep(250);

  const metrics = await send('Page.getLayoutMetrics');
  const height = Math.ceil(metrics.cssContentSize.height);
  if (!height || height < 10) throw new Error('page height is 0 — check the HTML');

  const outFile = path.resolve(output);
  mkdirSync(path.dirname(outFile), { recursive: true });
  const MAX_SINGLE = 12000; // 单张超过这个高度就分块

  if (height * scale <= MAX_SINGLE) {
    const shot = await send('Page.captureScreenshot', {
      format: 'png',
      captureBeyondViewport: true,
      clip: { x: 0, y: 0, width, height, scale: 1 },
    });
    writeFileSync(outFile, Buffer.from(shot.data, 'base64'));
  } else {
    const TILE = 6000;
    const parts = [];
    for (let y = 0; y < height; y += TILE) {
      const h = Math.min(TILE, height - y);
      const shot = await send('Page.captureScreenshot', {
        format: 'png',
        captureBeyondViewport: true,
        clip: { x: 0, y, width, height: h, scale: 1 },
      });
      const part = outFile.replace(/\.png$/i, '') + `.part${String(parts.length).padStart(3, '0')}.png`;
      writeFileSync(part, Buffer.from(shot.data, 'base64'));
      parts.push(part);
    }
    const pyCandidates = [process.env.PYTHON, 'python', 'python3'].filter(Boolean);
    let stitched = false;
    for (const py of pyCandidates) {
      const res = spawnSync(py, [path.join(__dirname, 'stitch.py'), outFile, ...parts], {
        stdio: 'inherit',
      });
      if (res.status === 0) {
        stitched = true;
        break;
      }
    }
    if (!stitched) throw new Error('stitch.py failed (is Python + Pillow available? set PYTHON=...)');
    for (const p of parts) rmSync(p, { force: true });
  }

  console.log(JSON.stringify({ output: outFile, width: width * scale, height: height * scale, scale }));
}

main()
  .catch((err) => {
    console.error(err.message);
    process.exitCode = 1;
  })
  .finally(async () => {
    try { ws && ws.close(); } catch {}
    try { child.kill(); } catch {}
    await sleep(150);
    try { rmSync(userDir, { recursive: true, force: true }); } catch {}
  });

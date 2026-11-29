// Pigeon Post DELIVER probe: is the DELIVER button click dead, or is
// do_deliver/end_level broken? Also tests MENU + CLEAR (other non-overlay
// play buttons) and Enter (submit_key -> do_deliver, bypasses picks).
// Logs DBG console lines from the instrumented gui script.
const { chromium } = require('/home/hatch/workspace/tools/pw-shot/node_modules/playwright-core');
const fs = require('fs');
const path = require('path');
const OUT = '/home/hatch/workspace/defold/projects/pigeon-post/verify';
const W = 1136, H = 640;
const url = 'file:///home/hatch/workspace/defold/projects/pigeon-post/verify/redirect.html';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function log(...a) { console.log(...a); fs.appendFileSync(path.join(OUT, 'probe-deliver.log'), a.join(' ') + '\n'); }
async function heldClick(page, x, y, holdMs) {
  await page.mouse.move(x, y);
  await page.mouse.down();
  await sleep(holdMs || 3000);
  await page.mouse.up();
  await sleep(400);
}
async function guiClick(page, x, y, holdMs) { await heldClick(page, x, H - y, holdMs); }
async function heldKey(page, key, holdMs) {
  await page.keyboard.down(key);
  await sleep(holdMs || 2500);
  await page.keyboard.up(key);
  await sleep(300);
}
async function state(page) {
  const title = await page.title();
  const m = {};
  title.split('|').forEach((part) => {
    const kv = part.split('=');
    if (kv.length === 2) m[kv[0]] = kv[1];
  });
  return m;
}
async function waitState(page, pred, timeoutMs, label) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    const s = await state(page);
    if (pred(s)) return s;
    await sleep(200);
  }
  return await state(page);
}
(async () => {
  const browser = await chromium.launch({
    executablePath: '/opt/meta-chromium/chrome',
    args: ['--no-sandbox', '--disable-dev-shm-usage',
      '--allow-file-access-from-files',
      '--use-gl=angle', '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader',
      '--hatch-webgl-allowed-domains-file=' + path.join(OUT, 'webgl-policy-all.txt'),
      '--hatch-webgl-allowed-domains-sha256=8097045f0459c96c4cdc76e3a1af4e0f43f640b4b59c43d6db35e3641c0264c6',
      '--autoplay-policy=no-user-gesture-required',
      '--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,local-network-access-check',
      '--proxy-server=http://127.0.0.1:3129',
      '--proxy-bypass-list=localhost,127.0.0.1',
      '--js-flags=--max-old-space-size=2048',
      '--ignore-certificate-errors'],
  });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => log('PAGEERROR:', e.message.slice(0, 200)));
  page.on('console', (m) => {
    const t = m.text();
    if (t.includes('DBG')) log('DBGLOG:', t.slice(0, 300));
    else if (m.type() === 'error') log('CONSOLE-ERR:', t.slice(0, 200));
  });
  await page.goto(url, { waitUntil: 'load' });
  await sleep(2000);
  await page.evaluate(() => {
    if (location.protocol !== 'file:') return;
    const w = document.getElementById('running-from-file-warning');
    if (w) w.style.display = 'none';
    EngineLoader.load('canvas', 'PigeonPost');
  });
  await sleep(9000);
  let s = await waitState(page, (x) => x.screen === 'title', 30000, 'title');
  log('boot:', JSON.stringify(s));
  const box = await page.evaluate(() => {
    const c = document.getElementById('canvas');
    if (!c) return 'no canvas element';
    const r = c.getBoundingClientRect();
    return JSON.stringify({ x: r.x, y: r.y, w: r.width, h: r.height, cw: c.width, ch: c.height });
  });
  log('canvas rect:', box);
  // PLAY
  await guiClick(page, 568, 255);
  s = await waitState(page, (x) => x.screen === 'play', 20000, 'play');
  log('play:', JSON.stringify(s));
  // HANG IT -> swap, take down shoes row 0 (col 3).
  await guiClick(page, 458, 180);
  s = await waitState(page, (x) => x.swap === '1' || x.parcel === 'hung', 30000, 'swap');
  log('after HANG IT:', JSON.stringify(s));
  if (s.swap === '1') {
    await guiClick(page, 880, 440);
    s = await waitState(page, (x) => x.parcel === 'hung', 30000, 'hung');
    log('after swap take-down:', JSON.stringify(s));
  }
  // TEST 1: CLEAR button (non-overlay play button at 640,110).
  await guiClick(page, 640, 110);
  await sleep(3000);
  s = await state(page);
  log('after CLEAR click (expect no visible change, still play):', JSON.stringify(s));
  // TEST 2: DELIVER click with empty outfit.
  await guiClick(page, 950, 110);
  s = await waitState(page, (x) => x.screen === 'lose', 20000, 'lose after DELIVER click');
  log('after DELIVER click:', JSON.stringify(s));
  if (s.screen === 'lose') { log('RESULT: DELIVER click WORKS'); await browser.close(); return; }
  // TEST 3: Enter key (submit_key -> do_deliver, bypasses picks).
  await heldKey(page, 'Enter', 2500);
  s = await waitState(page, (x) => x.screen === 'lose', 20000, 'lose after Enter');
  log('after Enter key:', JSON.stringify(s));
  if (s.screen === 'lose') { log('RESULT: Enter works, DELIVER click is DEAD (pick problem)'); await browser.close(); return; }
  // TEST 4: MENU button (non-overlay play button at 1080,612).
  await guiClick(page, 1080, 612);
  s = await waitState(page, (x) => x.screen === 'title', 20000, 'title after MENU');
  log('after MENU click:', JSON.stringify(s));
  if (s.screen === 'title') log('RESULT: MENU click works but DELIVER does not (DELIVER-specific)');
  else log('RESULT: DELIVER, Enter AND MENU all dead (deeper problem)');
  await browser.close();
})().catch((e) => { log('PROBE CRASH:', e.message.split('\n')[0]); process.exit(2); });

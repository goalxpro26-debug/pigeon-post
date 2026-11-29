// Pigeon Post bot probe: turn the autoplay bot on and watch whether it can
// dress + DELIVER + win L1. The bot calls do_deliver() directly from
// update(), bypassing mouse picks and keys. If the bot wins, the deliver
// chain works and the bug is input-side only; if it dresses fully and
// stalls, do_deliver/end_level is broken at the core.
const { chromium } = require('/home/hatch/workspace/tools/pw-shot/node_modules/playwright-core');
const fs = require('fs');
const path = require('path');
const OUT = '/home/hatch/workspace/defold/projects/pigeon-post/verify';
const W = 1136, H = 640;
const url = 'file:///home/hatch/workspace/defold/projects/pigeon-post/verify/redirect.html';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function log(...a) { console.log(...a); fs.appendFileSync(path.join(OUT, 'probe-bot.log'), a.join(' ') + '\n'); }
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
  log('boot screen=' + s.screen);
  await guiClick(page, 568, 255); // PLAY
  s = await waitState(page, (x) => x.screen === 'play', 20000, 'play');
  log('play level=' + s.level + ' parcel=' + s.parcel);
  await heldKey(page, 'a', 2500); // bot on
  s = await waitState(page, (x) => x.auto === '1', 30000, 'bot on');
  log('bot auto=' + s.auto);
  const t0 = Date.now();
  let last = '';
  while (Date.now() - t0 < 420000) {
    s = await state(page);
    const snap = 'screen=' + s.screen + ' filled=' + s.filled + ' rulea=' + s.rulea +
      ' ruleb=' + s.ruleb + ' thresh=' + s.thresh + ' parcel=' + s.parcel +
      ' score=' + s.score + ' deliverable=' + s.deliverable + ' auto=' + s.auto;
    if (snap !== last) { log(Math.round((Date.now() - t0) / 1000) + 's ' + snap); last = snap; }
    if (s.screen === 'win' || s.screen === 'lose') break;
    await sleep(1000);
  }
  log('FINAL: ' + JSON.stringify(s));
  await browser.close();
})().catch((e) => { log('PROBE CRASH:', e.message.split('\n')[0]); process.exit(2); });

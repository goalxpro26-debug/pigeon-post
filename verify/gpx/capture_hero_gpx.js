// Pigeon Post — hero capture for GamePix assets (capture_hero_gpx.js).
// The verify shots never show a fully dressed model on a clean play
// screen: the bot delivers the moment both meters are met, and the win
// panel then covers the rail. This capture dresses the model by hand
// (5 rail clicks, one per slot) WITHOUT delivering, so the cover shows
// the dressed carrier, the full rail, the pigeon and the green DELIVER
// button, with no modal and no mission banner.
// Usage: node verify/gpx/capture_hero_gpx.js
//   (loads the GamePix build over file:// like verify_gpx.js)
const { chromium } = require('/home/hatch/workspace/tools/pw-shot/node_modules/playwright-core');
const fs = require('fs');
const path = require('path');

const OUT = __dirname;
const url = 'file:///home/hatch/workspace/defold/projects/pigeon-post/dist/html5/Pigeon%20Post/index.html';
const W = 1136, H = 640;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function heldClick(page, x, y, holdMs) {
  await page.mouse.move(x, y);
  await page.mouse.down();
  await sleep(holdMs || 3000);
  await page.mouse.up();
  await sleep(400);
}
async function guiClick(page, x, y, holdMs) { await heldClick(page, x, H - y, holdMs); }
async function state(page) {
  const title = await page.title();
  const m = {};
  title.split('|').forEach((part) => {
    const kv = part.split('=');
    if (kv.length === 2) m[kv[0]] = kv[1];
  });
  return m;
}
async function waitState(page, pred, timeoutMs) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    const s = await state(page);
    if (pred(s)) return s;
    await sleep(100);
  }
  return await state(page);
}
async function clickExpect(page, x, y, pred, timeoutMs) {
  for (let attempt = 0; attempt < 3; attempt++) {
    await guiClick(page, x, y);
    const s = await waitState(page, pred, timeoutMs);
    if (pred(s)) return s;
  }
  return await state(page);
}
async function shot(page, name) {
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      return await page.screenshot({ path: path.join(OUT, name), timeout: 120000 });
    } catch (e) {
      console.log('SHOT RETRY ' + name + ' attempt ' + (attempt + 1));
      await sleep(3000);
    }
  }
  console.log('SHOT FAILED (non-fatal): ' + name);
  return null;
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
  page.on('pageerror', (e) => { if (!e.message.includes('browsingTopics')) console.log('PAGEERROR: ' + e.message); });
  await page.goto(url, { waitUntil: 'load' });
  await sleep(2000);
  await page.evaluate(() => {
    const w = document.getElementById('running-from-file-warning');
    if (w) w.style.display = 'none';
    EngineLoader.load('canvas', 'PigeonPost');
  });
  await sleep(9000);
  let s = await waitState(page, (x) => x.screen === 'title', 30000);
  console.log('boot screen=' + s.screen);
  // PLAY (first tap fires the pre-roll; wait for the ad to clear).
  await guiClick(page, 568, 255);
  s = await waitState(page, (x) => x.screen === 'play', 15000);
  console.log('level=' + s.level + ' parcel=' + s.parcel);
  // Wait out the pre-roll ad (poll __gpx_paused until 0 for 20s).
  for (let i = 0; i < 80; i++) {
    const p = await page.evaluate(() => (window.__gpx_paused ? 1 : 0)).catch(() => 0);
    if (p === 0 && i > 16) break;
    await sleep(250);
  }
  // LEAVE IT so the parcel panel closes and dressing is allowed.
  s = await clickExpect(page, 678, 180, (x) => x.parcel !== 'pending', 15000);
  console.log('parcel after LEAVE IT: ' + s.parcel);
  // Dress one garment per slot, row 0: hat, top, bottoms, shoes, bag.
  // L1 rail row 0: Sun Hat, Embroidered Blouse, Flared Skirt,
  // Polished Shoes, Straw Tote (colourful, all distinct).
  const slots = [[445, 440], [590, 440], [735, 440], [880, 440], [1025, 440]];
  for (let i = 0; i < slots.length; i++) {
    const want = i + 1;
    s = await clickExpect(page, slots[i][0], slots[i][1],
      (x) => parseInt(x.filled || '0') >= want, 30000);
    console.log('dressed slot ' + (i + 1) + ' filled=' + s.filled + ' worn=' + s.worn);
  }
  // Wait for the 2.5s mission banner to expire (game time runs slow).
  await sleep(20000);
  s = await state(page);
  console.log('hero state: filled=' + s.filled + ' rulea=' + s.rulea +
    ' ruleb=' + s.ruleb + ' deliverable=' + s.deliverable +
    ' worn=' + s.worn + ' paused=' + s.paused);
  await shot(page, 'hero.png');
  console.log('hero.png saved');
  await browser.close();
  process.exit(s.filled === '5' ? 0 : 1);
})().catch((e) => { console.error('HERO CRASH:', e); process.exit(2); });

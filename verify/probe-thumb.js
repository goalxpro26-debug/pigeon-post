#!/usr/bin/env node
// Pigeon Post - capture a clean play-screen source for thumbnails:
// boot, PLAY, LEAVE IT the parcel, wait for the "Parcel hung!" /
// popup text to fade, screenshot the undressed play screen (no modal,
// no transient popup text). Writes verify/12-thumb-source.png.
const { chromium } = require('/home/hatch/workspace/tools/pw-shot/node_modules/playwright-core');
const fs = require('fs');
const path = require('path');

const OUT = __dirname;
const H = 640;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function parseTitle(t) {
  const s = {};
  if (!t || !t.startsWith('PIGEONPOST|')) return s;
  for (const part of t.slice('PIGEONPOST|'.length).split('|')) {
    const i = part.indexOf('=');
    if (i > 0) s[part.slice(0, i)] = part.slice(i + 1);
  }
  return s;
}
async function state(page) {
  return parseTitle(await page.title());
}
async function waitState(page, pred, timeoutMs, label) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    const s = await state(page);
    if (pred(s)) return s;
    await sleep(200);
  }
  throw new Error('timeout waiting for ' + label);
}
async function heldClick(page, x, y, holdMs = 3000) {
  await page.mouse.move(x, H - y);
  await page.mouse.down();
  await sleep(holdMs);
  await page.mouse.up();
  await sleep(300);
}
async function shot(page, name) {
  for (let i = 0; i < 3; i++) {
    try {
      await page.screenshot({ path: path.join(OUT, name), timeout: 120000 });
      return;
    } catch (e) { await sleep(2000); }
  }
  throw new Error('screenshot failed: ' + name);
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
      '--proxy-server=http://127.0.0.1:3129',
      '--proxy-bypass-list=localhost,127.0.0.1',
      '--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,local-network-access-check',
      '--ignore-certificate-errors'],
  });
  const page = await browser.newPage({ viewport: { width: 1136, height: 640 } });
  page.on('console', (m) => { if (m.type() === 'error') console.log('CONSOLE-ERR', m.text().slice(0, 120)); });
  page.on('pageerror', (e) => console.log('PAGEERROR', String(e).slice(0, 200)));
  // This Chrome build blocks CDP-initiated navigation to loopback no
  // matter the flags; go through the file:// redirect like verify.js.
  await page.goto('file:///home/hatch/workspace/defold/projects/pigeon-post/verify/redirect.html', { waitUntil: 'load', timeout: 60000 });
  await waitState(page, (x) => x.screen === 'title', 120000, 'title');
  console.log('title reached');
  // PLAY is at GUI (568, 255).
  await heldClick(page, 568, 255);
  await waitState(page, (x) => x.screen === 'play', 60000, 'play');
  console.log('play reached, parcel=' + (await state(page)).parcel);
  // Resolve the parcel with LEAVE IT (GUI 678, 180), then wait for any
  // transient popup ("Parcel hung!") to fade (popups live ~4s).
  await heldClick(page, 678, 180);
  await waitState(page, (x) => x.parcel !== 'pending', 30000, 'parcel resolved');
  console.log('parcel resolved');
  await sleep(12000);
  await shot(page, '12-thumb-source.png');
  console.log('shot saved');
  await browser.close();
})().catch((e) => { console.error('THUMB PROBE FAIL', e.message); process.exit(1); });

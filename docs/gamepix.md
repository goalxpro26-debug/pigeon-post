# Pigeon Post — GamePix conversion notes

GamePix build: `dist/html5/Pigeon Post/` (7.2 MB) + upload pack
`dist/gpx-upload/` (zip 3,527,127 bytes, cover 1360x850, icon 256x256,
description/instructions/tags). GamePix SDK v3, manual lifecycle.
Pigeon Post has NO GameDistribution portal entry yet (game_id was
PLACEHOLDER; the GD pack in `dist/gd-upload/` is ready but unlisted),
so the GD lane for this game is just the local pack — untouched here.

## What the conversion changed (GamePix SDK v3, no native extension)

- `main/gpx.lua` + `tools/inject_gamepix.py`: copied verbatim from
  One Pan (diff-verified identical). Pure-Lua bridge over `html5.run`
  (`pcall(require, "html5")`, so the game runs fully without the SDK).
  `loaded()` (once: `lifecycle.loading(100)` + `loaded()`, sets
  `window.__gpx_loaded_called=1`), `game_start()` (once, sets
  `window.__gpx_started=1`), `show_interstitial()` (fire-and-forget
  `GamePix.ads.interstitial()`), `happy_moment(kind)` /
  `sad_moment(kind)`, `poll_paused()` (true when `__gpx_paused` or
  `__gpx_hidden` is 1), `sdk_present()`. All calls guarded.
- `main/game.script`: GD listener block (`gd_ads.init` with the
  SDK_GAME_PAUSE / SDK_GAME_START callbacks) removed; NEW `update()`
  added (Pigeon Post had none) polling `gpx.poll_paused()` once per
  frame and applying ad-pause transitions (mute + `ad_pause` /
  `ad_resume` GUI messages); `gpx.show_interstitial()` for the pre-roll
  on first Play tap and on Next Level / Next Client;
  `gpx.loaded()` in `show_title` (once-only guard inside);
  `gpx.game_start()` in `start_level`;
  `happy_moment("level_complete")` on `ui_level_won`;
  `sad_moment("game_over")` (endless) / `"level_failed"` (normal) on
  `ui_level_lost`. No message rename was needed: the GUI already
  handles `ad_pause` / `ad_resume`.
- `main/gd_ads.lua`: deleted (One Pan pattern; nothing references it
  after the game.script edit).
- `game.project`: `[library] include_dirs = gamedistribution` and
  `[gamedistribution] game_id = PLACEHOLDER` removed.
- `gamedistribution/` folder moved OUT of the project to sibling backup
  `~/workspace/defold/projects/pigeon-post-gd-extension/` (Defold
  discovers extensions by scanning for `ext.manifest`; removing the
  game.project lines alone does NOT stop bob from using it). The backup
  holds the extension contents at its top level (`api/`,
  `ext.manifest`, `include/`, `lib/`, `manifests/`, `src/`), matching
  one-pan's layout. The folder is tracked in git, so history preserves
  it too.
- `tools/inject_gamepix.py`: post-processes the built `index.html` —
  inserts `window.GamePixConfig = { lifecycle: 'manual' }` + the SDK
  script (`https://integration.gamepix.com/sdk/v3/gamepix.sdk.js`) +
  glue JS as the first scripts in `<head>`; glue registers
  pause/resume handlers setting `window.__gpx_paused`, tracks
  visibility in `window.__gpx_hidden`, calls `lifecycle.loading(0)`;
  adds `body{touch-action:none}`; verifies SDK present and NO
  GameDistribution residue; idempotent. Run after every rebuild.
- Ads: pre-roll interstitial on first Play tap, interstitial on
  Next Level / Next Client (level complete). Pause during ads is
  automatic (SDK calls our pause handler before the ad, resume after);
  the game also mutes audio while paused. No rewarded ads (no reward
  flow in the game).

## Audits: banner fix already in place, DELIVER fix confirmed, no missing-self calls

- The mission banner (2.5s timer) was ALREADY fixed before this
  conversion: the banner node is tracked as `self.banner_node` and
  deleted directly on timer expiry, paused or not (the old
  `clear_overlay` path was gated on not-paused, so a pre-roll ad in
  the first 2.5s would have left it covering the play area for the
  whole level — the same latent bug found in the other seven games'
  GamePix runs). The fix is in the original commits, before the GD pack
  was built, so the GD pack carries the fixed code too. Verify confirms
  it: shot 04 (taken well after level start) shows NO banner, and the
  hero shot (taken ~1 min into level 1) shows none either.
- DELIVER missing-self fix CONFIRMED PRESENT and PROVEN in the GamePix
  build: `gui.gui_script` calls `end_level(self, won, m.reason)` with
  self (the GD bug was `end_level(won, m.reason)` without self, which
  raised "attempt to index a boolean value" inside end_level and
  aborted do_deliver before the outcome was committed, so DELIVER
  silently did nothing). In the GamePix verify, DELIVER with an empty
  outfit loses (lose panel fires), and the autoplay bot's DELIVER wins
  level 1 (score 655, 3 stars) and all 12 levels in the sweep — the
  fix holds.
- Colon-defined functions: NONE in the project (`grep 'function
  [A-Za-z_]*:' main/` empty) — all `outfit.*` / `levels.*` calls are
  dot-style module calls, so no other missing-self call site exists.
  No conversion defects were found in the game code.

## Build (canonical, proven Nov 24, 2026)

From the project dir, with the egress truststore in JAVA_TOOL_OPTIONS:

```
export JAVA_TOOL_OPTIONS="-Djava.net.preferIPv4Stack=true -Djavax.net.ssl.trustStore=$HOME/workspace/tools/egress-truststore.jks -Djavax.net.ssl.trustStorePassword=changeit"
export _JAVA_OPTIONS="-Djava.io.tmpdir=$HOME/workspace/tmp-bob"
~/workspace/defold/run-bob.sh --platform wasm-web --variant release --archive --bundle-output dist/html5 resolve build bundle
python3 tools/inject_gamepix.py "dist/html5/Pigeon Post"
```

No `--build-server` needed (no native extensions in the GamePix build).
The `resolve build bundle` verbs are REQUIRED (without them bob exits 0
and writes no bundle). `build/` and `dist/html5/` were cleaned before
this build (extension removed — bob's incremental build reuses the
cached GD template otherwise). Always confirm the bundle timestamp
before injecting.

## Verify — Chrome 157 LNA lesson (Nov 24, 2026)

Headless Chrome 157 blocks navigation to ANY loopback http origin with
`ERR_BLOCKED_BY_LOCAL_NETWORK_ACCESS_CHECKS`. The working route is
**file://**: serve nothing, load
`file:///.../dist/html5/Pigeon Post/index.html` directly. The Defold
template does NOT auto-boot from file://, so the harness calls
`EngineLoader.load("canvas", "PigeonPost")` manually after load. The
GamePix SDK script loads fine from file:// (https CDN via the 3129
forwarding proxy — start `~/workspace/tools/egress-proxy-forward.py`
first) and localStorage works there, so the SDK checks still run for
real. Harness: `verify/verify_gpx.js` (adapted from the GD `verify.js`
plus the GamePix checks from Borrowed Scale's / Orange Ticket's
harness), with a full 12-level autoplay sweep in
`verify/gpx/sweep_gpx.js` (adapted from the GD `sweep_levels.js`).
Harness lessons kept: 3s held mouse clicks, 2.5s key holds (this game
runs ~0.25 FPS headless; the game debounces key repeats at 0.12s, so a
long hold cannot double-fire), state-driven waits (tapKeyExpect, up to
4 attempts, never a blind second tap). The WebGL policy file lives in
`verify/gpx/webgl-policy-all.txt` (copied from `verify/` — Chrome
rejects the flag when the file is missing).

Verify run 1 (Nov 30, 2026): **53/56 PASS** — all GamePix SDK checks
pass (SDK loads, loaded()/gameStart() from Lua, pre-roll +
level-complete interstitials pause then resume with sawPause=true, no
GD residue, no errors); gameplay: parcel panel + swap hangs the parcel,
manual wear/unwear moves the meters (rulea 2, ruleb 5), empty DELIVER
loses, autoplay wins L1 (655, 3 stars, mission complete), L5 (545),
L12 (515), endless client 1 won + 3 fails end the run, mute on title.
The 3 FAILs (pause in endless, resume in endless, mute in endless)
were a HARNESS defect, not a game defect: the NEXT CLIENT tap fires
the level-complete interstitial, and the harness clicked LEAVE IT and
sent P/M keys while the SDK's fake-ad overlay still covered the canvas
and held DOM focus — shot 09 proves it (parcel panel still up, no
pause panel). Fixed in the harness: observeAd after the endless NEXT
CLIENT tap before any further input (same lesson as the pre-roll /
L1->L2 observes already in the harness).

Verify run 2 (Nov 30, 2026): **57/57 PASS** (the extra check is the
endless interstitial observe) — beats the GD build's 53/53 (the 4 extra
checks are the GamePix SDK checks + 2 ad observes + the endless ad
observe). See `verify/gpx/results.json`.

Sweep run 1 (Nov 30, 2026): **12/12 levels won by autoplay** — L1 655
(26s), L2 655 (41s), L3 625 (33s), L4 625 (44s), L5 545 (42s), L6 620
(49s), L7 565 (19s), L8 565 (22s), L9 565 (28s), L10 590 (14s), L11 540
(32s), L12 515 (45s); every level 3 stars, every mission complete,
parcel hung in every win. Scores match the GD sweep EXACTLY on all 12
levels. See `verify/gpx/sweep_results.json`. Game time runs ~5-10x
slower than real time headless, so the sweep took ~10 minutes.

## Assets (all from real GamePix-build gameplay, verify/gpx/)

- Cover 1360x850 (`dist/gpx-upload/cover_1360x850.jpg`, 121,152
  bytes): hero shot (dressed model hand-dressed via
  `verify/gpx/capture_hero_gpx.js` — the verify shots never show a
  dressed model on a clean play screen, the bot delivers the moment
  both meters are met; the capture leaves the parcel, clicks one
  garment per slot, waits out the banner, and shoots with filled 5/5,
  rules 16/20, DELIVER green). Mirrors the shipped GD 1280x720 crop:
  pigeon + hat/top/bottoms rail columns, gold WORN row-1 cards, bold
  title low at 0.88 over the row-2 garments (the 1.6 trim centres
  vertically, so the CORREOS sign is trimmed out; the first build at
  y1=470 let the sign's bottom edge peek in at the top, fixed by
  extending the box to y1=510). The BOTTOMS card's WORN label is
  partly covered by the skirt sprite — a pre-existing in-game
  rendering quirk, visible in play too.
- Icon 256x256 (`dist/gpx-upload/icon_256x256.jpg`, 22,220 bytes):
  dressed model head-to-knees + pigeon from the same hero shot,
  single-line title at 0.80 over the purple skirt.
- Built with `~/workspace/defold/projects/tools/make_gpx_assets.py
  pigeon-post` (scoped run — the tool takes a project argument so one
  game's asset build never re-writes another game's loose files).
  The pigeon-post job was appended to the tool in this conversion.

## Listing (GamePix dashboard)

- Description: `dist/gpx-upload/description.txt` (446 chars, fits the
  100-500 char field, no em-dashes) — reused verbatim from the GD
  listing copy. Instructions: `dist/gpx-upload/instructions.txt`
  (445 chars, fits the ≤500 char How to Play field) — also reused
  verbatim from GD. Tags: `dist/gpx-upload/tags.txt` — puzzle
  (main), dress-up, casual, arcade. All 3 extras are from the verified
  GamePix tag list (dress-up DOES exist on GamePix — Second Glance
  used it); the GD tags logic/thinking/relaxing/matching do NOT exist
  on GamePix and were dropped.
- Category: Casual. Main tag: puzzle. Orientation: Landscape
  (game is 1136x640). Engine: HTML5-JS. SDK integration: checked.
  Desktop + Mobile friendly: both checked.
- "Allow Distribution": ON (owner maximises distribution; non-exclusive).
- REVIEW LOCK: once submitted for review the build is LOCKED (no
  withdraw/cancel; Build tab hides Browse) — the Review tab DOES have a
  "Cancel review" button, so it is not literally irreversible, but
  submit only the verified final build.
- Title flag: "Pigeon Post" is 11 chars — check the title is not
  taken globally on GamePix ("Tile Garden" was taken by another
  developer).
- Owed preview tests: NONE specific to this game — every click-through
  (PLAY, level tiles, rail garment clicks, parcel HANG IT / LEAVE IT,
  swap take-down, MENU, mute) was verified headless, and all three
  interstitials (pre-roll, L1->L2, endless NEXT CLIENT) were observed
  pausing then resuming (sawPause=true). The dashboard preview still
  gets its normal play-test (title loads, L1 plays, SDK log clean),
  but there is no headless gap to close, unlike Pocket Escape.

## Re-enable GameDistribution (GD lane, do NOT do this for GamePix)

1. Copy the contents of
   `~/workspace/defold/projects/pigeon-post-gd-extension/` back into
   the project as `gamedistribution/` (api/, ext.manifest, include/,
   lib/, manifests/, src/).
2. Restore `game.project` from git: `[library] include_dirs =
   gamedistribution` + `[gamedistribution] game_id = PLACEHOLDER`
   (no GD portal entry exists yet — get the real HEX ID from the
   portal Upload tab when one is created).
3. Restore `main/gd_ads.lua` and the GD listener block in
   `main/game.script` from git (the GamePix edit replaced the
   `gd_ads.init` block with the `update()` poll and deleted gd_ads.lua).
4. Rebuild with the extender reverse proxy + `--build-server
   http://127.0.0.1:8080` (GD extension needs the extender), verbs
   `resolve build bundle`, then re-zip into `dist/gd-upload/`.
5. The GamePix files (`main/gpx.lua`, injector, verify_gpx.js) stay in
   the repo unused by the GD build.

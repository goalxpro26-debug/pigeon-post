# Pigeon Post - GameDistribution (HTML5) notes

## Status
- SDK: gd-defold (https://github.com/GameDistribution/gd-defold, main
  branch), vendored locally under `gamedistribution/` (upstream folder,
  verbatim, copied from the orange-ticket project) with
  `[library] include_dirs = gamedistribution` in `game.project`. The URL
  dependency line was removed: bob cannot fetch the zip through the
  egress proxy.
- `[gamedistribution] game_id = PLACEHOLDER` - the parent fills the
  real HEX Game ID from the portal Upload tab before upload. The
  bundle's index.html already carries `GD_OPTIONS` (verified present in
  `dist/html5/Pigeon Post/`).
- Game: original dress-up puzzle game, Defold 1.14.0. **12 clients**
  with missions (reach, score target, neat, margin) and 1-3 stars per
  client by score, progress saved; plus an endless mode (clients keep
  coming, rule pairs cycle, threshold creeps 14 to 17, 3 fails end the
  run). Each client has TWO dress codes that fight each other (Formal
  vs Cool, Rainproof vs Neat, and so on). Each garment scores 0-5 on
  both rules; both rule meters must reach the level threshold to
  DELIVER and win. The wardrobe is one small rail: 2 garments per slot
  early, and from level 7 two slots keep only 1 garment. Each level
  the pigeon delivers ONE fresh parcel garment (fresh from the wash:
  +1 on both rules, capped at 5); hanging it replaces one garment in
  that slot. From level 5 one slot's garments are DAMP (droplet, -1
  on rule A). Controls: mouse/touch (tap garments to wear, tap worn
  garments to take off, DELIVER / CLEAR / HANG IT / LEAVE IT
  buttons), keyboard (P pause, M mute, Enter DELIVER, A autoplay bot).
  Hidden verification aids: press **A** (quick tap) to toggle an
  auto-play bot (greedy per-slot pick maximizing the weaker rule,
  then DELIVER); press **U** on the title screen to unlock all levels
  (QA aid, not a player feature).
- Audio: 11 synthesized SFX + 2 music loops, all generated locally by
  `tools/synth_audio.py` (numpy, no AI audio, no downloads). Art: all
  sprites drawn in code by `tools/make_art.py` (PIL, no AI images, no
  copied assets). Oaxaca post office: warm plaster walls, tiled
  floor, wooden rail, pigeon, parcel, 20 garments across 5 slots.

## Ads
- `main/gd_ads.lua` wraps `gdsdk` with pcall guards (copied verbatim
  from Orange Ticket's gd_ads.lua), so the game runs fine with no SDK /
  no network. Listener registered in `game.script` init() via
  `gd_ads.init(pause_cb, resume_cb)`.
- Pre-roll interstitial on the **first Play tap only** (`ui_play`,
  gated by the saved `played_once` flag, persisted so it fires once
  ever). Never on load, never on a timer.
- Interstitial when the player taps **Next** on a level-complete screen
  (`ui_next` -> `show_interstitial`).
- `SDK_GAME_PAUSE` sets `ad_paused`, mutes audio and posts `ad_pause`
  to the GUI, which sets `paused = true` and blocks gameplay input.
  `SDK_GAME_START` / `CONTENT_RESUME_REQUESTED` clears the ad pause,
  restores the player's own mute preference and posts `ad_resume`,
  which restores `paused` to the user's own pause state
  (`user_paused or false`). `SDK_ERROR` / `AD_ERROR` /
  `AD_SDK_CANCELED` also resume if ad-paused (ad-error resume fix:
  with a PLACEHOLDER id every ad errors instantly, and a failed
  interstitial must not freeze the game).
- `show_play` resets `user_paused` (stale-pause-flag fix: after
  pause -> quit-to-title -> new game, the next gd_resume would
  otherwise re-pause the game). `show_title` also resets it.

## Animations
- `main/gui.gui_script` - pigeon delivery flight, parcel panel
  slide-in, win confetti, button squash, mission banner slide-in.
  All tweens are callback-free where nodes can be deleted mid-tween.

## Lessons applied from the start
- Forward-declared EVERY local function referenced in an earlier
  closure (One Pan serve_slot lesson).
- Mission banner: deleted DIRECTLY on timer expiry even when paused
  (banner-stuck-behind-ads bug).
- Overlay panels gate play-screen input with the `overlay_up` panel
  flag only (Second Glance input-overlay fix - never gate on
  screen ~= "play" alone).
- Level 1 is quick for the autoplay bot, so the verify harness does
  its slow manual checks (swap, wear/unwear) before the first
  DELIVER, and endless-mode checks after the first win.

## Bug found in verification (Nov 29, 2026)
- **DELIVER did nothing (game-breaking, fixed).** Clicking DELIVER or
  pressing Enter left the screen on `play`: no win, no lose. Trace
  via the title-channel `dbg` field proved `do_deliver` ran to
  completion but `end_level` never ran. Root cause: `do_deliver`
  called `end_level(won, m.reason)` WITHOUT `self`, while `end_level`
  is defined as `function(self, won, reason)`. Inside `end_level`,
  `self` was the boolean `won`, so `self.dbg = ...` raised
  "attempt to index a boolean value" and aborted `do_deliver` before
  the outcome was committed. The error never surfaced in the browser
  console in this headless build. Fix: `end_level(self, won, m.reason)`
  (one line), plus the outcome is now committed before the HUD refresh,
  which is wrapped in `pcall` with the error captured into `dbg`.
  A full audit of every other `function(self, ...)` call in
  `gui.gui_script` found no other missing-`self` call. Verified fixed
  by probe: DELIVER click now reaches the lose screen with an empty
  outfit, and the autoplay bot wins level 1.

## Verification (verify/verify.js, headless Chromium)
- Run 2 (Nov 29, 2026, final build): **53/53 checks passed**
  (verify/results.json). Title, canvas non-blank (501 distinct
  colors), GD SDK 4/4 (window.gdsdk, GD_OPTIONS gameId PLACEHOLDER,
  GD_DEFOLD.onEvent, SDK_READY v1.43.63), how-to overlay, L1 parcel
  pending / HANG IT swap / wear / unwear / meters, DELIVER empty
  loses, TRY AGAIN, L1 autoplay win (score 655, mission complete),
  NEXT LEVEL to L2, MENU to title, endless start / win / pause /
  resume / mute / 3 failed deliveries end the run / NEW RUN, U-unlock
  spot checks L5 (damp, thresh 16, won), L8 (tight rail, thresh 17,
  manual wear), L12 (won, score 515), mute on title, no page/console
  errors beyond known noise (favicon 404s). Run 1 (same build, before
  the backToTitle harness fix) was 43 PASS / 9 FAIL, all 9 in the
  U-unlock cascade after the harness called MENU while the parcel
  modal was up; the game was correct, the harness now resolves a
  pending parcel (LEAVE IT) before MENU.
- Sweep (verify/sweep_levels.js, Nov 29, 2026): **12/12 levels won
  by autoplay, all 3 stars, all missions complete, all parcels hung**
  (verify/sweep_results.json). Scores: 655, 655, 625, 625, 545, 620,
  565, 565, 565, 590, 540, 515.

## Pack (dist/gd-upload/)
- Zip: `Pigeon Post-gd-upload.zip`, testzip clean, index.html at root
  (verified by zipfile namelist).
- 5 thumbnails from real gameplay, all viewed clean (bold unclipped
  "PIGEON POST" on the main sizes, no text or buttons on 200x120).
- description.txt 446 chars, instructions.txt 445 chars,
  description-long.txt (see docs/gd-listing.md), tags: relaxing, logic,
  matching, thinking, arcade. Zero em-dashes in all listing copy.

## Repo
- https://github.com/goalxpro26-debug/pigeon-post (public, main).

## Rebuild
Use the exact command from the project README.md (extender reverse
proxy on 127.0.0.1:8080 + egress truststore + run-bob.sh wasm-web
build+bundle). Under a COOP/COEP server the GD SDK script is blocked
by COEP - verify SDK presence over a PLAIN http server, not the COOP one.

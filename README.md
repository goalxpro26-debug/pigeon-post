# Pigeon Post

An original dress-up puzzle game for GameDistribution (HTML5),
built with Defold 1.14.0. Game 13 of the GD factory queue. Landscape
1136x640. Category: Dress-up.

## The game

You dress the mail carriers of a tiny Oaxaca post office. Twelve
clients, from the Mayor's Clerk to the Bride, each need one outfit
that satisfies TWO dress codes that fight each other.

- **Two rules that fight**: every client has two dress codes, like
  Formal vs Cool or Rainproof vs Neat. Each garment scores 0-5 on
  both rules, and both rule meters must reach the level threshold
  before you can DELIVER. No outfit wins by stacking one rule.
- **One small rail**: the wardrobe holds 2 garments per slot in early
  levels. From level 7 two slots keep only 1 garment each, so the
  rail tightens to 8 hooks.
- **The pigeon delivers**: each level the pigeon brings ONE fresh
  parcel garment, strong on one rule and weak on the other, fresh
  from the wash (+1 on both rules, capped at 5). Hang it and it
  replaces one garment in that slot; leave it and it flies away.
- **Damp garments**: from level 5 one slot's garments are damp
  (droplet, -1 on rule A).
- **12 clients**, each with its own mission (dress the client, beat
  both rules by a margin, reach a score target, or keep every worn
  garment neat). Stars by score. Progress saved.
- **Endless mode**: clients keep coming, rule pairs cycle, threshold
  creeps 14 to 17, 3 failed deliveries end the run.
- **Controls**: mouse / touch (tap a garment on the rail to wear it,
  tap a worn garment to take it off, DELIVER / CLEAR / HANG IT /
  LEAVE IT buttons), keyboard (P pause, M mute, Enter DELIVER).
  Hidden verification aid: quick-tap **A** to toggle an auto-play
  bot (greedy per-slot pick maximizing the weaker rule, then
  DELIVER); **U** on the title screen unlocks all levels.
- **Audio**: 11 synthesized SFX + 2 music loops, all generated locally
  by `tools/synth_audio.py` (numpy, no AI audio, no downloads).
- **Art**: all sprites drawn in code by `tools/make_art.py` (PIL, no AI
  images, no copied assets). Oaxaca post office: warm plaster walls,
  tiled floor, wooden rail, pigeon, parcel, 20 garments across 5 slots.
- **Animations**: pigeon delivery flight, parcel panel slide-in, win
  confetti, button squash, mission banner slide-in.

## Antialgorithm rationale

Seed roll: verb "wash", constraint "two rules that fight", setting a
post office, scale running out of space, anchor Oaxaca, plus a pigeon.
The default pick was a princess-doll dress-up with a big wardrobe.
The move inverted the wardrobe: instead of a big closet you get ONE
small rail with two garments per slot, and instead of dressing for
one style you must satisfy TWO dress codes that fight each other on
every client. The pigeon delivers one fresh parcel garment each
level, and hanging it means taking something down first. The seed's
constraint (two rules that fight) IS the game: every garment is
strong on one rule and weak on the other, so no outfit wins by
stacking one rule.

## GameDistribution SDK

- Extension vendored locally under `gamedistribution/` (bob cannot fetch
  the zip through the egress proxy) + `[library] include_dirs =
  gamedistribution` in `game.project`.
- `game.project` has `[gamedistribution] game_id = PLACEHOLDER` - the
  parent fills the real HEX Game ID from the portal Upload tab before
  upload.
- Ads only on user input: pre-roll interstitial on the first Play tap,
  interstitial when the player taps Next on a level-complete screen.
- `SDK_GAME_PAUSE` pauses the game + mutes audio; `SDK_GAME_START` /
  `CONTENT_RESUME_REQUESTED` resumes + unmutes; `SDK_ERROR` / `AD_ERROR`
  / `AD_SDK_CANCELED` also resume if ad-paused (ad-error resume fix).
  `show_play` resets `user_paused` (stale-pause fix). All `gdsdk` calls
  are guarded (`if gdsdk then pcall(...) end`) so the game runs fine
  with no SDK / no network.

## Verification notes (Nov 29, 2026)
- Headless SwiftShader runs the engine at ~0.25 fps on this VM (worse
  under load from other agents' ffmpeg renders), so `verify/verify.js`
  uses 2.5s key holds and 3s click holds with state-driven waits, and
  win waits of 600/600/900s for levels 1/5/12. Short taps fall between
  engine frames and are never seen; that (not broken input) caused
  early FAILs in other games.
- Key-repeat debounce in `gui.gui_script` (`on_input`, 0.12s on frame
  time): a held key's repeated keydowns can land in one engine frame
  and double-fire toggles. Also a real-player fix (holding a key no
  longer double-toggles).
- **DELIVER did nothing (game-breaking, fixed Nov 29).** `do_deliver`
  called `end_level(won, m.reason)` WITHOUT `self`, while `end_level`
  is defined as `function(self, won, reason)`. Inside `end_level`,
  `self` was the boolean `won`, so `self.dbg = ...` raised
  "attempt to index a boolean value" and aborted `do_deliver` before
  the outcome was committed. The error never surfaced in the browser
  console in this headless build. Found by tracing `do_deliver` with
  the title-channel `dbg` field: it ran to completion but `end_level`
  never ran. Fix: `end_level(self, won, m.reason)` (one line), plus
  the outcome is now committed before the HUD refresh, which is
  wrapped in `pcall` with the error captured into `dbg`. A full audit
  of every other `function(self, ...)` call in `gui.gui_script` found
  no other missing-`self` call.
- State is reported to `document.title` every frame (0.1s threshold)
  so the harness observes flips within one engine frame.

## Building (this VM)

```bash
# extender reverse proxy (127.0.0.1:8080) + egress forwarder (127.0.0.1:3129)
# must both be listening; restart per this README if dead:
setsid nohup python3 ~/workspace/tools/extender-reverse-proxy.py \
  >/tmp/extender-rproxy.log 2>&1 &
setsid nohup python3 ~/workspace/tools/egress-proxy-forward.py \
  >/tmp/egress-proxy.log 2>&1 &
cd ~/workspace/defold/projects/pigeon-post
export JAVA_TOOL_OPTIONS="-Djava.net.preferIPv4Stack=true \
  -Djavax.net.ssl.trustStore=$HOME/workspace/tools/egress-truststore.jks \
  -Djavax.net.ssl.trustStorePassword=changeit"
~/workspace/defold/run-bob.sh --build-server http://127.0.0.1:8080 \
  --platform wasm-web --variant release --archive \
  --bundle-output dist/html5 resolve build bundle
# -> dist/html5/Pigeon Post/
```

HTML5 platform is `wasm-web` (not `js-web`). Engine artifacts are
pre-seeded in `~/workspace/defold/bob-root/wasm_pthread-web/`. The
egress-proxy CA rotates: rebuild `egress-truststore.jks` from
`/run/hatch/egress-tls/ca-bundle.pem` (last cert only, on top of the
JDK cacerts) if extender builds start failing with PKIX errors.

## Verifying

The game reports live state in `document.title`
(`PIGEONPOST|screen=...|level=...|endless=...|client=...|score=...|
rulea=...|ruleb=...|thresh=...|filled=...|worn=...|parcel=...|swap=...|
deliverable=...|fails=...|clients=...|paused=...|muted=...|auto=...|
mission=...|missionok=...|stars=...|ruleaname=...|rulebname=...|
over=...|ovl=...|picks=...|endp=...|dbg=...`) which the verify script
polls. Screenshots land in `verify/`.

```bash
# serve the bundle on port 8909 (PLAIN http server, not COOP/COEP,
# or the GD SDK script is blocked), then:
cd dist/html5/"Pigeon Post" && python3 -m http.server 8909 &
node verify/verify.js \
  "file:///home/hatch/workspace/defold/projects/pigeon-post/verify/redirect.html"
node verify/sweep_levels.js
```

**Headless-verification gotchas (carry over from the other games):**
1. Defold HTML5 input is **polled once per engine frame**; headless
   SwiftShader runs at a few FPS, so quick clicks fall between frames.
   Use **held inputs** (down, hold ~3s, up).
2. Input action x/y are in **GUI space (origin bottom-left, y up)**,
   but Playwright clicks in **page space (origin top-left, y down)**.
   A GUI point (x, y) in this 1136x640 game must be clicked at page
   (x, 640 - y).
3. Canvas blankness: decode the screenshot PNG and count distinct
   colors (drawImage returns blank without preserveDrawingBuffer).
4. `bob` without a command only **builds**; the bundle is written only
   when the `bundle` command is passed.
5. Keys are event-driven: a SHORT 150ms tap is reliable; a long hold
   risks OS key-repeat toggling P/A back to where they started.
6. The autoplay bot wins level 1 in ~25s at headless FPS, so the
   verify does its slow manual checks (parcel swap, wear/unwear)
   before the first DELIVER.

## Files

- `main/` - `game.script` (controller/save/GD/music), `gui.gui_script`
  (all screens, post office, rail, pigeon, input, animations),
  `outfit.lua` (pure outfit model: totals, deliver, stars, best plan),
  `levels.lua` (12 level defs + endless), `audio.lua`, `gd_ads.lua`
- `art/` - PIL-drawn PNGs + `atlas.atlas`
- `audio/` - synthesized WAVs + `.sound` files + `audio.go`
- `tools/` - `make_art.py`, `synth_audio.py`, `pack_gd_upload.py`,
  `make_thumbnails.py`
- `input/game.input_binding` - mouse + touch + keyboard
- `verify/` - Playwright verification script + level sweep + screenshots

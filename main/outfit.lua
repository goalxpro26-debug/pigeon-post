-- Pigeon Post: pure outfit model. No GUI, no Defold APIs - the
-- autoplay bot and the GUI both drive through this module.
--
-- One outfit: 5 slots (hat, top, bottoms, shoes, bag). Each garment
-- scores 0-5 on BOTH of the client's fighting rules. Both rule totals
-- must reach the level threshold to deliver and win.
-- The rail holds 2 garments per slot (fewer from level 7). Each level
-- the pigeon delivers ONE parcel garment (fresh from the wash: +1 on
-- both rules, capped at 5); hanging it means taking one garment down
-- in that slot. From level 5 one garment is DAMP (fresh wash, -1 on
-- rule A). Score = (A + B) * 10 + margin * 15 + 100 if neat (no worn
-- garment below 2 on either rule) + 50 if the parcel garment is worn.
-- Missions: reach (just win), score (score target), neat, margin
-- (both rules >= threshold + 3). Mission is a bonus flag: winning
-- needs both thresholds; the mission decides the win-panel line.
local levels = require("main.levels")

local M = {}

M.PARCEL_BONUS = 50
M.NEAT_BONUS = 100

function M.new(def)
  local s = {
    def = def,
    endless = def.endless or false,
    -- rail[cat] = list of catalog indices currently on the rail.
    rail = {},
    -- outfit[cat] = catalog idx worn, 0 = empty.
    outfit = { hat = 0, top = 0, bottoms = 0, shoes = 0, bag = 0 },
    -- parcel: "pending" (pigeon just arrived), "hung", "left".
    parcel_state = "pending",
    parcel_slot = def.parcel_slot,
    parcel_idx = def.parcel_idx,
    damp_slot = def.damp_slot,
    damp_idx = def.damp_idx,
    -- swap mode: after HANG IT, the player must tap a rail garment in
    -- the parcel slot to take it down (unless the slot has an empty hook).
    swap_mode = false,
    score = 0,
    over = false,
    won = false,
    reason = nil,
    mission_ok = false,
    stars = 0,
    -- endless only
    clients = 0,
    fails = 0,
    total_score = 0,
  }
  for _, cat in ipairs(levels.CATS) do
    s.rail[cat] = {}
    for _, idx in ipairs(def.rail[cat] or {}) do
      s.rail[cat][#s.rail[cat] + 1] = idx
    end
  end
  return s
end

-- Is this garment the damp one?
function M.is_damp(s, cat, idx)
  return s.damp_slot == cat and s.damp_idx == idx
end

-- Is this garment the parcel garment?
function M.is_parcel(s, cat, idx)
  return s.parcel_slot == cat and s.parcel_idx == idx
    and s.parcel_state == "hung"
end

-- Effective (A, B) scores of a garment in this level's state.
function M.garment_scores(s, cat, idx)
  local g = levels.garment(cat, idx)
  if not g then return 0, 0 end
  local a, b = g.a, g.b
  if M.is_damp(s, cat, idx) then a = math.max(0, a - 1) end
  if M.is_parcel(s, cat, idx) then
    a = math.min(5, a + 1)
    b = math.min(5, b + 1)
  end
  return a, b
end

-- Rule totals for the current outfit; neat = every worn garment has
-- both scores >= 2; filled = number of non-empty slots.
function M.totals(s, outfit)
  outfit = outfit or s.outfit
  local A, B = 0, 0
  local neat = true
  local filled = 0
  for _, cat in ipairs(levels.CATS) do
    local idx = outfit[cat] or 0
    if idx > 0 then
      filled = filled + 1
      local a, b = M.garment_scores(s, cat, idx)
      A = A + a
      B = B + b
      if a < 2 or b < 2 then neat = false end
    end
  end
  return A, B, neat, filled
end

-- Is the parcel garment worn in this outfit?
function M.parcel_worn(s, outfit)
  outfit = outfit or s.outfit
  return s.parcel_state == "hung"
    and (outfit[s.parcel_slot] or 0) == s.parcel_idx
end

-- Score for an outfit: (A+B)*10 + margin*15 + neat 100 + parcel 50.
function M.score_for(s, outfit)
  local T = s.def.threshold
  local A, B, neat, filled = M.totals(s, outfit)
  local sc = (A + B) * 10 + (A - T + B - T) * 15
  if neat and filled == 5 then sc = sc + M.NEAT_BONUS end
  if M.parcel_worn(s, outfit) then sc = sc + M.PARCEL_BONUS end
  return sc
end

-- Mission check for an outfit + score.
function M.mission_met(s, outfit, score)
  local m = s.def.mission
  if not m then return true end
  local T = s.def.threshold
  local A, B, neat, filled = M.totals(s, outfit)
  if m.type == "score" then
    return score >= (m.target or 0)
  elseif m.type == "neat" then
    return neat and filled == 5
  elseif m.type == "margin" then
    return A >= T + 3 and B >= T + 3
  end
  return true
end

function M.winnable(s, outfit)
  local T = s.def.threshold
  local A, B, _, filled = M.totals(s, outfit)
  return filled == 5 and A >= T and B >= T
end

function M.stars_for(s, score)
  local th = s.def.stars or { 0, 0, 0 }
  if (th[3] or 0) > 0 and score >= th[3] then return 3 end
  if (th[2] or 0) > 0 and score >= th[2] then return 2 end
  return 1
end

-- Wear a rail garment (tap again to take it off). Returns true if
-- the outfit changed.
function M.wear(s, cat, idx)
  if s.over then return false end
  if s.parcel_state == "pending" then return false end
  if s.swap_mode then return false end
  -- must be on the rail
  local on_rail = false
  for _, ri in ipairs(s.rail[cat] or {}) do
    if ri == idx then on_rail = true break end
  end
  if not on_rail then return false end
  if s.outfit[cat] == idx then
    s.outfit[cat] = 0
  else
    s.outfit[cat] = idx
  end
  return true
end

-- Leave the parcel (discard it for this level).
function M.leave_parcel(s)
  if s.parcel_state ~= "pending" then return false end
  s.parcel_state = "left"
  return true
end

-- Start hanging the parcel: if the slot has an empty hook, hang it
-- at once; otherwise enter swap mode (player taps a rail garment in
-- the parcel slot to take it down). Returns "hung", "swap" or nil.
function M.start_hang_parcel(s)
  if s.parcel_state ~= "pending" then return nil end
  if #s.rail[s.parcel_slot] < 2 then
    s.parcel_state = "hung"
    s.rail[s.parcel_slot][#s.rail[s.parcel_slot] + 1] = s.parcel_idx
    return "hung"
  end
  s.swap_mode = true
  return "swap"
end

-- In swap mode: take a rail garment down and hang the parcel in its
-- place. Returns true on success.
function M.swap_take_down(s, cat, idx)
  if not s.swap_mode then return false end
  if cat ~= s.parcel_slot then return false end
  if idx == s.parcel_idx then return false end
  local rail = s.rail[cat]
  for i, ri in ipairs(rail) do
    if ri == idx then
      table.remove(rail, i)
      rail[#rail + 1] = s.parcel_idx
      s.parcel_state = "hung"
      s.swap_mode = false
      -- if the removed garment was worn, the slot is now empty
      if s.outfit[cat] == idx then s.outfit[cat] = 0 end
      return true
    end
  end
  return false
end

function M.cancel_swap(s)
  s.swap_mode = false
end

-- Options per slot for the exhaustive search. `with_parcel` true
-- means the parcel is hung (and one rail garment in its slot is
-- considered removed - but any outfit wearing the parcel does not
-- wear that garment anyway, so all rail garments stay options).
local function options_for(s, with_parcel)
  local opts = {}
  for _, cat in ipairs(levels.CATS) do
    local o = {}
    for _, idx in ipairs(s.rail[cat] or {}) do o[#o + 1] = idx end
    if with_parcel and cat == s.parcel_slot
        and s.parcel_state ~= "left" then
      local has = false
      for _, idx in ipairs(o) do
        if idx == s.parcel_idx then has = true break end
      end
      if not has then o[#o + 1] = s.parcel_idx end
    end
    opts[cat] = o
  end
  return opts
end

-- Exhaustive search over all outfits (<= 3^5 = 243 combos).
-- Returns the best outfit table + whether it wears the parcel.
-- Key: mission first, then score, then total rules.
local function search_best(s, with_parcel)
  local opts = options_for(s, with_parcel)
  -- If any slot has no options, no outfit is possible.
  for _, cat in ipairs(levels.CATS) do
    if #opts[cat] == 0 then return nil end
  end
  local best = nil
  local best_key = nil
  local function consider(outfit)
    -- In the with-parcel branch the parcel counts as hung for the
    -- whole evaluation (boost +1/+1), matching the Python sim.
    local saved = s.parcel_state
    if with_parcel then s.parcel_state = "hung" end
    local T = s.def.threshold
    local A, B, neat, filled = M.totals(s, outfit)
    if filled < 5 or A < T or B < T then
      s.parcel_state = saved
      return
    end
    local sc = M.score_for(s, outfit)
    local mok = M.mission_met(s, outfit, sc)
    local pw = (outfit[s.parcel_slot] or 0) == s.parcel_idx
    s.parcel_state = saved
    local key = (mok and 100000 or 0) + sc * 10 + (A + B)
    if not best_key or key > best_key then
      best_key = key
      best = { outfit = {}, score = sc, A = A, B = B,
               neat = neat, mission_ok = mok, parcel_worn = pw }
      for _, cat in ipairs(levels.CATS) do
        best.outfit[cat] = outfit[cat]
      end
    end
  end
  -- Recursive enumeration (5 slots, small).
  local cur = {}
  local function rec(i)
    if i > #levels.CATS then
      consider(cur)
      return
    end
    local cat = levels.CATS[i]
    for _, idx in ipairs(opts[cat]) do
      cur[cat] = idx
      rec(i + 1)
    end
  end
  rec(1)
  return best
end

-- The bot's plan: best outfit with the parcel hung vs without it.
-- Returns { outfit, parcel (bool), score, A, B, mission_ok } or nil
-- if no outfit meets both thresholds.
function M.best_plan(s)
  local without = search_best(s, false)
  local with_p = nil
  if s.parcel_state == "pending" then
    with_p = search_best(s, true)
  elseif s.parcel_state == "hung" then
    with_p = search_best(s, true)
  end
  local pick = nil
  local function key_of(b)
    if not b then return -1 end
    return (b.mission_ok and 100000 or 0) + b.score * 10 + (b.A + b.B)
  end
  if with_p and key_of(with_p) >= key_of(without) then
    pick = with_p
    pick.parcel = true
  elseif without then
    pick = without
    pick.parcel = false
  elseif with_p then
    pick = with_p
    pick.parcel = true
  end
  return pick
end

-- Deliver the outfit. Returns win/lose; sets score/stars/reason.
function M.deliver(s)
  if s.over then return false end
  local A, B, neat, filled = M.totals(s)
  local sc = M.score_for(s)
  s.score = sc
  if filled < 5 then
    s.over = true
    s.won = false
    s.reason = "Not fully dressed! " .. filled .. " of 5 slots filled."
    return false
  end
  local T = s.def.threshold
  if A < T or B < T then
    s.over = true
    s.won = false
    local short = {}
    if A < T then
      short[#short + 1] = s.def.rule_a .. " " .. A .. "/" .. T
    end
    if B < T then
      short[#short + 1] = s.def.rule_b .. " " .. B .. "/" .. T
    end
    s.reason = "The client is not happy: " ..
      table.concat(short, " and ") .. " too low!"
    return false
  end
  s.over = true
  s.won = true
  s.mission_ok = M.mission_met(s, s.outfit, sc)
  s.stars = M.stars_for(s, sc)
  s.reason = nil
  return true
end

return M

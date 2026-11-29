-- Pigeon Post: garment catalog, rule pairs, level definitions.
-- 12 clients at a tiny Oaxaca post office. Every client has TWO
-- delivery rounds whose dress codes FIGHT each other (e.g. Formal for
-- the town hall vs Cool for the midday sun). Each garment scores 0-5
-- on BOTH rules; one outfit must satisfy BOTH thresholds to win.
-- The wardrobe is ONE rail with limited hooks: 2 garments per slot
-- (10 hooks) in early levels; from level 7 two slots keep only 1
-- garment (8 hooks). Each level a pigeon delivers ONE fresh parcel
-- garment (fresh from the wash: +1 on both rules, capped at 5); to
-- hang it you must take one garment down in that slot.
-- From level 5 one slot's garments are DAMP (fresh wash, -1 on rule A).
--
-- Design verified in /tmp/pp-sim.py (Python mirror of this file):
-- every level has 4-48 feasible outfits; the exhaustive bot wins all
-- 12. Thresholds: 14,14,15,15,16,16,17,17,17,17,17,17.
-- Missions rotate: reach / score / neat / margin.
local M = {}

M.CATS = { "hat", "top", "bottoms", "shoes", "bag" }
M.CAT_LABELS = { hat = "HAT", top = "TOP", bottoms = "BOTTOMS",
                 shoes = "SHOES", bag = "BAG" }

-- Garment catalog: 4 per slot. Each: name, rule-A score, rule-B score.
-- Profiles: A-lean (5,2), B-lean (2,5), balanced (4,4)/(4,3), mid (3,3)/(3,4).
M.GARMENTS = {
  hat = {
    { name = "Top Hat", a = 5, b = 2 },
    { name = "Sun Hat", a = 2, b = 5 },
    { name = "Red Cap", a = 4, b = 4 },
    { name = "Beanie", a = 3, b = 3 },
  },
  top = {
    { name = "Tailored Jacket", a = 5, b = 2 },
    { name = "Breezy Shirt", a = 2, b = 5 },
    { name = "Embroidered Blouse", a = 4, b = 4 },
    { name = "Work Vest", a = 3, b = 4 },
  },
  bottoms = {
    { name = "Pressed Trousers", a = 5, b = 2 },
    { name = "Light Shorts", a = 2, b = 5 },
    { name = "Rain Trousers", a = 4, b = 3 },
    { name = "Flared Skirt", a = 3, b = 4 },
  },
  shoes = {
    { name = "Polished Shoes", a = 5, b = 2 },
    { name = "Sandals", a = 2, b = 5 },
    { name = "Rain Boots", a = 4, b = 3 },
    { name = "Sneakers", a = 3, b = 4 },
  },
  bag = {
    { name = "Leather Satchel", a = 5, b = 2 },
    { name = "Straw Tote", a = 2, b = 5 },
    { name = "Mail Pouch", a = 4, b = 4 },
    { name = "Backpack", a = 3, b = 3 },
  },
}

function M.garment(cat, idx)
  local list = M.GARMENTS[cat]
  if not list or not idx or idx < 1 or idx > #list then return nil end
  return list[idx]
end

function M.count(cat)
  return #M.GARMENTS[cat]
end

-- The two fighting dress codes per level (rule A name, rule B name).
M.PAIRS = {
  { "Formal", "Cool" }, { "Rainproof", "Neat" }, { "Bright", "Quiet" },
  { "Sturdy", "Smart" }, { "Warm", "Light" }, { "Festive", "Practical" },
  { "Crisp", "Soft" }, { "Bold", "Calm" }, { "Neat", "Wild" },
  { "Smart", "Cosy" }, { "Sharp", "Gentle" }, { "Grand", "Simple" },
}

M.CLIENTS = {
  "Mayor's Clerk", "Wedding Planner", "Mountain Guide", "Market Vendor",
  "School Teacher", "Fiesta Dancer", "Baker", "Postmaster",
  "Tour Guide", "Grandmother", "Mariachi", "Bride",
}

M.THRESH = { 14, 14, 15, 15, 16, 16, 17, 17, 17, 17, 17, 17 }

-- Mission types: "reach" (just win), "score" (score target),
-- "neat" (no worn garment below 2 on either rule), "margin"
-- (both rules met with +3 margin). Mission is a bonus flag, like
-- Pigeon Post: winning needs both thresholds; the mission decides
-- the "Mission complete!" line and the bot prefers mission outfits.
M.MISSIONS = {
  { type = "reach", target = 0,
    text = "Dress the client for both rounds" },
  { type = "margin", target = 0,
    text = "Beat BOTH rules by 3 or more" },
  { type = "margin", target = 0,
    text = "Beat BOTH rules by 3 or more" },
  { type = "margin", target = 0,
    text = "Beat BOTH rules by 3 or more" },
  { type = "score", target = 480,
    text = "Score 480 or more" },
  { type = "margin", target = 0,
    text = "Beat BOTH rules by 3 or more" },
  { type = "neat", target = 0,
    text = "No garment below 2 on either rule" },
  { type = "score", target = 500,
    text = "Score 500 or more" },
  { type = "neat", target = 0,
    text = "No garment below 2 on either rule" },
  { type = "score", target = 520,
    text = "Score 520 or more" },
  { type = "neat", target = 0,
    text = "No garment below 2 on either rule" },
  { type = "score", target = 470,
    text = "Score 470 or more" },
}

-- Star thresholds by score (from the sim: bot max scores are
-- 655/655/625/625/545/620/565/565/565/590/540/515).
M.STARS = {
  { 490, 575, 635 }, { 490, 575, 635 }, { 465, 545, 605 },
  { 465, 545, 605 }, { 385, 465, 525 }, { 460, 540, 600 },
  { 405, 485, 545 }, { 405, 485, 545 }, { 405, 485, 545 },
  { 430, 510, 570 }, { 380, 460, 520 }, { 355, 435, 495 },
}

-- Slots that keep only ONE garment on the rail from level 7
-- (8 hooks instead of 10). Two slots per level.
M.TIGHT = {
  [7] = { hat = true, bag = true },
  [8] = { top = true, shoes = true },
  [9] = { bottoms = true, hat = true },
  [10] = { top = true, bag = true },
  [11] = { shoes = true, hat = true },
  [12] = { bottoms = true, bag = true },
}

-- Which slot holds the damp garment from level 5 (its first rail
-- garment is damp: -1 on rule A).
M.DAMP_SLOT = {
  [5] = "top", [6] = "shoes", [7] = "bottoms", [8] = "hat",
  [9] = "bag", [10] = "top", [11] = "bottoms", [12] = "shoes",
}

-- Rail for level n: per slot, the catalog indices on the rail.
-- Pairs rotate: (1,3),(2,4),(3,1),(4,2) by (level + slot index).
-- A tight slot keeps only the garment with the higher (A+B) total.
function M.rail_for(n)
  local rail = {}
  for si, cat in ipairs(M.CATS) do
    local a = ((n + si - 1) % 4) + 1
    local b = ((n + si + 1) % 4) + 1
    local idxs = { a, b }
    local tight = M.TIGHT[n] and M.TIGHT[n][cat]
    if n >= 7 and tight then
      local ga = M.GARMENTS[cat][a]
      local gb = M.GARMENTS[cat][b]
      if (ga.a + ga.b) >= (gb.a + gb.b) then idxs = { a }
      else idxs = { b } end
    end
    rail[cat] = idxs
  end
  return rail
end

-- The pigeon's parcel: first catalog item NOT on the rail, for a
-- rotating slot. Fresh from the wash: +1 on both rules, capped at 5.
function M.parcel_for(n)
  local rail = M.rail_for(n)
  local slot = M.CATS[((n * 2 + 1) % 5) + 1]
  local on_rail = {}
  for _, idx in ipairs(rail[slot]) do on_rail[idx] = true end
  for idx = 1, 4 do
    if not on_rail[idx] then return slot, idx end
  end
  return slot, 1
end

-- The damp garment for level n: slot, idx or nil, nil.
function M.damp_for(n)
  if n < 5 then return nil, nil end
  local slot = M.DAMP_SLOT[n]
  if not slot then return nil, nil end
  local rail = M.rail_for(n)
  return slot, rail[slot][1]
end

-- Full level def (rail + parcel + damp resolved).
function M.level_def(n)
  local pair = M.PAIRS[n]
  local ps, pi = M.parcel_for(n)
  local ds, di = M.damp_for(n)
  return {
    number = n,
    name = M.CLIENTS[n],
    rule_a = pair[1],
    rule_b = pair[2],
    threshold = M.THRESH[n],
    mission = M.MISSIONS[n],
    stars = M.STARS[n],
    rail = M.rail_for(n),
    parcel_slot = ps,
    parcel_idx = pi,
    damp_slot = ds,
    damp_idx = di,
  }
end

M.LEVELS = {}
for i = 1, 12 do M.LEVELS[i] = M.level_def(i) end

-- Endless: clients keep coming. Rule pair cycles, threshold creeps
-- 14 -> 17 and caps there (18+ gets too tight on a tight rail).
-- Rail/parcel/damp keep rotating by client number (n = 12 + client).
function M.endless_def(client)
  local n = 12 + client
  local pair = M.PAIRS[((client - 1) % #M.PAIRS) + 1]
  local ps, pi = M.parcel_for(n)
  local ds, di = M.damp_for(n)
  local th = math.min(17, 14 + math.floor((client - 1) / 2))
  local mission = { type = "reach", target = 0,
    text = "Dress the client for both rounds" }
  if client % 3 == 0 then
    mission = { type = "score", target = 450,
      text = "Score 450 or more" }
  elseif client % 3 == 1 and client > 1 then
    mission = { type = "neat", target = 0,
      text = "No garment below 2 on either rule" }
  end
  return {
    number = client,
    name = M.CLIENTS[((client - 1) % #M.CLIENTS) + 1],
    rule_a = pair[1],
    rule_b = pair[2],
    threshold = th,
    mission = mission,
    stars = { 300, 400, 500 },
    rail = M.rail_for(n),
    parcel_slot = ps,
    parcel_idx = pi,
    damp_slot = ds,
    damp_idx = di,
    endless = true,
  }
end

return M


local realm, hero = "Area 52 - Free-Pick", true
local known, frames = {}, {}
function GetRealmName() return realm end
C_Player = { IsHero = function() return hero end }
function IsSpellKnown(spell) return known[spell] or false end
function CreateFrame()
    local frame = { handlers = {} }
    function frame:RegisterEvent() end
    function frame:SetScript(event, callback) self.handlers[event] = callback end
    frames[#frames + 1] = frame
    return frame
end
StaticPopupDialogs, SlashCmdList = {}, {}
local oldCertification = function() end
ModTooltipSetSpell = { Area52Certification = oldCertification }
dofile(arg[1])
frames[1].handlers.OnEvent(frames[1], "ADDON_LOADED")
assert(ModTooltipSetSpell.Area52Certification == oldCertification)
local callback = assert(ModTooltipSetSpell.Area52CarnageRequirements)
local file = assert(io.open(arg[2], "rb"))
local original = file:read("*a")
file:close()
local left = { text = original }
function left:GetText() return self.text end
function left:SetText(text) self.text = text end
local labels = { "Requires Bear Form", "Requires Rend", "Requires Taste for Blood (Rank 3)" }
for mask = 0, 7 do
    known = { [5487] = mask % 2 == 1, [772] = math.floor(mask / 2) % 2 == 1,
        [56638] = math.floor(mask / 4) % 2 == 1 }
    left.text = original
    callback(nil, left, nil, 986008)
    for index, label in ipairs(labels) do
        local met = math.floor(mask / 2 ^ (index - 1)) % 2 == 1
        local color = met and "|cff00ff00" or "|cffff0000"
        assert(left.text:find(color .. label .. "|r", 1, true), label)
    end
end
for _, rank in ipairs({56636, 56637}) do
    known = { [rank] = true }
    left.text = original
    callback(nil, left, nil, 986008)
    assert(left.text:find("|cffff0000Requires Taste for Blood (Rank 3)|r", 1, true))
end
known = { [9634] = true, [47465] = true, [56638] = true }
left.text = original
callback(nil, left, nil, 986008)
for _, label in ipairs(labels) do assert(left.text:find("|cff00ff00" .. label .. "|r", 1, true)) end
known = {}
callback(nil, left, nil, 986008)
for _, label in ipairs(labels) do assert(left.text:find("|cffff0000" .. label .. "|r", 1, true)) end
known = { [772] = true }
callback(nil, left, nil, 986011)
assert(left.text:find("|cff00ff00Requires Rend|r", 1, true))
left.text = original
known = { [5487] = true, [772] = true, [56638] = true }
callback(nil, left, nil, 772)
assert(left.text == original)
realm = "Other realm"
callback(nil, left, nil, 986008)
assert(left.text == original)
realm, hero = "Area 52 - Free-Pick", false
callback(nil, left, nil, 986008)
assert(left.text == original)
hero = true
left.text = nil
callback(nil, left, nil, 986008)
assert(left.text == nil)
print("PASS actual Lua 5.1 helper: eight requirement combinations, exact Rank 3, lower-rank rejection, upgrades, unlearn refresh, realm isolation and certification callback preservation")

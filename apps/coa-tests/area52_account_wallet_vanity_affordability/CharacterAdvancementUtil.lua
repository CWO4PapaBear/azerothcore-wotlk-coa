CharacterAdvancementUtil = {}

local ClassConversions -- defined later

local function IsConquestOfAzerothPlayer()
    local _, _, classID = UnitClass("player")
    return classID and classID >= 12 and classID <= 32
end

function CharacterAdvancementUtil.AreTalentGatesEnabled()
    return CA_USE_GATES_DEBUG and not C_GameMode:IsGameModeActive(Enum.GameMode.WildCard)
end

function CharacterAdvancementUtil.GetTalentRankSpellByID(internalID, rank)
    local entry = C_CharacterAdvancement.GetEntryByInternalID(internalID)

    if not entry then
        return
    end

    local rankSpellID = entry.Spells[rank or 1]
    if not rankSpellID then
        return
    end

    return rankSpellID
end

function CharacterAdvancementUtil.GetTalentRankSpellBySpellID(spellID, rank)
    local entry = C_CharacterAdvancement.GetEntryBySpellID(spellID)

    if not entry then
        return
    end

    local rankSpellID = entry.Spells[rank or 1]
    if not rankSpellID then
        return
    end

    return rankSpellID
end

function CharacterAdvancementUtil.GetSpellByID(internalID)
    local entry = C_CharacterAdvancement.GetEntryByInternalID(internalID)

    if not entry then
        return
    end

    return entry.Spells[1]
end

function CharacterAdvancementUtil.GetIDBySpellID(spellID)
    local entry = C_CharacterAdvancement.GetEntryBySpellID(spellID)

    if not entry then
        return
    end

    return entry.ID
end 

function CharacterAdvancementUtil.GetInvestmentByID(internalID)
    local entry = C_CharacterAdvancement.GetEntryByInternalID(internalID)

    if not entry then
        return
    end
    
    local currentRank = C_CharacterAdvancement.GetTalentRankByID(internalID)

    if currentRank then
        local spellID = entry.Spells[currentRank] or entry.Spells[1]
        local aeCost = C_CharacterAdvancement.GetAbilityEssenceCost(spellID)
        local teCost = C_CharacterAdvancement.GetTalentEssenceCost(spellID)
        if C_GameMode:IsGameModeActive(Enum.GameMode.WildCard) then
            return aeCost, teCost -- wc talents only cost 1x
        end
        return aeCost * currentRank, teCost * currentRank
    else
        local spellID = entry.Spells[1]
        local aeCost = C_CharacterAdvancement.GetAbilityEssenceCost(spellID)
        local teCost = C_CharacterAdvancement.GetTalentEssenceCost(spellID)
        return aeCost, teCost
    end
end 

function CharacterAdvancementUtil.GetInvestmentBySpellID(spellID)
    local entry = C_CharacterAdvancement.GetEntryBySpellID(spellID)

    if not entry then
        return
    end
    
    local currentRank = C_CharacterAdvancement.GetTalentRankBySpellID(spellID)

    if currentRank then
        local aeCost = C_CharacterAdvancement.GetAbilityEssenceCost(spellID)
        local teCost = C_CharacterAdvancement.GetTalentEssenceCost(spellID)
        if C_GameMode:IsGameModeActive(Enum.GameMode.WildCard) then
            return aeCost, teCost -- wc talents only cost 1x
        end
        return aeCost * currentRank, teCost * currentRank
    else
        local aeCost = C_CharacterAdvancement.GetAbilityEssenceCost(spellID)
        local teCost = C_CharacterAdvancement.GetTalentEssenceCost(spellID)
        return aeCost, teCost
    end
end

local function FormatConfirmReason(reason, noCostString)
    local msg
    -- include / remove mastery spell
    if reason.Error == Enum.CAConfirmReason.IncludesMastery or reason.Error == Enum.CAConfirmReason.RemovesMastery then
        msg = _G[reason.Error] or reason
        local entry = C_CharacterAdvancement.GetEntryByInternalID(reason.Arg1)
        local name = entry and entry.Name or reason.Arg1
        msg = msg:format(name)
        
    -- reset all deactivates build
    elseif reason.Error == Enum.CAConfirmReason.AllTalentsDeactivateBuild or reason.Error == Enum.CAConfirmReason.AllAbilitiesDeactivateBuild then
        msg = "\n"..CA_CONFIRM_UNLEARN_DEACTIVATE_BUILD
        
    -- cost of unlearning
    else
        -- only includes cost string once
        local formatter = noCostString and "%s" or CA_CONFIRM_COST
        -- marks (arg1 = amount)
        if reason.Error == Enum.CAConfirmReason.Marks or reason.Error == Enum.CAConfirmReason.AllTalentsMarks or reason.Error == Enum.CAConfirmReason.AllAbilitiesMarks then
            local item = Item:CreateFromID(ItemData.MARK_OF_ASCENSION)
            msg = formatter:format(reason.Arg1 .. "  " .. item:GetIconLink(20))
        -- gold (arg1 = amount)
        elseif reason.Error == Enum.CAConfirmReason.Gold or reason.Error == Enum.CAConfirmReason.AllTalentsGold or reason.Error == Enum.CAConfirmReason.AllAbilitiesGold then
            msg = formatter:format(GetCoinTextureString(reason.Arg1))
        -- tokens (any itemID, arg1 = itemID, arg2 = amount)
        elseif reason.Error == Enum.CAConfirmReason.Token then
            local item = Item:CreateFromID(reason.Arg1)
            msg = formatter:format(reason.Arg2 .. "  " .. item:GetIconLink(20))
        elseif reason.Error == Enum.CAConfirmReason.AllTalentsToken or reason.Error == Enum.CAConfirmReason.AllAbilitiesToken then
            local item = Item:CreateFromID(reason.Arg1)
            msg = formatter:format(reason.Arg2 .. "  " .. item:GetIconLink(20))
        end
        noCostString = noCostString or true
    end
    
    return msg or "", noCostString
end

function CharacterAdvancementUtil.ConfirmOrLearnID(internalID, preserveFilter)
    local shouldConfirm, reasons = C_CharacterAdvancement.ShouldConfirmLearnID(internalID)
    if CharacterAdvancement then
        CharacterAdvancement.preserveFilter = preserveFilter
    end
    if not shouldConfirm then
        C_CharacterAdvancement.LearnID(internalID)
        return false
    end
    
    local confirmString = ""
    local formatted, noCostString
    for _, reason in pairs(reasons) do
        formatted, noCostString = FormatConfirmReason(reason, noCostString)
        confirmString = confirmString .. "\n" .. formatted
    end
    
    local spellList
    if type(internalID) == "number" then
        spellList = LinkUtil:GetSpellLinkInternalID(internalID)
    else
        for _, id in ipairs(internalID) do
            spellList = (spellList and spellList .. "|n" or "") .. LinkUtil:GetSpellLinkInternalID(id)
        end
    end
    StaticPopup_Show("CONFIRM_LEARN_S", spellList, confirmString, internalID)
    return true
end

function CharacterAdvancementUtil.IsSwapSuggestion(internalID)
    if CharacterAdvancement then
        local _, isInvertedSwap = CharacterAdvancementUtil.IsSwapping()

        for _, v in pairs(CharacterAdvancement.swapSuggestions) do
            if isInvertedSwap then
                if v.ExistingEntry.Entry == internalID then
                    return v.ExistingEntry, v
                end
            else
                if v.UpdatedEntries[1].Entry == internalID then
                    return v.UpdatedEntries[1], v
                end
            end
        end
    end
end

function CharacterAdvancementUtil.IsSwapping()
    if CharacterAdvancement then
        if CharacterAdvancement.markedForSwap then
            return CharacterAdvancement.markedForSwap[1], CharacterAdvancement.markedForSwap[2]
        else
            return nil
        end
    end
end

function CharacterAdvancementUtil.UpdateSwapSuggestionsForClass(classType)
    if not CharacterAdvancement or not CharacterAdvancement.markedForSwap then
        return
    end

    local sourceEntry, isInvertedSwap = CharacterAdvancementUtil.IsSwapping()
    if isInvertedSwap then
        return
    end

    CharacterAdvancement.swapSuggestions = {}
    if not classType then
        return
    end

    CharacterAdvancement.swapSuggestionsByClass = CharacterAdvancement.swapSuggestionsByClass or {}
    local swapSuggestions = CharacterAdvancement.swapSuggestionsByClass[classType]
    if swapSuggestions == nil then
        swapSuggestions = C_CharacterAdvancement.GetEntriesAvailableForSwapInClass({Entry = sourceEntry, NewCARank = 0}, classType)
        CharacterAdvancement.swapSuggestionsByClass[classType] = swapSuggestions
    end

    CharacterAdvancement.swapSuggestions = swapSuggestions
end

function CharacterAdvancementUtil.AttemptSwap(internalID)
    if CharacterAdvancement then
        local sourceEntry = CharacterAdvancement.markedForSwap

        if not sourceEntry then
            return
        end

        local _, swapData = CharacterAdvancementUtil.IsSwapSuggestion(internalID)

        if not swapData then
            return
        end

        if C_CharacterAdvancement.CanSwapEntriesByID(swapData) then
            C_CharacterAdvancement.SwapEntriesByID(swapData)
            CharacterAdvancementUtil.ConfirmApplyPendingBuild()
        end
    end

end
function CharacterAdvancementUtil.MarkForSwap(internalID, swapSuggestions, isInvertedSwap)
    local needsUpdate = false

    if not isInvertedSwap then
        isInvertedSwap = false
    end

    if CharacterAdvancement then

        if not internalID then 
            StaticPopup_Hide("CONFIRM_SWAP_S")

            if CharacterAdvancement.markedForSwap then
                needsUpdate = true
            end

            CharacterAdvancement.markedForSwap = nil
            CharacterAdvancement.swapSuggestions = nil
            CharacterAdvancement.swapSuggestionsByClass = nil
        else
            needsUpdate = true
            C_CharacterAdvancement.CancelPendingBuild()
            CharacterAdvancement.markedForSwap = {internalID, isInvertedSwap}
            CharacterAdvancement.swapSuggestions = swapSuggestions or {}
            CharacterAdvancement.swapSuggestionsByClass = isInvertedSwap and nil or {}
            if not isInvertedSwap then
                local classFile = C_CVar.Get("caLastClass")
                CharacterAdvancementUtil.UpdateSwapSuggestionsForClass(CharacterAdvancementUtil.GetClassDBCByFile(classFile))
            end
            StaticPopup_Show("CONFIRM_SWAP_S", LinkUtil:GetSpellLinkInternalID(internalID))
        end

        if needsUpdate then
            CharacterAdvancement:RefreshSaveChangesButton()
            CharacterAdvancement:FullUpdate()
        end
    end
end

local Area52EmptyMastery = { pending = {}, queue = {}, queued = {}, members = {} }
local AREA52_EMPTY_MASTERY_DIALOG = "AREA52_EMPTY_MASTERY_CHOICE"

function Area52EmptyMastery:IsApplicable()
    return GetRealmName() == "Area 52 - Free-Pick" and C_Player and C_Player:IsHero()
        and not (BuildCreatorUtil and BuildCreatorUtil.IsPickingSpells())
end

function Area52EmptyMastery:Spec()
    return SpecializationUtil.GetActiveSpecialization()
end

function Area52EmptyMastery:BelongsTo(entry, masteryID, visited)
    visited = visited or {}
    if not entry or visited[entry.ID] then return false end
    visited[entry.ID] = true
    for _, id in ipairs(entry.Masteries or {}) do
        if id == masteryID then return true end
        if id ~= 0 and self:BelongsTo(C_CharacterAdvancement.GetEntryByInternalID(id), masteryID, visited) then
            return true
        end
    end
    return false
end

function Area52EmptyMastery:IsEmpty(id)
    if not C_CharacterAdvancement.IsKnownID(id) then return false end
    local entry = C_CharacterAdvancement.GetEntryByInternalID(id)
    if not entry or not entry.Spells or not C_CharacterAdvancement.IsMastery(entry.Spells[1]) then return false end
    if not self.members[id] then
        self.members[id] = {}
        for _, member in ipairs(C_CharacterAdvancement.GetAllEntries()) do
            if member.ID ~= id and self:BelongsTo(member, id) then
                self.members[id][#self.members[id] + 1] = member.ID
            end
        end
    end
    for _, memberID in ipairs(self.members[id]) do
        if C_CharacterAdvancement.IsKnownID(memberID) then return false end
    end
    return true
end

function Area52EmptyMastery:Watch(id)
    if not self:IsApplicable() or not C_CharacterAdvancement.IsKnownID(id) then return end
    local entry = C_CharacterAdvancement.GetEntryByInternalID(id)
    if not entry or C_CharacterAdvancement.IsMastery(entry.Spells[1]) then return end
    local masteries = {}
    for _, candidate in ipairs(C_CharacterAdvancement.GetAllEntries()) do
        if candidate.Spells and C_CharacterAdvancement.IsMastery(candidate.Spells[1])
            and C_CharacterAdvancement.IsKnownID(candidate.ID) and self:BelongsTo(entry, candidate.ID) then
            masteries[#masteries + 1] = candidate.ID
        end
    end
    if #masteries == 0 then return end
    self.pending[id] = { masteries = masteries, spec = self:Spec(), expires = GetTime() + 15 }
    if not self.frame then
        self.frame = CreateFrame("Frame")
        self.frame:SetScript("OnUpdate", function(_, elapsed) self:Update(elapsed) end)
    end
    self.frame:Show()
end

function Area52EmptyMastery:Finish(data, remove)
    if not data or self.active ~= data then return end
    self.active = nil
    self.queued[data.id] = nil
    if remove and self:IsApplicable() and self:Spec() == data.spec and self:IsEmpty(data.id) then
        SendAddonMessage("A52REMOVE", tostring(data.id), "WHISPER", UnitName("player"))
    end
end

function Area52EmptyMastery:Update(elapsed)
    self.elapsed = (self.elapsed or 0) + elapsed
    if self.elapsed < 0.1 then return end
    self.elapsed = 0
    if not self:IsApplicable() then
        self.pending = {}; self.queue = {}; self.queued = {}; self.active = nil
        StaticPopup_Hide(AREA52_EMPTY_MASTERY_DIALOG)
        self.frame:Hide()
        return
    end
    local spec = self:Spec()
    for id, request in pairs(self.pending) do
        if request.spec ~= spec or GetTime() >= request.expires then
            self.pending[id] = nil
        elseif not C_CharacterAdvancement.IsKnownID(id) then
            self.pending[id] = nil
            for _, masteryID in ipairs(request.masteries) do
                if not self.queued[masteryID] and self:IsEmpty(masteryID) then
                    self.queued[masteryID] = true
                    self.queue[#self.queue + 1] = { id = masteryID, spec = spec }
                end
            end
        end
    end
    if self.active and (self.active.spec ~= spec or not self:IsEmpty(self.active.id)) then
        self:Finish(self.active, false)
        StaticPopup_Hide(AREA52_EMPTY_MASTERY_DIALOG)
    end
    if not self.active and not StaticPopup_Visible("AREA52_REMOVE_MASTERY_ENTRY") then
        while #self.queue > 0 do
            local data = table.remove(self.queue, 1)
            if data.spec == spec and self:IsEmpty(data.id) then
                StaticPopupDialogs[AREA52_EMPTY_MASTERY_DIALOG] = {
                    text = "You no longer have any abilities belonging to %s.\nDo you want to keep or remove the Mastery?",
                    button1 = "Keep",
                    button2 = "Remove",
                    OnAccept = function(_, selected) self:Finish(selected, false) end,
                    OnButton2 = function(_, selected) self:Finish(selected, true) end,
                    OnHide = function(_, selected) self:Finish(selected, false) end,
                    noCancelOnEscape = true,
                    hideOnEscape = true,
                    timeout = 0,
                    whileDead = false,
                }
                self.active = data
                local entry = C_CharacterAdvancement.GetEntryByInternalID(data.id)
                if not StaticPopup_Show(AREA52_EMPTY_MASTERY_DIALOG, entry.Name, nil, data) then
                    self.active = nil
                    table.insert(self.queue, 1, data)
                end
                break
            else
                self.queued[data.id] = nil
            end
        end
    end
    if not next(self.pending) and #self.queue == 0 and not self.active then self.frame:Hide() end
end


local function Area52ConfirmMasteryRemoval(internalID)
    if GetRealmName() ~= "Area 52 - Free-Pick" or not C_Player or not C_Player:IsHero()
        or type(internalID) ~= "number"
        or (BuildCreatorUtil and BuildCreatorUtil.IsPickingSpells()) then
        return false
    end
    local entry = C_CharacterAdvancement.GetEntryByInternalID(internalID)
    if not entry or not C_CharacterAdvancement.IsKnownID(internalID) then return false end
    local mastery = C_CharacterAdvancement.IsMastery(entry.Spells[1])
    if not mastery and not next(entry.Masteries or {}) then return false end
    if not mastery then
        Area52EmptyMastery:Watch(internalID)
        SendAddonMessage("A52REMOVE", tostring(internalID), "WHISPER", UnitName("player"))
        return true
    end
    StaticPopupDialogs["AREA52_REMOVE_MASTERY_ENTRY"] = {
        text = "%s\n\n%s",
        button1 = ACCEPT,
        button2 = CANCEL,
        OnAccept = function(self, id)
            SendAddonMessage("A52REMOVE", tostring(id), "WHISPER", UnitName("player"))
        end,
        timeout = 0,
        whileDead = false,
        hideOnEscape = true,
    }
    local detail = mastery
        and "Remove this Mastery and all its learned member abilities? Their Ability Essence will be refunded."
        or "Remove only this ability and refund 1 Ability Essence? Your Mastery and other abilities will remain learned."
    StaticPopup_Show("AREA52_REMOVE_MASTERY_ENTRY", entry.Name, detail, internalID)
    return true
end

function CharacterAdvancementUtil.ConfirmOrUnlearnID(internalID, preserveFilter)
    if Area52ConfirmMasteryRemoval(internalID) then return true end
    -- In WildCard mode, unlearn is a reroll and must have Ascension_WildCard
    -- loaded before the server's unlearn/roll-ready events return, so the
    -- addon's handlers register SoF state and drive the dice reveal.
    if C_GameMode:IsGameModeActive(Enum.GameMode.WildCard) then
        if not IsAddOnLoaded("Ascension_WildCard") then
            WildCard_LoadUI()
        end
        local isStartingChoiceActive = false
        local level = UnitLevel("player")
        if level and level <= 9 then
            isStartingChoiceActive = true
        elseif C_Wildcard and C_Wildcard.WillRollStartingAbilities then
            isStartingChoiceActive = C_Wildcard.WillRollStartingAbilities()
        end

        if isStartingChoiceActive then
            if WildCardDice then
                if WildCardDice.ClearStartingChoiceKept then
                    WildCardDice:ClearStartingChoiceKept()
                end
                if WildCardDice.ShowStartingChoicePanel then
                    WildCardDice:ShowStartingChoicePanel("finished")
                end
            end
            return false
        end
    end

    local shouldConfirm, reasons = C_CharacterAdvancement.ShouldConfirmUnlearnID(internalID)
    if CharacterAdvancement then
        CharacterAdvancement.preserveFilter = preserveFilter
    end
    if not shouldConfirm then
        if not C_CharacterAdvancement.UnlearnID(internalID) and C_GameMode:IsGameModeActive(Enum.GameMode.WildCard) then
            aprint("|cffFF0000[WILDCARD] Unlearn request dropped by client (reveal pending). Try again in a moment.|r")
        end
        return false
    end

    local confirmString = ""
    local formatted, noCostString
    for _, reason in pairs(reasons) do
        formatted, noCostString = FormatConfirmReason(reason, noCostString)
        confirmString = confirmString .. "\n" .. formatted
    end

    local spellList
    if type(internalID) == "number" then
        spellList = LinkUtil:GetSpellLinkInternalID(internalID)
    else
        for _, id in ipairs(internalID) do
            spellList = (spellList and spellList .. "|n" or "") .. LinkUtil:GetSpellLinkInternalID(id)
        end
    end

    StaticPopup_Show("CONFIRM_UNLEARN_S", spellList, confirmString, internalID)
    return true
end

function CharacterAdvancementUtil.ConfirmClearBuild()
    CharacterAdvancementUtil.MarkForSwap(nil)
    local clearType = Const.CharacterAdvancement.ClearEverything
    if C_Player:IsCustomClass() then
        clearType = Const.CharacterAdvancement.OnlyClearAllowed
    end
    C_CharacterAdvancement.ClearPendingBuild(clearType)
    local canApply, reason, traversalError, entryID, entryRank, marksCost, goldCost = C_CharacterAdvancement.CanApplyPendingBuild()
    local costString
    if marksCost > 0 then
        local markItem = Item:CreateFromID(ItemData.MARK_OF_ASCENSION)
        local markText = marksCost .. " " .. markItem:GetIconLink(22)

        costString = markText
    end

    if goldCost > 0 then
        costString = costString and (costString .. "\n") or "" .. GetMoneyString(goldCost)
    end

    if costString then
        StaticPopup_Show("CONFIRM_RESET_BUILD", costString)
    else
        StaticPopup_Show("CONFIRM_RESET_BUILD_NO_COST")
    end
    return true
end

function CharacterAdvancementUtil.ConfirmOrUnlearnAllTalents()
    local shouldConfirm, reasons = C_CharacterAdvancement.ShouldConfirmUnlearnAllTalents()
    if not shouldConfirm then
        C_CharacterAdvancement.UnlearnAllTalents()
        return false
    end

    local confirmString = ""
    local formatted, noCostString
    for _, reason in ipairs(reasons) do
        formatted, noCostString = FormatConfirmReason(reason, noCostString)
        confirmString = confirmString .. "\n" .. formatted
    end

    StaticPopup_Show("CONFIRM_UNLEARN_ALL_S", TALENTS, confirmString, C_CharacterAdvancement.UnlearnAllTalents)
    return true
end

function CharacterAdvancementUtil.ConfirmOrUnlearnAllSpells()
    local shouldConfirm, reasons = C_CharacterAdvancement.ShouldConfirmUnlearnAllSpells()
    if not shouldConfirm then
        C_CharacterAdvancement.UnlearnAllSpells()
        return false
    end

    local confirmString = ""
    local formatted, noCostString
    for _, reason in ipairs(reasons) do
        formatted, noCostString = FormatConfirmReason(reason, noCostString)
        confirmString = confirmString .. "\n" .. formatted
    end
    StaticPopup_Show("CONFIRM_UNLEARN_ALL_S", ABILITIES, confirmString, C_CharacterAdvancement.UnlearnAllSpells)
    return true
end

function CharacterAdvancementUtil.ConfirmClearTabBuild(class, tab)
    CharacterAdvancementUtil.MarkForSwap(nil)
    local clearType = Const.CharacterAdvancement.ClearEverything
    if C_Player:IsCustomClass() then
        clearType = Const.CharacterAdvancement.OnlyClearAllowed
    end
    C_CharacterAdvancement.ClearPendingBuildByTab(class, tab, clearType)
    local canApply, reason, traversalError, entryID, entryRank, marksCost, goldCost = C_CharacterAdvancement.CanApplyPendingBuild()
    local costString
    if marksCost > 0 then
        local markItem = Item:CreateFromID(ItemData.MARK_OF_ASCENSION)
        local markText = marksCost .. " " .. markItem:GetIconLink(22)

        costString = markText
    end

    if goldCost > 0 then
        costString = costString and (costString .. "\n") or "" .. GetMoneyString(goldCost)
    end

    if costString then
        StaticPopup_Show("CONFIRM_RESET_BUILD", costString)
    else
        StaticPopup_Show("CONFIRM_RESET_BUILD_NO_COST")
    end
    return true
end


function CharacterAdvancementUtil.ConfirmApplyPendingBuild()
    CharacterAdvancementUtil.MarkForSwap(nil)
    local canApply, reason, traversalError, entryID, entryRank, marksCost, goldCost = C_CharacterAdvancement.CanApplyPendingBuild()
    local costString
    if marksCost > 0 then
        local markItem = Item:CreateFromID(ItemData.MARK_OF_ASCENSION)
        local markText = marksCost .. " " .. markItem:GetIconLink(22)

        costString = markText
    end

    if goldCost > 0 then
        costString = costString and (costString .. "\n") or "" .. GetMoneyString(goldCost)
    end

    if costString then
        StaticPopup_Show("CONFIRM_APPLY_PENDING_BUILD", costString)
    else
        --StaticPopup_Show("CONFIRM_APPLY_PENDING_BUILD_NO_COST")
        CharacterAdvancementUtil.ApplyDraftCheckedPendingBuild(true)
    end
    return true
end

function CharacterAdvancementUtil.IsUnlearnFreeForID(internalID)
    local entry = C_CharacterAdvancement.GetEntryByInternalID(internalID)
    if not entry then
        return
    end
    
    return bit.contains(entry.Flags, Enum.CharacterAdvancementFlag.FreeUnlearn)
end

function CharacterAdvancementUtil.IsUnlearnFreeForSpellID(spellID)
    local entry = C_CharacterAdvancement.GetEntryBySpellID(spellID)
    if not entry then
        return
    end
    
    return bit.contains(entry.Flags, Enum.CharacterAdvancementFlag.FreeUnlearn)
end

function CharacterAdvancementUtil.GetGrantingMasteryBySpellID(spellID)
    local entry = C_CharacterAdvancement.GetEntryBySpellID(spellID)
    if not entry then
        return
    end

    for _, masteryID in ipairs(entry.Masteries) do
        if C_CharacterAdvancement.IsKnownID(masteryID) then
            return masteryID
        end
    end
end

function CharacterAdvancementUtil.GetGrantingMasteryByID(internalID)
    local entry = C_CharacterAdvancement.GetEntryByInternalID(internalID)
    if not entry then
        return
    end

    for _, masteryID in ipairs(entry.Masteries) do
        if C_CharacterAdvancement.IsKnownID(masteryID) then
            return masteryID
        end
    end
end

function CharacterAdvancementUtil.GetBuildWebURL()
    local buildLink = C_CharacterAdvancement.ExportBuild(true)
    if buildLink then
        if IsConquestOfAzerothPlayer() then
            return format("https://ascension.gg/v2/builder/coa/overview/%s", buildLink)
        end

        if C_Realm.IsLive() then
            return format("https://ascension.gg/v2/builder/area-52/overview/%s", buildLink)
        else
            return format("https://ascension.gg/v2/builder/elune/overview/%s", buildLink)
        end
    end
end

function CharacterAdvancementUtil.GetBuildFromURL(url)
    local trimmedURL = strtrim(url or "")
    local rawTalents = trimmedURL:match("[#%?&]talents=([^%s%&#]+)")
    if rawTalents then
        return rawTalents
    end

    local buildLink = trimmedURL:match("overview/([^%s%?#]+)")
    return buildLink or trimmedURL
end

function CharacterAdvancementUtil.SendSystemLearnTalent(internalID, rank)
    local link = LinkUtil:GetTalentLinkByID(internalID, rank)
    if link then
        SendSystemMessage(ERR_LEARN_TALENT_S:format(link))
    end
end

function CharacterAdvancementUtil.SendSystemUpgradeTalent(internalID, rank)
    local link = LinkUtil:GetTalentLinkByID(internalID, rank)
    if link then
        SendSystemMessage(ERR_UPGRADE_TALENT_S:format(link))
    end
end

function CharacterAdvancementUtil.SendSystemLearnSpell(internalID)
    local link = LinkUtil:GetSpellLinkInternalID(internalID)
    if link then
        SendSystemMessage(ERR_LEARN_SPELL_S:format(link))
    end
end

function CharacterAdvancementUtil.InitializeFilter(filter, OnFilterChangedClosure, noKnownFlag)
    filter:RegisterCallback("OnFilterChanged", OnFilterChangedClosure)

    local function IsUsingBuildCreator()
        return BuildCreatorUtil.IsPickingSpells()
    end

    local function IsNotUsingBuildCreator()
        return not BuildCreatorUtil.IsPickingSpells()
    end

    if not noKnownFlag then -- in wildcard mass roll those filters are not needed
        -- known, build creator
        filter:AddFilterOption("FILTER_KNOWN", filter:CreateFilterInfo("CA_FILTER_KNOWN_IN_BUILD", nil, nil, IsUsingBuildCreator))
        filter:AddFilterOption("FILTER_UNKNOWN", filter:CreateFilterInfo("CA_FILTER_UNKNOWN_IN_BUILD", nil, nil, IsUsingBuildCreator))
        -- known, not build creator
        filter:AddFilterOption("FILTER_KNOWN", filter:CreateFilterInfo("CA_FILTER_KNOWN", nil, nil, IsNotUsingBuildCreator))
        filter:AddFilterOption("FILTER_UNKNOWN", filter:CreateFilterInfo("CA_FILTER_UNKNOWN", nil, nil, IsNotUsingBuildCreator))

        filter:AddOptionSpacer()

        -- can add, build creator
        filter:AddFilterOption("FILTER_CAN_ADD", filter:CreateFilterInfo("CA_FILTER_CAN_ADD", nil, nil, IsUsingBuildCreator))
        filter:AddFilterOption("FILTER_CAN_REMOVE", filter:CreateFilterInfo("CA_FILTER_CAN_REMOVE", nil, nil, IsUsingBuildCreator))
        -- can learn, not build creator
        filter:AddFilterOption("FILTER_CAN_LEARN", filter:CreateFilterInfo("CA_FILTER_CAN_LEARN", nil, nil, IsNotUsingBuildCreator))
        filter:AddFilterOption("FILTER_CAN_UNLEARN", filter:CreateFilterInfo("CA_FILTER_CAN_UNLEARN", nil, nil, IsNotUsingBuildCreator))

        -- quality filter
        filter:AddOptionSpacer()
    end

    filter:AddCategoryOption("QUALITY", QUALITY)
    filter:AddSubFilterOption("QUALITY", "FILTER_QUALITY_NORMAL", filter:CreateFilterInfo("ITEM_QUALITY1_DESC", ITEM_QUALITY_COLORS[1]))
    filter:AddSubFilterOption("QUALITY", "FILTER_QUALITY_UNCOMMON", filter:CreateFilterInfo("ITEM_QUALITY2_DESC", ITEM_QUALITY_COLORS[2]))
    filter:AddSubFilterOption("QUALITY", "FILTER_QUALITY_RARE", filter:CreateFilterInfo("ITEM_QUALITY3_DESC", ITEM_QUALITY_COLORS[3]))
    filter:AddSubFilterOption("QUALITY", "FILTER_QUALITY_EPIC", filter:CreateFilterInfo("ITEM_QUALITY4_DESC", ITEM_QUALITY_COLORS[4]))
    filter:AddSubFilterOption("QUALITY", "FILTER_QUALITY_LEGENDARY", filter:CreateFilterInfo("ITEM_QUALITY5_DESC", ITEM_QUALITY_COLORS[5]))

    -- class filter
    filter:AddCategoryOption("CLASS", CLASS)
    -- reborn filter [general | class > specs]
    if IsDefaultClass() then
        filter:AddSubFilterOption("CLASS", "FILTER_CLASS_REBORN_GENERAL", filter:CreateFilterInfo("CA_FILTER_CLASS_REBORN_GENERAL"))
        local class = C_Player:GetClass()
        local classFilterKey = "FILTER_CLASS_REBORN_"..class
        if class == "DEATHKNIGHT" then
            classFilterKey = "FILTER_CLASS_REBORN_DEATH_KNIGHT"
        end
        filter:AddSubFilterOption("CLASS", classFilterKey, filter:CreateFilterInfo(ClassInfoUtil.GetColoredClassName(class), nil, "groupfinder-icon-class-"..class))
    
    else
        -- normal filter [general | classes > specs]
        filter:AddSubFilterOption("CLASS", "FILTER_CLASS_GENERAL", filter:CreateFilterInfo("CA_FILTER_CLASS_GENERAL"))
        for _, class in ipairs(CHARACTER_ADVANCEMENT_CLASS_ORDER) do
            local classFilterKey = "FILTER_CLASS_"..class
            if class == "DEATHKNIGHT" then
                classFilterKey = "FILTER_CLASS_DEATH_KNIGHT"
            end
            filter:AddSubFilterOption("CLASS", classFilterKey, filter:CreateFilterInfo(ClassInfoUtil.GetColoredClassName(class), nil, "groupfinder-icon-class-"..class))
        end
    end

    filter:AddOptionSpacer()
    filter:AddFilterOption("FILTER_TYPE_ABILITY", filter:CreateFilterInfo("CA_FILTER_TYPE_ABILITY"))
    filter:AddFilterOption("FILTER_TYPE_TALENT", filter:CreateFilterInfo("CA_FILTER_TYPE_TALENT"))
    if IsDefaultClass() then
        filter:AddFilterOption("FILTER_TYPE_TRAIT", filter:CreateFilterInfo("CA_FILTER_TYPE_TRAIT"))
    end
end

function CharacterAdvancementUtil.InitializeSpellTagFilter(filter, OnFilterChangedClosure, noKnownFlag)
    CharacterAdvancementUtil.InitializeFilter(filter, OnFilterChangedClosure, noKnownFlag)
    function filter:GetFilter()
        local filters = self.filters

        local filers_no_spell_tags = {}
        local filters_spell_tags = {}

        for filter in pairs(filters) do
            local _,_, spellTagID = string.find(filter, "FILTER_SPELLTAG_(%d+)")
            if spellTagID then
                table.insert(filters_spell_tags, tonumber(spellTagID))
            else
                filers_no_spell_tags[filter] = true
            end
        end

        return filers_no_spell_tags, filters_spell_tags
    end

    filter:AddOptionSpacer()
    --filter:AddCategoryOption("TAGS", "Spell Tags")

    local rootTags = C_CharacterAdvancement.GetRootSpellTagTypes()

    local tags, subTags, tagName, icon

    for _, rootTag in pairs(rootTags) do
        tagName, icon = C_CharacterAdvancement.GetSpellTagTypeDisplayInfo(rootTag)
        if not tagName then
            tagName = "SPELLTAG_CATEGORY"..rootTag
        end
        filter:AddCategoryOption("SPELLTAG_CATEGORY"..rootTag, tagName, nil, icon)

        tags = C_CharacterAdvancement.GetSpellTagTypes(rootTag)

        if tags then
            for _, tagID in pairs(tags) do

                tagName, icon = C_CharacterAdvancement.GetSpellTagTypeDisplayInfo(tagID)

                if not tagName then
                    tagName = "FILTER_SPELLTAG_"..tagID
                end

                filter:AddSubFilterOption("SPELLTAG_CATEGORY"..rootTag, "FILTER_SPELLTAG_"..tagID, filter:CreateFilterInfo(tagName, nil, icon))

                subTags = C_CharacterAdvancement.GetSpellTagTypes(tagID)

                if subTags and next(subTags) then
                    for _, subTagID in pairs(subTags) do
                        tagName, icon = C_CharacterAdvancement.GetSpellTagTypeDisplayInfo(subTagID)

                        if not tagName then
                            tagName = "FILTER_SPELLTAG_"..subTagID
                        end

                        filter:AddSubFilterOption("FILTER_SPELLTAG_"..tagID, "FILTER_SPELLTAG_"..subTagID, filter:CreateFilterInfo(tagName, nil, icon))
                    end
                end
            end
        end
    end
end

function CharacterAdvancementUtil.CanUseBrowser()
    if C_Config.GetBoolConfig("CONFIG_ABILITY_BROWSER_ENABLED") then
        return C_GameMode:IsAnyGameModeActive() and not C_GameMode:IsGameModeActive(Enum.GameMode.Draft, Enum.GameMode.WildCard)
    end
    
    return false
end
function CharacterAdvancementUtil.GetEntryPosition(entry)
    local classFile = CharacterAdvancementUtil.GetClassFileByDBC(entry.Class)
    if Enum.Class[classFile] and Enum.Class[classFile] >= Enum.Class.CustomStart then
        return entry.PositionX, entry.PositionY
    end
    
    return entry.Column, entry.Row
end

function CharacterAdvancementUtil.GetBackgroundAtlas(className, spec)
    if className and spec then
        local atlas = "talents-background-"..className:lower().."-"..spec:lower()
        if AtlasUtil:AtlasExists(atlas) then
            return atlas
        end
    end

    return "talents-background-druid-restoration"
end

function CharacterAdvancementUtil.GetThumbnailAtlas(className, spec)
    if className and spec then
        local atlas = "spec-thumbnail-"..className:lower().."-"..spec:lower()
        if AtlasUtil:AtlasExists(atlas) then
            return atlas
        end
    end

    return "spec-thumbnail-hero-hero"
end

local OkErrors = {
    [Enum.CALearnResult.BadGameMode] = true,
    [Enum.CALearnResult.NotInBattleground] = true,
    --[Enum.CALearnResult.MissingConnection] = true,
    [Enum.CALearnResult.NotInCombat] = true,
    [Enum.CALearnResult.Invulnerable] = true,
    [Enum.CALearnResult.NoWildCard] = true,
    [Enum.CALearnResult.NoDraft] = true,
    [Enum.CALearnResult.NoDead] = true,
    [Enum.CALearnResult.NoTalentEssence] = true,
    [Enum.CALearnResult.NoAbilityEssence] = true,
    --[Enum.CALearnResult.LowLevel] = true,
    --[Enum.CALearnResult.MinAbilityEssenceInvestment] = true,
    --[Enum.CALearnResult.MinTalentEssenceInvestment] = true,
    [Enum.CALearnResult.MaxUncommon] = true,
    [Enum.CALearnResult.MaxRare] = true,
    [Enum.CALearnResult.MaxEpic] = true,
    [Enum.CALearnResult.MaxLegendary] = true,

    [Enum.CAUnlearnResult.MinAbilityEssenceInvestment] = true,
    [Enum.CAUnlearnResult.MinTalentEssenceInvestment] = true,
    [Enum.CAUnlearnResult.BadGameMode] = true,
    [Enum.CAUnlearnResult.NotInBattleground] = true,
    [Enum.CAUnlearnResult.NotInCombat] = true,
    --[Enum.CAUnlearnResult.MissingConnection] = true,
    [Enum.CAUnlearnResult.NoScrollOfFortune] = true,
    [Enum.CAUnlearnResult.NoWildCard] = true,
}
function CharacterAdvancementUtil.GetSpellErrorColor(error)
    if OkErrors[error] then
        return HIGHLIGHT_FONT_COLOR, true
    end

    return SPELL_DISALLOWED_COLOR, false
end

function CharacterAdvancementUtil.GetLearnErrorText(reason, entry)
    if not reason then
        return
    end

    if reason == Enum.CALearnResult.Group and entry and entry.Group == Enum.CharacterAdvancementGroup.TameSpells then
        return CA_LEARN_MULTIPLE_PET_SPELLS or "CA_LEARN_MULTIPLE_PET_SPELLS"
    end

    return _G[reason] or reason
end

function CharacterAdvancementUtil.IsReasonRandomMode(reason)
    return reason == Enum.CALearnResult.NoWildCard or reason == Enum.CALearnResult.NoDraft
        or reason == Enum.CAUnlearnResult.NoWildCard or reason == Enum.CAUnlearnResult.NoDraft
end

function CharacterAdvancementUtil.GetClassFileForEntry(entry)
    if not entry or not entry.Class or not entry.Tab then
        return
    end
    
    return ClassConversions.ClassDBCToFile[entry.Class], ClassConversions.SpecDBCToFile[entry.Tab]
end

function CharacterAdvancementUtil.MustUseLegacyAPI()
    local configEnabled = C_Config.GetBoolConfig("CONFIG_LEGACY_CHARACTER_ADVANCEMENT_ENABLED")
    local canUsePending = not C_Player:IsHero() or configEnabled == nil or configEnabled == true
    return not canUsePending
end

CharacterAdvancementUtil.NodeArtSet = {
    Square = {
        --iconMask = nil,
        --shadow = nil,
        --normal = nil,
        --disabled = nil,
        --selectable = nil,
        --maxed = nil,
        --locked = nil,
        --refundInvalid = nil,
        --glow = nil,
        --ghost = nil,
        --spendFont = nil,
    },

    Circle = {
    },

    Choice = {
    },

    LargeSquare = {
    },

    LargeCircle = {
    },
}

function CharacterAdvancementUtil.GetClassDBCByFile(classFile)
    return ClassConversions.ClassFileToDBC[classFile]
end

function CharacterAdvancementUtil.GetSpecDBCByFile(specFile)
    return ClassConversions.SpecFileToDBC[specFile]
end

function CharacterAdvancementUtil.GetClassFileByDBC(classDBC)
    return ClassConversions.ClassDBCToFile[classDBC]
end

function CharacterAdvancementUtil.GetSpecFileByDBC(specDBC)
    return ClassConversions.SpecDBCToFile[specDBC]
end

ClassConversions = {
    ClassDBCToFile = {
        ["Hunter"] = "HUNTER",
        ["Warlock"] = "WARLOCK",
        ["Priest"] = "PRIEST",
        ["Paladin"] = "PALADIN",
        ["Mage"] = "MAGE",
        ["Rogue"] = "ROGUE",
        ["Druid"] = "DRUID",
        ["Shaman"] = "SHAMAN",
        ["Warrior"] = "WARRIOR",
        ["DeathKnight"] = "DEATHKNIGHT",
        ["General"] = "GENERAL",
        ["Necromancer"] = "NECROMANCER",
        ["Pyromancer"] = "PYROMANCER",
        ["Cultist"] = "CULTIST",
        ["Starcaller"] = "STARCALLER",
        ["SunCleric"] = "SUNCLERIC",
        ["Tinker"] = "TINKER",
        ["Runemaster"] = "SPIRITMAGE",
        ["Primalist"] = "WILDWALKER",
        ["Reaper"] = "REAPER",
        ["Venomancer"] = "PROPHET",
        ["Chronomancer"] = "CHRONOMANCER",
        ["SonOfArugal"] = "SONOFARUGAL",
        ["Guardian"] = "GUARDIAN",
        ["Stormbringer"] = "STORMBRINGER",
        ["DemonHunter"] = "DEMONHUNTER",
        ["Barbarian"] = "BARBARIAN",
        ["WitchDoctor"] = "WITCHDOCTOR",
        ["WitchHunter"] = "WITCHHUNTER",
        ["KnightOfXoroth"] = "FLESHWARDEN",
        ["Monk"] = "MONK",
        ["Ranger"] = "RANGER",
        ["ConquestOfAzeroth"] = "CONQUESTOFAZEROTH",
        ["Hero"] = "HERO",
    },
    SpecDBCToFile = {
        ["Survival"] = "SURVIVAL",
        ["Marksmanship"] = "MARKSMANSHIP",
        ["BeastMastery"] = "BEASTMASTERY",
        ["Fury"] = "FURY",
        ["Arms"] = "ARMS",
        ["Protection"] = "PROTECTION",
        ["Combat"] = "COMBAT",
        ["Subtlety"] = "SUBTLETY",
        ["Assassination"] = "ASSASSINATION",
        ["Arcane"] = "ARCANE",
        ["Frost"] = "FROST",
        ["Fire"] = "FIRE",
        ["Holy"] = "HOLY",
        ["Shadow"] = "SHADOW",
        ["Discipline"] = "DISCIPLINE",
        ["Affliction"] = "AFFLICTION",
        ["Demonology"] = "DEMONOLOGY",
        ["Destruction"] = "DESTRUCTION",
        ["Restoration"] = "RESTORATION",
        ["Feral"] = "FERAL",
        ["Balance"] = "BALANCE",
        ["Elemental"] = "ELEMENTAL",
        ["Enhancement"] = "ENHANCEMENT",
        ["Retribution"] = "RETRIBUTION",
        ["Blood"] = "BLOOD",
        ["Unholy"] = "UNHOLY",
        ["General1"] = "GENERAL1",
        ["General2"] = "GENERAL2",
        ["General3"] = "GENERAL3",
        ["Brutality"] = "BRUTALITY",
        ["Tactics"] = "TACTICS",
        ["Ancestry"] = "ANCESTRY",
        ["Voodoo"] = "VOODOO",
        ["Brewing"] = "BREWING",
        ["Shadowhunting"] = "SHADOWHUNTING",
        ["Slaying"] = "SLAYING",
        ["Felblood"] = "FELBLOOD",
        ["Boltslinger"] = "BOLTSLINGER",
        ["Darkness"] = "DARKNESS",
        ["Inquisition"] = "INQUISITION",
        ["Lightning"] = "LIGHTNING",
        ["Wind"] = "WIND",
        ["Gifts"] = "GIFTS",
        ["War"] = "WAR",
        ["Hellfire"] = "HELLFIRE",
        ["Defiance"] = "DEFIANCE",
        ["Inspiration"] = "INSPIRATION",
        ["Gladiator"] = "GLADIATOR",
        ["Fighting"] = "FIGHTING",
        ["Runes"] = "RUNES",
        ["Ferocity"] = "FEROCITY",
        ["Packleader"] = "PACKLEADER",
        ["Archery"] = "ARCHERY",
        ["Dueling"] = "DUELING",
        ["Duality"] = "DUALITY",
        ["Time"] = "TIME",
        ["Displacement"] = "DISPLACEMENT",
        ["Death"] = "DEATH",
        ["Rime"] = "RIME",
        ["Animation"] = "ANIMATION",
        ["Incineration"] = "INCINERATION",
        ["Draconic"] = "DRACONIC",
        ["Godblade"] = "GODBLADE",
        ["Corruption"] = "CORRUPTION",
        ["Influence"] = "INFLUENCE",
        ["AstralWarfare"] = "ASTRALWARFARE",
        ["Tides"] = "TIDES",
        ["Moonbow"] = "MOONBOW",
        ["Piety"] = "PIETY",
        ["Blessings"] = "BLESSINGS",
        ["Seraphim"] = "SERAPHIM",
        ["Firearms"] = "FIREARMS",
        ["Invention"] = "INVENTION",
        ["Mechanics"] = "MECHANICS",
        ["Venom"] = "VENOM",
        ["Stalking"] = "STALKING",
        ["Fortitude"] = "FORTITUDE",
        ["Reaping"] = "REAPING",
        ["Soul"] = "SOUL",
        ["Domination"] = "DOMINATION",
        ["Primal"] = "PRIMAL",
        ["Geomancy"] = "GEOMANCY",
        ["Life"] = "LIFE",
        ["Runic"] = "RUNIC",
        ["Riftblade"] = "RIFTBLADE",
        ["Class"] = "CLASS",
        ["Bulwark"] = "BULWARK",
        ["Hydromancy"] = "HYDROMANCY",
        ["Valkyr"] = "VALKYR",
        ["MountainKing"] = "MOUNTAINKING",
        ["Vizier"] = "VIZIER",
        ["Fleshweaver"] = "FLESHWEAVER",
        ["WitchKnight"] = "WITCHKNIGHT",
        ["None"] = "NONE",
        ["Hero"] = "HERO",
    },
}

if IsDefaultClass() then
    ClassConversions.ClassDBCToFile["RebornHunter"] = "HUNTER"
    ClassConversions.ClassDBCToFile["RebornWarlock"] = "WARLOCK"
    ClassConversions.ClassDBCToFile["RebornPriest"] = "PRIEST"
    ClassConversions.ClassDBCToFile["RebornPaladin"] = "PALADIN"
    ClassConversions.ClassDBCToFile["RebornMage"] = "MAGE"
    ClassConversions.ClassDBCToFile["RebornRogue"] = "ROGUE"
    ClassConversions.ClassDBCToFile["RebornDruid"] = "DRUID"
    ClassConversions.ClassDBCToFile["RebornShaman"] = "SHAMAN"
    ClassConversions.ClassDBCToFile["RebornWarrior"] = "WARRIOR"
    ClassConversions.ClassDBCToFile["RebornDeathKnight"] = "DEATHKNIGHT"

    ClassConversions.ClassDBCToFile["Hunter"] = nil
    ClassConversions.ClassDBCToFile["Warlock"] = nil
    ClassConversions.ClassDBCToFile["Priest"] = nil
    ClassConversions.ClassDBCToFile["Paladin"] = nil
    ClassConversions.ClassDBCToFile["Mage"] = nil
    ClassConversions.ClassDBCToFile["Rogue"] = nil
    ClassConversions.ClassDBCToFile["Druid"] = nil
    ClassConversions.ClassDBCToFile["Shaman"] = nil
    ClassConversions.ClassDBCToFile["Warrior"] = nil
    ClassConversions.ClassDBCToFile["DeathKnight"] = nil
end

ClassConversions.ClassFileToDBC = table.invert(ClassConversions.ClassDBCToFile)
ClassConversions.SpecFileToDBC = table.invert(ClassConversions.SpecDBCToFile)



Area52RuneResets = {}
local rules = Area52RuneResets
local ca = C_CharacterAdvancement

function rules.Enabled()
    return C_Config.GetBoolConfig("CONFIG_AREA52_FLAT_RUNE_RESETS") == true
        and C_Player:IsHero() and not C_GameMode:IsGameModeActive(Enum.GameMode.WildCard)
end

local function Free()
    return C_Config.GetBoolConfig("CONFIG_AREA52_FREE_RESETS") == true
end

local function Restricted()
    if UnitIsDeadOrGhost("player") then return "CA_LEARN_NOT_WHILE_DEAD" end
    if UnitAffectingCombat("player") then return "CA_LEARN_NOT_IN_COMBAT" end
    local _, instanceType = IsInInstance()
    if instanceType == "pvp" or instanceType == "arena" then return "CA_LEARN_NOT_IN_BATTLEGROUNDS" end
end

local function Cost(ids)
    if Free() then return 0 end
    if type(ids) ~= "table" then return 250 end
    local seen, count = {}, 0
    for _, id in ipairs(ids) do
        if not seen[id] then seen[id] = true; count = count + 1 end
    end
    return 250 * count
end

local function HasRunes(amount)
    return (Area52Wallet and Area52Wallet.CanAfford(375250, amount)) or (not Area52Wallet and GetItemCount(375250) >= amount)
end

local originalCanUnlearn = ca.CanUnlearnID
function ca.CanUnlearnID(ids, ...)
    if not rules.Enabled() then return originalCanUnlearn(ids, ...) end
    local blocked = Restricted()
    if blocked then return false, blocked, 0 end
    local ok, reason, entry = originalCanUnlearn(ids, ...)
    if not ok then
        if reason ~= "CA_UNLEARN_NO_UNLEARN_ITEM" or not (Free() or (Area52Wallet and Area52Wallet.Balance(375250) and HasRunes(Cost(ids)))) then return ok, reason, entry end
        ok, reason = true, "CA_UNLEARN_OK"
    end
    if not HasRunes(Cost(ids)) then return false, "CA_UNLEARN_NO_UNLEARN_ITEM", type(ids) == "number" and ids or 0 end
    return ok, reason, entry
end

local originalConfirmUnlearn = ca.ShouldConfirmUnlearnID
function ca.ShouldConfirmUnlearnID(ids, ...)
    if not rules.Enabled() then return originalConfirmUnlearn(ids, ...) end
    local _, old = originalConfirmUnlearn(ids, ...)
    local reasons = {}
    for _, reason in ipairs(old or {}) do
        if reason.Error == Enum.CAConfirmReason.RemovesMastery or reason.Error == Enum.CAConfirmReason.IncludesMastery then
            reasons[#reasons + 1] = reason
        end
    end
    if not Free() then
        reasons[#reasons + 1] = {Error = Enum.CAConfirmReason.Marks, Arg1 = Cost(ids), Arg2 = 0}
    end
    return true, reasons
end

local originalUnlearn = ca.UnlearnID
function ca.UnlearnID(ids, ...)
    if rules.Enabled() and not ca.CanUnlearnID(ids) then return false end
    return originalUnlearn(ids, ...)
end

local function AttachRuneTooltip(popup, label, costLine)
    if not popup then return end
    local text = popup.text or _G[popup:GetName() .. "Text"]
    local measure = popup.area52CostMeasure or popup:CreateFontString(nil, "ARTWORK")
    popup.area52CostMeasure = measure
    measure:SetFontObject(text:GetFontObject())
    measure:SetWidth(text:GetWidth())
    measure:SetText(CONFIRM_UNLEARN_ALL_S:format(label, "\n\n") .. "A")
    local _, fontSize = text:GetFont()
    local costTop = measure:GetStringHeight() - fontSize
    measure:SetWidth(0)
    measure:SetText(costLine)
    local costWidth = measure:GetStringWidth()
    measure:Hide()
    local icon = popup.area52RuneIcon
    if not icon then
        icon = CreateFrame("Button", nil, popup)
        popup.area52RuneIcon = icon
        icon:SetSize(22, 22)
        icon:SetScript("OnEnter", function(self)
            GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
            GameTooltip:SetHyperlink("item:375250")
            GameTooltip:Show()
        end)
        icon:SetScript("OnLeave", function() GameTooltip:Hide() end)
        popup:HookScript("OnHide", function() icon:Hide(); GameTooltip:Hide() end)
    end
    icon:ClearAllPoints()
    icon:SetPoint("TOP", text, "TOP", costWidth / 2 - 10, -costTop)
    icon:Show()
end

local function BindReset(talents)
    local suffix = talents and "Talents" or "Spells"
    local prefix = talents and "CA_PURGE_TALENTS_" or "CA_PURGE_ABILITIES_"
    local originalCheck = ca["CanUnlearnAll" .. suffix]
    local originalReset = ca["UnlearnAll" .. suffix]
    ca["CanUnlearnAll" .. suffix] = function(...)
        if not rules.Enabled() then return originalCheck(...) end
        local blocked = Restricted()
        if blocked then return false, blocked end
        local ok, reason = originalCheck(...)
        if not ok and reason ~= prefix .. "NO_PURGE_ITEM" then return ok, reason end
        if UnitIsDeadOrGhost("player") then return false, "CA_LEARN_NOT_WHILE_DEAD" end
        if UnitAffectingCombat("player") then return false, prefix .. "NOT_IN_COMBAT" end
        local spent = talents and ca.GetLearnedTE() or ca.GetLearnedAE()
        if not spent or spent == 0 then
            return false, prefix .. (talents and "NO_KNOWN_TALENTS" or "NO_KNOWN_ABILITIES")
        end
        if not Free() and not HasRunes(250) then return false, prefix .. "NO_PURGE_ITEM" end
        return true, prefix .. "OK"
    end
    ca["UnlearnAll" .. suffix] = function(...)
        if rules.Enabled() and not ca["CanUnlearnAll" .. suffix]() then return false end
        return originalReset(...)
    end
    local originalConfirm = CharacterAdvancementUtil["ConfirmOrUnlearnAll" .. suffix]
    CharacterAdvancementUtil["ConfirmOrUnlearnAll" .. suffix] = function(...)
        if not rules.Enabled() then return originalConfirm(...) end
        local ok, reason = ca["CanUnlearnAll" .. suffix]()
        if not ok then UIErrorsFrame:AddMessage(_G[reason] or reason, 1, 0, 0); return false end
        local item = Item:CreateFromID(375250)
        local costLine = "|cffff0000Cost:|r 250 " .. item:GetIconTextureMarkup(20)
        if Free() then costLine = "No cost." end
        local warning = "\n\n" .. costLine .. "\n\nThis will turn off Auto-Learn Spells for your |cffffff00Active Build|r.\n\nYour saved build will remain in the library."
        if C_GameMode:IsGameModeActive(Enum.GameMode.BuildDraft) and UnitLevel("player") > 10 then
            warning = warning .. "\n\nResetting above level 10 forfeits your DRAFT BUILD max-level reward: Mystic Enchants added to your collection."
        end
        local label = talents and TALENTS or ABILITIES
        local popup = StaticPopup_Show("CONFIRM_UNLEARN_ALL_S", label, warning, ca["UnlearnAll" .. suffix])
        if not Free() then AttachRuneTooltip(popup, label, costLine) end
        return true
    end
end
BindReset(false)
BindReset(true)

local draftChangeGeneration = 0
local draftChangeEvents = CreateFrame("Frame")
draftChangeEvents:RegisterEvent("CHARACTER_ADVANCEMENT_PENDING_BUILD_UPDATED")
draftChangeEvents:SetScript("OnEvent", function()
    draftChangeGeneration = draftChangeGeneration + 1
end)
local function CopyDraftChangeArgument(value)
    if type(value) ~= "table" then return value end
    local copy = {}
    for key, item in pairs(value) do copy[key] = CopyDraftChangeArgument(item) end
    return copy
end

function CharacterAdvancementUtil.ConfirmDraftChange(action)
    if GetRealmName() ~= "Area 52 - Free-Pick" or BuildCreatorUtil.IsPickingSpells() then
        return action()
    end
    local id = BuildCreatorUtil.GetActiveBuildID()
    if not id then return action() end
    local build = C_BuildCreator.GetBuild(id)
    if not build then
        C_BuildCreator.QueryBuild(id)
        UIErrorsFrame:AddMessage("Checking your active build before changing abilities. Please try again when it has loaded.", 1, 0.8, 0)
        return false
    end
    if build.Category ~= Enum.BuildCategory.BuildDraft then return action() end
    draftChangeGeneration = draftChangeGeneration + 1
    local data = {id = id, spec = SpecializationUtil.GetActiveSpecialization(),
        generation = draftChangeGeneration, action = action}
    local text = "Changing your abilities or talents will leave your Featured DRAFT BUILD, turn off automatic learning, remove ALL equipped Mystic Enchants, and forfeit this build's maximum-level Mystic Enchant rewards. Enchants already in your collection are kept."
    if UnitLevel("player") < 10 then
        text = text .. "\n\nBefore level 10, you may select a Featured Draft again. Only that selected build can earn rewards when you reach maximum level."
    end
    text = text .. "\n\nApply these changes?"
    StaticPopup_Show("AREA52_DRAFT_ADVANCEMENT_CHANGE", text, nil, data)
    return false
end

StaticPopupDialogs.AREA52_DRAFT_ADVANCEMENT_CHANGE = {
    text = "%s", button1 = ACCEPT, button2 = CANCEL,
    timeout = 0, whileDead = false, hideOnEscape = true,
    OnAccept = function(_, data)
        if not data or data.consumed or data.generation ~= draftChangeGeneration then return end
        data.consumed = true
        if GetRealmName() ~= "Area 52 - Free-Pick"
            or BuildCreatorUtil.GetActiveBuildID() ~= data.id
            or SpecializationUtil.GetActiveSpecialization() ~= data.spec then
            UIErrorsFrame:AddMessage("Your active build changed. Review your changes and try again.", 1, 0.3, 0.3)
            return
        end
        data.action()
    end,
    OnCancel = function(_, data)
        if data then data.consumed = true end
    end,
}

local originalDraftApply = C_CharacterAdvancement.ApplyPendingBuild
function CharacterAdvancementUtil.ApplyDraftCheckedPendingBuild(activate)
    local pendingID = BuildCreatorUtil.GetPendingBuildID()
    return CharacterAdvancementUtil.ConfirmDraftChange(function()
        if BuildCreatorUtil.GetPendingBuildID() ~= pendingID then
            UIErrorsFrame:AddMessage("Your pending build changed. Review your changes and try again.", 1, 0.3, 0.3)
            return false
        end
        local result = originalDraftApply()
        if result ~= false and activate and pendingID then
            C_BuildCreator.ActivateBuild(pendingID, true, true)
            BuildCreatorUtil.ClearPendingBuildID()
        end
        return result
    end)
end

for _, name in ipairs({"LearnID", "UnlearnID", "UnlearnAllTalents", "UnlearnAllSpells", "ApplyPendingBuild"}) do
    local original = C_CharacterAdvancement[name]
    C_CharacterAdvancement[name] = function(...)
        local args, count = CopyDraftChangeArgument({...}), select("#", ...)
        return CharacterAdvancementUtil.ConfirmDraftChange(function()
            return original(unpack(args, 1, count))
        end)
    end
end

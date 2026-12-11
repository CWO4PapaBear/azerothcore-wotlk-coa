Area52Wallet = Area52Wallet or {}
local W = Area52Wallet
local MAX = "18446744073709551615"
local serial = 0
W.listeners = W.listeners or {}

function W.ValidAmount(value)
    return type(value) == "string" and value:match("^%d+$") ~= nil
        and (#value == 1 or value:sub(1, 1) ~= "0")
        and (#value < #MAX or (#value == #MAX and value <= MAX))
end

function W.AtLeast(balance, price)
    if type(price) == "number" then
        if price < 0 or price > 4294967295 or price ~= math.floor(price) then return false end
        price = string.format("%.0f", price)
    end
    if not W.ValidAmount(balance) or not W.ValidAmount(price) then return false end
    return #balance > #price or (#balance == #price and balance >= price)
end

function W.Gold(amount)
    if not W.ValidAmount(amount) then return nil end
    local padded = string.rep("0", math.max(0, 5 - #amount)) .. amount
    return padded:sub(1, -5) .. "g " .. tostring(tonumber(padded:sub(-4, -3))) .. "s "
        .. tostring(tonumber(padded:sub(-2))) .. "c"
end

function W.Compact(amount)
    if not W.ValidAmount(amount) then return "?" end
    if #amount <= 9 then return amount end
    return amount:sub(1, 1) .. "." .. amount:sub(2, 4) .. "e" .. (#amount - 1)
end

function W.DisplayAmount(id, amount)
    if not W.ValidAmount(amount) then return "?" end
    if id ~= 0 then return W.Compact(amount) end
    if #amount <= 13 then return W.Gold(amount) end
    return W.Compact(amount:sub(1, -5)) .. "g"
end

function W.Notify()
    for _, listener in ipairs(W.listeners) do listener() end
end

function W.Listen(listener)
    table.insert(W.listeners, listener)
end

function W.Reset()
    W.rows, W.balances, W.pending, W.request = nil, nil, nil, nil
    W.requestAge, W.requestAttempts, W.dirty, W.disabled = nil, nil, nil, nil
    W.Notify()
end

function W.Request()
    if W.disabled then return end
    serial = serial + 1
    W.request = tostring(serial)
    W.pending = nil
    W.requestAge, W.requestAttempts = 0, 1
    SendAddonMessage("A52WALLET", "GET|" .. W.request, "WHISPER", UnitName("player"))
end

function W.Receive(prefix, message, channel, sender)
    if prefix ~= "A52WALLET" or channel ~= "WHISPER" or sender ~= UnitName("player")
        or type(message) ~= "string" or #message > 255 then return false end
    if message == "DISABLED" then W.Reset() W.disabled = true return true end
    if message == "DIRTY" then W.disabled = nil W.dirty = true return true end
    local command, request, rest = message:match("^(%u+)|(%d+)|?(.*)$")
    if not request or request ~= W.request then return false end
    if command == "BEGIN" and rest == "1" then
        W.pending = {rows = {}, balances = {}, seen = {}}
        return true
    end
    if command == "ROW" and W.pending then
        local id, amount, scope = rest:match("^(%d+)|(%d+)|([AC])$")
        if not id or #id > 10 or tonumber(id) > 4294967295 or not W.ValidAmount(amount) then
            W.pending = nil
            return false
        end
        id = tonumber(id)
        if W.pending.seen[id] or #W.pending.rows >= 4096 then W.pending = nil return false end
        W.pending.seen[id] = true
        W.pending.balances[id] = amount
        table.insert(W.pending.rows, {id = id, amount = amount, scope = scope})
        return true
    end
    if command == "END" and W.pending then
        if tostring(#W.pending.rows) ~= rest then W.pending = nil return false end
        table.sort(W.pending.rows, function(a, b) return a.id < b.id end)
        W.rows, W.balances = W.pending.rows, W.pending.balances
        W.pending, W.request = nil, nil
        W.Notify()
        return true
    end
    return false
end

function W.Balance(id)
    return W.balances and W.balances[tonumber(id)]
end

function W.CanAfford(id, price)
    if W.rows then return W.AtLeast(W.Balance(id) or "0", price) end
    return GetItemCount(id) >= price
end

-- Numeric projection only for legacy UI cost-planning tables; ledger strings stay exact.
function W.CostCount(id)
    local amount = W.Balance(id)
    if not amount then return GetItemCount(id) end
    if W.AtLeast(amount, "9007199254740991") then return 9007199254740991 end
    return tonumber(amount)
end

function W.Info(index)
    local row = W.rows and W.rows[index]
    if not row then return end
    local name, icon
    if row.id == 0 then
        name, icon = GOLD, "Interface\\Icons\\INV_Misc_Coin_01"
    else
        name = GetItemInfo(row.id)
        icon = select(10, GetItemInfo(row.id))
        if not name and TryCacheItem then TryCacheItem(row.id) end
        name = name or ("Currency " .. row.id)
        icon = icon or "Interface\\Icons\\INV_Misc_QuestionMark"
    end
    return name, false, false, false, false, row.amount, 0, icon, row.id
end

function W.Tooltip(tooltip, index)
    local row = W.rows and W.rows[index]
    if not row then return false end
    if row.id == 0 then tooltip:SetText(GOLD) else tooltip:SetHyperlink("item:" .. row.id) end
    tooltip:AddLine(row.scope == "A" and "Shared across this account on this realm" or "Character-specific", 1, 0.82, 0)
    tooltip:AddLine(row.id == 0 and W.Gold(row.amount) or row.amount, 1, 1, 1)
    tooltip:Show()
    return true
end

local events = CreateFrame("Frame")
events:RegisterEvent("PLAYER_ENTERING_WORLD")
events:RegisterEvent("PLAYER_LEAVING_WORLD")
events:RegisterEvent("CHAT_MSG_ADDON")
events:RegisterEvent("BAG_UPDATE")
events:RegisterEvent("PLAYER_MONEY")
events:SetScript("OnEvent", function(self, event, ...)
    if event == "PLAYER_ENTERING_WORLD" then self.dirty = nil W.Reset() W.Request()
    elseif event == "PLAYER_LEAVING_WORLD" then self.dirty = nil W.Reset()
    elseif event == "CHAT_MSG_ADDON" then W.Receive(...)
    elseif W.rows then self.elapsed = 0 self.dirty = true end
end)
events:SetScript("OnUpdate", function(self, elapsed)
    if W.disabled then self.dirty = nil return end
    if W.request then
        W.requestAge = (W.requestAge or 0) + elapsed
        if W.requestAge >= 3 then
            if W.requestAttempts < 3 then
                W.requestAge, W.requestAttempts = 0, W.requestAttempts + 1
                SendAddonMessage("A52WALLET", "GET|" .. W.request, "WHISPER", UnitName("player"))
            else W.request, W.pending = nil, nil end
        end
    end
    if W.dirty then W.dirty = nil self.dirty, self.elapsed = true, 0 end
    if not self.dirty or W.request then return end
    self.elapsed = self.elapsed + elapsed
    if self.elapsed >= 0.2 then self.dirty = nil W.Request() end
end)

local NativeCurrencySize, NativeCurrencyInfo = GetCurrencyListSize, GetCurrencyListInfo
local GetCurrencyListSize = function()
    if Area52Wallet.rows then return #Area52Wallet.rows end
    return NativeCurrencySize()
end
local GetCurrencyListInfo = function(index)
    if Area52Wallet.rows then return Area52Wallet.Info(index) end
    return NativeCurrencyInfo(index)
end

CurrencyPanelMixin = {}

function CurrencyPanelMixin:OnLoad()
	self.ScrollList:SetTemplate("CurrencyPanelItemTemplate")
    Area52Wallet.Listen(function() self:MarkDirty() end)
	self.ScrollList:SetGetNumResultsFunction(GetCurrencyListSize)
	self.ScrollList:GetSelectedHighlight():SetTexture()
end

function CurrencyPanelMixin:OnShow()
	self:RegisterEvent("BAG_UPDATE")
end

function CurrencyPanelMixin:OnHide()
	self:UnregisterEvent("BAG_UPDATE")
	self:CloseDetails()
end

function CurrencyPanelMixin:OnEvent(event, ...)
	self:MarkDirty()
end

function CurrencyPanelMixin:MarkDirty()
	if not self:GetScript("OnUpdate") then
		self:SetScript("OnUpdate", function(self)
			self:SetScript("OnUpdate", nil)
			self.ScrollList:RefreshScrollFrame()
		end)
	end
end

function CurrencyPanelMixin:SetCurrencyUnused(currencyID, unused)
	SetCurrencyUnused(currencyID, unused and 1 or 0)
	self.ScrollList:RefreshScrollFrame()
	self:CloseDetails()
	BackpackTokenFrame_Update()
	ManageBackpackTokenFrame()
end

function CurrencyPanelMixin:SetCurrencyWatched(currencyID, watch)
	if GetNumWatchedCurrencies() >= MAX_WATCHED_TOKENS and watch then
		UIErrorsFrame:AddMessage(format(TOO_MANY_WATCHED_TOKENS, MAX_WATCHED_TOKENS), 1.0, 0.1, 0.1, 1.0)
		return
	end

	SetCurrencyBackpack(currencyID, watch and 1 or 0)
	self.ScrollList:RefreshScrollFrame()
	BackpackTokenFrame_Update()
	ManageBackpackTokenFrame()
end

function CurrencyPanelMixin:OpenDetails(currencyID)
    if Area52Wallet.rows then self:CloseDetails() return end
	self.DetailsFrame.currencyID = currencyID
	local name, _, _, isUnused, isWatched = GetCurrencyListInfo(currencyID)
	self.DetailsFrame.Name:SetText(name)
	self.DetailsFrame.InactiveToggle:SetChecked(isUnused)
	self.DetailsFrame.BackpackToggle:SetChecked(isWatched)
	self.DetailsFrame:Show()
end

function CurrencyPanelMixin:CloseDetails()
	self.DetailsFrame:Hide()
	self.ScrollList:RefreshScrollFrame()
end

--
-- Currency Panel Item
--
CurrencyPanelItemMixin = CreateFromMixins(ScrollListItemBaseMixin)

function CurrencyPanelItemMixin:Init(args)
	ScrollListItemBaseMixin.Init(self, args)
	self.CategoryBackground:SetAtlas("Char-Stat-Top", Const.TextureKit.IgnoreAtlasSize)
end

function CurrencyPanelItemMixin:Update()
    self.Name:SetWidth(Area52Wallet.rows and 90 or 210)
    self.Count:SetWidth(Area52Wallet.rows and 145 or 0)
	local name, isHeader, isExpanded, isUnused, isWatched, count, extraCurrencyType, icon, itemID = GetCurrencyListInfo(self.index)
	self.Check:Hide()

	if not name or name == "" then
		name = "UNKNOWN"
	end

	self:GetNormalTexture():SetShown(not isHeader and self.index % 2 == 0)

	if isHeader then
		self.CategoryBackground:Show()
		self.ExpandIcon:Show()
		self.Count:SetText("")
		self.Icon:SetTexture(nil)
		if isExpanded then
			self.ExpandIcon:SetAtlas("Char-Stat-Minus", Const.TextureKit.IgnoreAtlasSize)
		else
			self.ExpandIcon:SetAtlas("Char-Stat-Plus", Const.TextureKit.IgnoreAtlasSize)
		end
		self:SetHighlightTexture("Interface\\TokenFrame\\UI-TokenFrame-CategoryButton")
		self:GetHighlightTexture():SetPoint("TOPLEFT", 3, -2)
		self:GetHighlightTexture():SetPoint("BOTTOMRIGHT", -3, 2)
		self:SetText(name)
		self.Name:SetText("")
		self.itemID = nil
		self.LinkButton:Hide()
	else
		self.CategoryBackground:Hide()
		self.ExpandIcon:Hide()
		self.Count:SetText(Area52Wallet.rows and Area52Wallet.DisplayAmount(itemID, count) or count)
		self.extraCurrencyType = extraCurrencyType
		
		if extraCurrencyType == 1 then	--Arena points
			self.Icon:SetTexture("Interface\\PVPFrame\\PVP-ArenaPoints-Icon")
			self.Icon:SetTexCoord(0, 1, 0, 1)
		elseif extraCurrencyType == 2 then --Honor points
			local factionGroup = UnitFactionGroup("player")
			if factionGroup then
				self.Icon:SetTexture("Interface\\TargetingFrame\\UI-PVP-"..factionGroup)
				self.Icon:SetTexCoord( 0.03125, 0.59375, 0.03125, 0.59375)
			else
				self.Icon:Hide() --We don't know their faction yet!
				self.Icon:SetTexCoord(0, 1, 0, 1)
			end
		else
			self.Icon:SetTexture(icon)
			self.Icon:SetTexCoord(0, 1, 0, 1)
		end

		if isWatched then
			self.Check:Show()
		end

		self:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight")
		self:GetHighlightTexture():SetPoint("TOPLEFT", 0, 0)
		self:GetHighlightTexture():SetPoint("BOTTOMRIGHT", 0, 0)
		--Gray out the text if the count is 0
		if count == 0 or count == "0" then
			self.Count:SetFontObject("GameFontDisable")
			self.Name:SetFontObject("GameFontDisable")
		else
			self.Count:SetFontObject("GameFontHighlight")
			self.Name:SetFontObject("GameFontHighlight")
		end
		self:SetText("")
		self.Name:SetText(name)
		self.itemID = itemID
		self.LinkButton:Show()
	end

	--Manage highlight
	if self:IsSelected() and not isHeader then
		self:LockHighlight()
	else
		self:UnlockHighlight()
	end

	self.isHeader = isHeader
	self.isExpanded = isExpanded
	self.isUnused = isUnused
	self.isWatched = isWatched
end

function CurrencyPanelItemMixin:OnSelected()
    if Area52Wallet.rows then return end
	if self.isHeader then
		PlaySound(SOUNDKIT.MINI_MAP_ZOOM_70)
		if self.isExpanded then
			ExpandCurrencyList(self.index, 0)
		else
			ExpandCurrencyList(self.index, 1)
		end
		self:GetScrollList():GetParent():CloseDetails()
		return
	end

	if IsModifiedClick("TOKENWATCHTOGGLE") then
		if self.isWatched then
			SetCurrencyBackpack(self.index, 0)
			self.isWatched = false
		else
			-- Set an error message if trying to show too many quests
			if GetNumWatchedCurrencies() >= MAX_WATCHED_TOKENS then
				UIErrorsFrame:AddMessage(format(TOO_MANY_WATCHED_TOKENS, MAX_WATCHED_TOKENS), 1.0, 0.1, 0.1, 1.0)
				return
			end

			SetCurrencyBackpack(self.index, 1)
			self.isWatched = true
		end

		BackpackTokenFrame_Update()
		ManageBackpackTokenFrame()
	else
		PlaySound(SOUNDKIT.CHAT_SCROLL_BUTTON_50)
		self:GetScrollList():GetParent():OpenDetails(self.index)
	end
end 

function CurrencyPanelItemMixin:OnLinkButtonClick()
	if self.itemID then
		HandleModifiedItemClick(GetItemLink(self.itemID))
	end
end 
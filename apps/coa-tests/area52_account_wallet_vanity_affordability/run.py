from pathlib import Path
import re

from lupa.lua51 import LuaRuntime

here = Path(__file__).resolve().parent
source = (here / 'VanityStore.lua').read_text()
wallet = (here / 'CurrencyPanel.lua').read_text().split('function W.Info(index)', 1)[0]
lua = LuaRuntime(unpack_returned_tuples=True)
for path in here.glob('*.lua'):
    lua.eval('function(source) local fn, err = loadstring(source); assert(fn, err) end')(path.read_text(encoding='utf-8-sig'))
lua.execute('function GetItemCount() return physical end; function GetAscensionDonationPoints() return donation end')
lua.execute(wallet)
lua.execute('ItemData={BAZAAR_TOKENS=975001}; vanityItem={btCost=100}; dpCost=200; physical=0; donation=0; isOwned=false')
checks = []
for line in source.splitlines():
    if 'vanityItem.btCost' not in line or 'Area52Wallet.CanAfford' not in line:
        continue
    if 'SetEnabled(' in line:
        checks.append(line.split('SetEnabled(', 1)[1].rsplit(')', 1)[0])
    elif 'hasCurrency' in line:
        checks.append(line.split('=', 1)[1].strip().rstrip(','))
assert len(checks) == 4
for expression in checks:
    run = lua.eval('function() return ' + expression + ' end')
    lua.execute('Area52Wallet.rows={}; Area52Wallet.balances={[975001]="100"}; physical=0; donation=0; isOwned=false')
    assert run(), 'Ledger funds must permit ordinary Bazaar purchase'
    lua.execute('Area52Wallet.balances[975001]="99"; physical=1000')
    assert not run(), 'Physical count must not override authoritative insufficient ledger'
    lua.execute('Area52Wallet.balances[975001]="18446744073709551615"')
    assert run(), 'Maximum uint64 balance must remain exact'
    lua.execute('Area52Wallet.Reset(); physical=100')
    assert run(), 'Disabled/other-realm fallback must retain native count'
    lua.execute('physical=99')
    assert not run()
    lua.execute('savedWallet=Area52Wallet; Area52Wallet=nil; physical=100')
    assert run(), 'Absent wallet module must retain native count'
    lua.execute('Area52Wallet=savedWallet')
    if 'isOwned' in expression:
        lua.execute('isOwned=true; physical=100; donation=0')
        assert not run(), 'Existing ownership gate must be preserved'
    if 'GetAscensionDonationPoints' in expression:
        lua.execute('isOwned=false; physical=0; donation=200')
        assert run(), 'Independent donation alternative must remain available'
print('PASS: four actual Vanity buy-button/popup expressions, ledger uint64, insufficient funds, reset/absent fallback, ownership and donation alternative')

def block(file, start, end):
    text = (here / file).read_text()
    return start + text.split(start, 1)[1].split(end, 1)[0]

lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute('''
physical=0; donation=0; gold=0; blocked=false; nativeReason="CA_UNLEARN_NO_UNLEARN_ITEM"
function GetItemCount() return physical end
function GetMoney() return gold end
function UnitIsDeadOrGhost() return blocked end
function UnitAffectingCombat() return false end
function IsInInstance() return false,"none" end
function UnitCastingInfo() return nil end
function UnitChannelInfo() return nil end
function IsArea52ScrollRealm() return true end
Enum={GameMode={WildCard=1}}
C_Config={GetBoolConfig=function(key) return key=="CONFIG_AREA52_FLAT_RUNE_RESETS" end}
C_Player={IsHero=function() return true end}
C_GameMode={IsGameModeActive=function() return false end}
C_CharacterAdvancement={CanUnlearnID=function() return false,nativeReason,123 end}
C_MysticEnchant={CanReforgeItem=function() return false,"RE_REFORGE_WORLDFORGED_SCROLL" end,
HasNearbyMysticAltar=function() return true end, GetReforgeCost=function() return 250,1000 end}
CallBoardUI={BAZAAR_TOKEN=975001,MSGS={TOOLTIP_ERROR_TOKEN="token",TOOLTIP_ERROR_GOLD="gold"}}
ItemData={BAZAAR_TOKENS=975001}
function Button(cost)
 return {cost=cost,tokenCost=cost,moneyCost=cost,Enable=function(self) self.enabled=true end,
 Disable=function(self) self.enabled=false end,SetNormal=function(self) self.enabled=true end,
 SetUnavailable=function(self) self.enabled=false end}
end
frame={completeForTokenButton=Button(250),completeForGoldButton=Button(250)}
LotteryUI={TokenTab={buttons={Button(5),Button(5000)}}}
''')
lua.execute(block('CharacterAdvancementUtil.lua', 'Area52RuneResets = {}', 'local originalConfirmUnlearn'))
lua.execute(block('EnchantCollection.lua', 'local OriginalCanReforgeItem =', 'local OriginalReforgeResult'))
lua.execute(block('CallBoardWidgets.lua', 'function frame:BalanceCheck()', 'function frame:LevelCheck()'))
lua.execute(block('Lottery.lua', 'function LotteryUI.TokenTab:BAG_UPDATE()', 'LotteryUI.TokenTab:SetScript'))
lua.execute('''
assert(not C_CharacterAdvancement.CanUnlearnID(123))
assert(not C_MysticEnchant.CanReforgeItem(123))
frame:BalanceCheck();assert(not frame.completeForTokenButton.enabled)
LotteryUI.TokenTab:BAG_UPDATE();assert(not LotteryUI.TokenTab.buttons[1].enabled)
''')
lua.execute(wallet)
lua.execute('''
Area52Wallet.rows={};Area52Wallet.balances={[375250]="18446744073709551615",[975001]="18446744073709551615"}
assert(C_CharacterAdvancement.CanUnlearnID(123))
assert(C_MysticEnchant.CanReforgeItem(123))
frame:BalanceCheck();assert(frame.completeForTokenButton.enabled)
LotteryUI.TokenTab:BAG_UPDATE();assert(LotteryUI.TokenTab.buttons[2].enabled)
blocked=true;assert(not C_CharacterAdvancement.CanUnlearnID(123));blocked=false
nativeReason="OTHER_NATIVE_RESTRICTION";assert(not C_CharacterAdvancement.CanUnlearnID(123));nativeReason="CA_UNLEARN_NO_UNLEARN_ITEM"
Area52Wallet.balances={[375250]="249",[975001]="4"};physical=10000
assert(not C_CharacterAdvancement.CanUnlearnID(123))
assert(not C_MysticEnchant.CanReforgeItem(123))
frame:BalanceCheck();assert(not frame.completeForTokenButton.enabled)
LotteryUI.TokenTab:BAG_UPDATE();assert(not LotteryUI.TokenTab.buttons[1].enabled)
gold=1000;assert(C_MysticEnchant.CanReforgeItem(123));gold=0
Area52Wallet.Reset();physical=10000
assert(C_MysticEnchant.CanReforgeItem(123))
frame:BalanceCheck();assert(frame.completeForTokenButton.enabled)
LotteryUI.TokenTab:BAG_UPDATE();assert(LotteryUI.TokenTab.buttons[2].enabled)
assert(not C_CharacterAdvancement.CanUnlearnID(123)) -- inactive wallet retains native rejection
''')
print('PASS: actual reset/reforge/call-board/lottery functions; late wallet load, UINT64, insufficient ledger, restrictions, native fallback')

lua.execute('ItemData.SEASONAL_POINTS=97397; ItemData.MYSTIC_EXTRACT=98463; vanityItem={spCost=100}; isOwned=false')
seasonal = []
for line in source.splitlines():
    if 'vanityItem.spCost' in line and 'Area52Wallet.CanAfford' in line:
        seasonal.append(line.split('SetEnabled(',1)[1].rsplit(')',1)[0] if 'SetEnabled(' in line else line.split('=',1)[1].strip().rstrip(','))
assert len(seasonal) == 2
for expression in seasonal:
    run = lua.eval('function() return '+expression+' end')
    lua.execute('Area52Wallet.rows={};Area52Wallet.balances={[97397]="100"};physical=0')
    assert run()
    lua.execute('Area52Wallet.balances[97397]="99";physical=1000')
    assert not run()
lua.execute('MysticEnchantUtil={IsCollectionLearningFree=function() return false end}')
lua.execute(block('MysticEnchantUtil.lua', 'function MysticEnchantUtil.NeedsToPurchaseExtract()', '\nend')+'\nend')
lua.execute('Area52Wallet.balances={[98463]="1"};physical=0;assert(not MysticEnchantUtil.NeedsToPurchaseExtract())')
lua.execute('Area52Wallet.balances={[98463]="0"};physical=1000;assert(MysticEnchantUtil.NeedsToPurchaseExtract())')
for name in ['CharacterAdvancementCostUtil.lua', 'EnchantCollectionUtil.lua']:
    expressions = re.findall(r'\(Area52Wallet and Area52Wallet.CostCount\(ItemData\.\w+\) or GetItemCount\(ItemData\.\w+\)\)', (here/name).read_text())
    assert expressions
    for expression in expressions:
        key = re.search(r'ItemData\.(\w+)', expression).group(1)
        lua.execute('ItemData.'+key+'=98463;Area52Wallet.balances={[98463]="18446744073709551615"};physical=0')
        assert lua.eval(expression) == 9007199254740991
        lua.execute('Area52Wallet.balances[98463]="4294967295"')
        assert lua.eval(expression) == 4294967295
        lua.execute('Area52Wallet.balances[98463]="0";physical=1000')
        assert lua.eval(expression) == 0
        lua.execute('Area52Wallet.Reset();physical=3')
        assert lua.eval(expression) == 3
print('PASS: seasonal/Extract gates and every actual numeric cost-table substitution, exact bounded projection and fallback')
lua.execute('''
function SetupFrame(f)
 f.scripts={};f.shown=true
 function f:SetScript(event,fn) self.scripts[event]=fn end
 function f:HookBucketEvent() end
 function f:IsShown() return self.shown end
end
SetupFrame(frame);SetupFrame(LotteryUI.TokenTab)
ItemData.BAZAAR_TOKENS=975001
function frame:LevelCheck() end
''')
lua.execute(block('CallBoardWidgets.lua', 'function frame:BAG_UPDATE()', 'frame:SetScript'))
lua.execute(block('CallBoardWidgets.lua', 'frame:SetScript("OnShow", function(self)', 'frame:SetScript("OnHide"'))
lua.execute(block('Lottery.lua', 'LotteryUI.TokenTab:SetScript("OnShow", function(self)', 'LotteryUI.TokenTab:SetScript("OnHide"'))
lua.execute('''
frame.scripts.OnShow(frame);LotteryUI.TokenTab.scripts.OnShow(LotteryUI.TokenTab)
local count=#Area52Wallet.listeners
frame.scripts.OnShow(frame);LotteryUI.TokenTab.scripts.OnShow(LotteryUI.TokenTab)
assert(#Area52Wallet.listeners==count)
Area52Wallet.rows={};Area52Wallet.balances={[975001]="5000"};Area52Wallet.Notify()
assert(frame.completeForTokenButton.enabled and LotteryUI.TokenTab.buttons[2].enabled)
Area52Wallet.balances[975001]="0";Area52Wallet.Notify()
assert(not frame.completeForTokenButton.enabled and not LotteryUI.TokenTab.buttons[1].enabled)
''')
print('PASS: actual OnShow wallet listeners refresh active contract/lottery buttons without duplicate registrations')




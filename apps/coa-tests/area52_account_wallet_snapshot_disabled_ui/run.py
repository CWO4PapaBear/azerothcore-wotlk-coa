from pathlib import Path
import hashlib
import json
import os

try:
    from lupa.lua51 import LuaRuntime
except ImportError as error:
    raise SystemExit('Lua 5.1 binding unavailable: install lupa with lua51 support in the selected Python environment.') from error

here = Path(__file__).resolve().parent
client = Path(os.environ.get('AREA52_WALLET_CLIENT_DIR', here / 'fixtures/client-candidate'))
dependencies = Path(os.environ.get('AREA52_WALLET_CLIENT_DEPENDENCIES', here / 'fixtures/client-dependencies'))
inputs = json.loads((here / 'fixtures/inputs.json').read_text())
for relative, expected in inputs.items():
    group, name = relative.split('/', 1)
    path = (client if group == 'client-candidate' else dependencies) / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, 'Wallet UI input drift: ' + relative

lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute('''
GOLD = 'Gold'
events = {}
function CreateFrame()
    local frame = {scripts={}}
    function frame:RegisterEvent(event) events[event] = self end
    function frame:SetScript(event, callback) self.scripts[event] = callback end
    return frame
end
function UnitName() return 'Tester' end
function SendAddonMessage(prefix, message, channel, target) lastRequest = message end
function GetItemInfo(id) return 'Currency '..id,nil,nil,nil,nil,nil,nil,nil,nil,'icon' end
function GetItemCount() return 3 end
function GetCurrencyListSize() return 2 end
function GetCurrencyListInfo(index) return 'native '..index end
''')
toc = (dependencies / 'patch-B_Interface_FrameXML_FrameXML.toc').read_text(encoding='utf-8-sig')
assert toc.index('..\\SharedXML\\Util\\Mixin.lua') < toc.index('..\\SharedXML\\Scroll\\Scroll.xml')
assert toc.index('..\\SharedXML\\Scroll\\Scroll.xml') < toc.index('Ascension_CharacterFrame\\CharacterFrame.xml')
scroll = (dependencies / 'patch-B_Interface_SharedXML_Scroll_ScrollList.xml').read_text()
assert scroll.index('ScrollListItemBase.lua') < scroll.index('<Button')
lua.execute((dependencies / 'patch-B_Interface_SharedXML_Util_Mixin.lua').read_text(encoding='utf-8-sig'))
lua.execute('assert(not pcall(CreateFromMixins, ScrollListItemBaseMixin))')
lua.execute((dependencies / 'patch-B_Interface_SharedXML_Scroll_ScrollListItemBase.lua').read_text(encoding='utf-8-sig'))
lua.execute((client / 'CurrencyPanel.lua').read_text())
lua.execute('''
local W = Area52Wallet
assert(W.ValidAmount('18446744073709551615'))
assert(not W.ValidAmount('18446744073709551616'))
assert(not W.ValidAmount('01'))
assert(not W.ValidAmount('-1'))
assert(not W.ValidAmount('1e5'))
assert(W.AtLeast('9007199254740993', '9007199254740992'))
assert(not W.AtLeast('9007199254740992', '9007199254740993'))
assert(W.Gold('18446744073709551615') == '1844674407370955g 16s 15c')
assert(W.Gold('1') == '0g 0s 1c')
assert(W.Compact('18446744073709551615') == '1.844e19')
assert(W.DisplayAmount(0, '12345') == '1g 23s 45c')
assert(W.DisplayAmount(0, '0') == '0g 0s 0c')
assert(W.DisplayAmount(0, '18446744073709551615') == '1.844e15g')
assert(W.DisplayAmount(975001, '18446744073709551615') == '1.844e19')
assert(W.DisplayAmount(375250, '19') == '19')
assert(W.DisplayAmount(0, '1e5') == '?')
assert(W.CanAfford(975001, 3) and not W.CanAfford(975001, 4))
W.Request()
assert(lastRequest == 'GET|1')
assert(not W.Receive('A52WALLET','BEGIN|1|1','WHISPER','Other'))
assert(not W.Receive('A52WALLET','BEGIN|0|1','WHISPER','Tester'))
assert(W.Receive('A52WALLET','BEGIN|1|1','WHISPER','Tester'))
assert(W.Receive('A52WALLET','ROW|1|975001|18446744073709551615|A','WHISPER','Tester'))
assert(W.Receive('A52WALLET','ROW|1|383080|5|C','WHISPER','Tester'))
assert(not W.rows)
assert(W.Receive('A52WALLET','END|1|2','WHISPER','Tester'))
assert(W.Balance(975001) == '18446744073709551615')
assert(W.CanAfford(975001, '18446744073709551615'))
assert(not W.CanAfford(375250, 1))
assert(W.CanAfford(383080, 5) and not W.CanAfford(383080, 6))
assert(W.Info(1) == 'Currency 383080')
W.Request()
assert(W.Receive('A52WALLET','BEGIN|2|1','WHISPER','Tester'))
assert(W.Receive('A52WALLET','ROW|2|975001|4|A','WHISPER','Tester'))
assert(not W.Receive('A52WALLET','ROW|2|975001|4|A','WHISPER','Tester'))
assert(not W.Receive('A52WALLET','END|2|1','WHISPER','Tester'))
assert(W.Balance(975001) == '18446744073709551615')
W.Request()
assert(W.Receive('A52WALLET','BEGIN|3|1','WHISPER','Tester'))
assert(not W.Receive('A52WALLET','ROW|3|975001|18446744073709551616|A','WHISPER','Tester'))
assert(W.Balance(975001) == '18446744073709551615')
events.PLAYER_LEAVING_WORLD.scripts.OnEvent(events.PLAYER_LEAVING_WORLD, 'PLAYER_LEAVING_WORLD')
assert(W.rows == nil and W.Balance(975001) == nil)
local panel = {ScrollList={SetTemplate=function()end,SetGetNumResultsFunction=function(self,f)self.size=f end,
    GetSelectedHighlight=function()return{SetTexture=function()end}end},MarkDirty=function()end}
CurrencyPanelMixin.OnLoad(panel)
assert(panel.ScrollList.size() == 2)
assert(not W.Receive('A52WALLET','BEGIN|3|1','WHISPER','Tester'))
W.Request()
local request = lastRequest
local frame = events.CHAT_MSG_ADDON
frame.scripts.OnUpdate(frame, 3)
assert(lastRequest == request and W.requestAttempts == 2)
frame.scripts.OnUpdate(frame, 3)
assert(W.requestAttempts == 3)
frame.scripts.OnUpdate(frame, 3)
assert(not W.request)
assert(not W.Receive('A52WALLET','DIRTY','WHISPER','Other'))
assert(W.Receive('A52WALLET','DIRTY','WHISPER','Tester'))
frame.scripts.OnUpdate(frame, 0.3)
assert(lastRequest ~= request and W.requestAttempts == 1)
frame.dirty = true
frame.scripts.OnEvent(frame, 'PLAYER_LEAVING_WORLD')
request = lastRequest
frame.scripts.OnUpdate(frame, 10)
assert(not frame.dirty and not W.request and lastRequest == request)
''')
lua.execute('assert(loadstring(...))', (client / 'VanityStore.lua').read_text())
print('PASS Lua 5.1 wallet precision, snapshot framing, stale/sender guards, realm reset, native fallback and UI syntax')

lua.execute("""
local W=Area52Wallet
W.rows={{id=975001,amount='18446744073709551615',scope='A'}}
W.balances={[975001]='18446744073709551615'}
W.Request()
local frame=events.CHAT_MSG_ADDON
frame.dirty=true
assert(W.Receive('A52WALLET','DISABLED','WHISPER','Tester'))
assert(not W.rows and not W.balances and not W.request and W.disabled)
assert(W.CanAfford(975001,3) and not W.CanAfford(975001,4))
local previous=lastRequest
frame.scripts.OnUpdate(frame,10)
W.Request()
assert(lastRequest==previous and not W.request and not frame.dirty)
frame.scripts.OnEvent(frame,'PLAYER_ENTERING_WORLD')
assert(not W.disabled and W.request and not W.rows)
assert(not W.Receive('A52WALLET','DISABLED','WHISPER','Other'))
assert(W.Receive('A52WALLET','DISABLED','WHISPER','Tester'))
assert(W.Receive('A52WALLET','DIRTY','WHISPER','Tester'))
frame.scripts.OnUpdate(frame,0.3)
assert(not W.disabled and W.request)
frame.scripts.OnEvent(frame,'PLAYER_LEAVING_WORLD')
assert(not W.rows and not W.request and not W.disabled)
""")
print('PASS disabled/recovery snapshot clears stale wallet UI, stops retry, preserves fallback and realm reset')

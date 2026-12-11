from pathlib import Path
import os
import struct
import subprocess
import tempfile
from lupa.lua51 import LuaRuntime


def block(text, marker):
    start = text.index(marker)
    opening = text.index('{', start)
    end, depth = opening + 1, 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]


def native():
    root = Path(__file__).resolve().parents[3]
    source = (root/'src/server/coa/AscensionMysticKnightEpics.cpp').read_text()
    code = Path(__file__).with_name('native.cpp').read_text()
    code = code.replace('REPLACEMENT', block(source, 'void Replacement('))
    code = code.replace('SYNCHRONIZE', block(source, 'void Synchronize('))
    code = code.replace('REFRESH', block(source[source.index('class EpicPlayer'):], 'void Refresh('))
    raw = (Path(os.environ['COA_DBC_DIR'])/'Spell.dbc').read_bytes()
    magic, count, fields, size, strings = struct.unpack_from('<4s4I', raw)
    assert magic == b'WDBC' and fields == 234 and size == 936
    wanted = dict(zip([986281,986347,986348,986349,986350,986351,986352,986353,986354,986355],
                      [30,32,40,47,52,58,62,66,72,76]))
    seen = {}
    for i in range(count):
        offset = 20+i*size
        sid = struct.unpack_from('<I', raw, offset)[0]
        if sid in wanted:
            seen[sid] = struct.unpack_from('<I', raw, offset+39*4)[0]
    assert seen == wanted
    with tempfile.TemporaryDirectory() as temp:
        cpp = Path(temp)/'test.cpp'
        cpp.write_text(code)
        exe = Path(temp)/'test'
        subprocess.run(['c++','-std=c++20',str(cpp),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)
    refresh = block(source[source.index('class EpicPlayer'):], 'void Refresh(')
    for spell in (53486,53488,853486):
        assert 'spell == '+str(spell) in refresh
    print('PASS production grant synchronization: actual DBC levels, ten ranks, zero/one/three points, removal/relearning, level rollback, prerequisite loss, independent ownership, both restoration orders, realm isolation')


def main():
    native()
    path = Path(os.environ['AREA52_EXORCIST_CLIENT']) / 'Interface/FrameXML/GameTooltip.lua'
    text = path.read_text()
    vm = LuaRuntime()
    vm.execute('assert(loadstring(...))', text)
    start = text.index('function GameTooltip_GetExorcistUnlockRequirements(')
    stop = text.index('function GameTooltip_OnSetSpell(', start)
    vm.execute(text[start:stop])
    vm.execute('''
        realm, level, investment, known = "Area 52 - Free-Pick", 20, 0, {}
        function GetRealmName() return realm end
        C_Player = {IsHero=function() return true end}
        function UnitLevel() return level end
        function IsSpellKnown(id) return known[id] end
        function GetSpellInfo(id) return "spell", "rank", "icon" .. id end
        C_CharacterAdvancement = {GetTalentRankBySpellID=function(id) assert(id==53486); return investment end}
        local function check(h, l, t)
            local s = GameTooltip_GetExorcistUnlockRequirements(986280)
            local lines = {}; for line in s:gmatch("[^\\n]+") do lines[#lines+1]=line end
            assert(#lines==4)
            for i,met in ipairs({h,l,t}) do
                local color = met and "|cff1aff1a" or "|cfff83600"
                assert(lines[i]:sub(1,10)==color, lines[i])
            end
            assert(s:find("Player Level 30",1,true))
            assert(s:find("at least 1 talent point",1,true))
            assert(s:find("requires and consumes an Art of War proc",1,true))
        end
        for _,lvl in ipairs({20,29,30,80}) do
            level=lvl
            for rank=0,3 do
                investment=rank
                known={}; check(false,lvl>=30,rank>=1)
                for _,id in ipairs({78,284,285,1608,11564,11565,11566,11567,25286,29707,30324,47449,47450}) do
                    known={[id]=true}; check(true,lvl>=30,rank>=1)
                end
            end
        end
        for _,id in ipairs({986281,986347,986348,986349,986350,986351,986352,986353,986354,986355}) do
            assert(GameTooltip_GetExorcistUnlockRequirements(id))
        end
        investment=nil; check(true,true,false)
        assert(not GameTooltip_GetExorcistUnlockRequirements(81116))
        assert(not GameTooltip_GetExorcistUnlockRequirements(997220))
        realm="Other"; assert(not GameTooltip_GetExorcistUnlockRequirements(986280))
    ''')
    spell = text[text.index('function GameTooltip_OnSetSpell('):text.index('function GameTooltip_OnSetItem(')]
    assert 'GameTooltip_GetExorcistUnlockRequirements(spellID)' in spell
    assert 'description:SetText(exorcistRequirements' in spell
    assert 'GameTooltip_GetExorcistUnlockRequirements(enchant.SpellID)' in text
    print('PASS Lua 5.1 syntax, 224 prerequisite combinations, all Slash ranks, stale selection reset, realm isolation, spell/item tooltip integration')


if __name__ == '__main__':
    main()

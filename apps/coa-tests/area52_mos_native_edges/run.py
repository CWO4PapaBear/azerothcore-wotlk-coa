from pathlib import Path
import json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 info=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text();auras=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();effects=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text()
 a=effects.index('        if (m_spellInfo->Id == 983921');b=effects.index('\n        if (preserveState',a);predicate=effects[a:b].replace('return false;','return true;')
 records=json.loads(Path(__file__).with_name('records.json').read_text());r=records['980050']['record'];assert r[208]==8 and r[209:212]==[2,0,0] and r[225]==32 and not(r[7]&0x20000000)
 tests=['SpellInfo dark{8,{2,0,0},0};assert(dark.IsAffectedBySpellMods());']
 for id,slot in [(931124,1),(931234,0),(918427,0)]:
  r=records[str(id)]['record'];mask=[0xffffffff]*3 if id==931234 else r[122+slot*3:125+slot*3];tests.append('assert(dark.IsAffected(%d,{%d,%d,%d}));'%((r[208],)+tuple(mask)))
 tests.append('assert((SpellInfo{8,{0,0,536870912},0}.IsAffected(8,{0xffffffff,0xffffffff,0xffffffff})));assert((SpellInfo{8,{0,0,1073741824},0}.IsAffected(8,{0xffffffff,0xffffffff,0xffffffff})));assert(!(SpellInfo{5,{0,0,536870912},0}.IsAffected(8,{0xffffffff,0xffffffff,0xffffffff})));assert(!dark.IsAffected(5,{2,0,0}));assert(!dark.IsAffected(8,{4,0,0}));dark.AttributesEx3=0x20000000;assert(!dark.IsAffectedBySpellMods());')
 for id in [18094,18095]:
  r=records[str(id)]['record'];m=records['918094']['record'][122:125];tests.append('assert((SpellInfo{%d,{%d,%d,%d},0}.IsAffected(5,{%d,%d,%d})));'%((r[208],)+tuple(r[209:212])+tuple(m)))
 code=Path(__file__).with_name('extra.cpp').read_text().replace('@AFFECT@',extract(info,'bool SpellInfo::IsAffected(')).replace('@MODS@',extract(info,'bool SpellInfo::IsAffectedBySpellMods(')).replace('@COOLDOWN@',extract(auras,'bool Aura::IsProcOnCooldown(')).replace('@SET@',extract(auras,'void Aura::AddProcCooldown(TimePoint')).replace('@ADD@',extract(auras,'void Aura::AddProcCooldown(SpellProcEntry')).replace('@FILTER@',predicate).replace('@MASKTESTS@',''.join(tests))
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native DarkIntent SinisterStrike family-mask eligibility/ignore-modifier gate, Nightfall bothranks enchant mask, native ShadowStrikes per-aura cooldown boundaries4999/5000ms, native scoped Pestilence totem/playerCC exclusion. Masks pair with native modifier arithmetic; full combat resolution remains integrated native build and existing engine, not simulated gameplay.')
if __name__=='__main__':main()

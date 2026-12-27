from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/coa/AscensionHeroRogue.cpp').read_text()
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b].replace(' override','')
cast=s[s.index('class area52_evasion_cast'):];stun=s[s.index('class area52_evasion_stun'):]
metadata=block(s[s.index('class area52_rogue_ability_metadata'):],'void OnLoadSpellCustomAttr(')
metadata=metadata[metadata.index('        if (info->Id == 5277'):metadata.index('        if (info->Id == 954554)')]
code=Path(__file__).with_name('evasion_fixture.cpp').read_text().replace('@CHECK@',block(cast,'void OnSpellCheckCast(')).replace('@HIT@',block(cast,'void OnSpellHitResult(')).replace('@STUN@',block(stun,'void OnAuraApply(')).replace('@METADATA@',metadata)
assert 'uint8 miss, uint32, uint32, bool' in block(cast,'void OnSpellHitResult(')
assert 'uint8 /*missInfo*/, uint32 /*damage*/, uint32 /*healing*/' in ' '.join((root/'src/server/game/Scripting/ScriptDefines/AllSpellScript.h').read_text().split())
assert 'new area52_evasion_cast();' in s and 'new area52_evasion_stun();' in s
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS extracted Evasion exact50percent rangedavoidance bothranks, repeated metadata; fatigue success/miss/target/othermode/exception/duplicate and admission; actual stun versus otheraura cleanup. Native globalhook dispatch traced; full hit-roll/aura engine adapters.')

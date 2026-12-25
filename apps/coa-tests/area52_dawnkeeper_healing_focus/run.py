from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();spell=(root/'src/server/game/Spells/Spell.cpp').read_text();holy=(root/'src/server/coa/Area52HolyContracts.h').read_text();r=json.loads((scope/'dependency-records.json').read_text())
assert [r[str(i)]['fields'][80]+1 for i in [14913,15012,215012]]==[33,66,100]
assert r['831830']['fields'][95]==187 and r['831830']['fields'][80]==4294967275
start=unit.index('        if (AscensionFreePick::Applies(victim->ToPlayer()) && victim->HasAura(215012)');end=unit.index('\n    }\n',start);branch=unit[start:end]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CAPSTONE@',branch).replace('@HEALING@',block(holy,'inline bool HealingSpell(')).replace('@DELAYED@',block(spell,'void Spell::Delayed()')).replace('@CHANNEL@',block(spell,'void Spell::DelayedChannel()'))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact native HealingFocus capstone consumer branch/real Holy classifier:20point melee reduction only rank3 active Holy heal cast/channel; rank1/2, nonHoly/damage, completed/interrupted/noSpell/ranged/legacy/missinghelper and duplicatehelper controls. Whole Spell Delayed/DelayedChannel33/66/100% reductions,2hit limit,100%immunity,remaining timer clamp/native channel modifiedduration. Current-cast/aura/packet/world stores adapted; parent native melee-crit arithmetic separate.')

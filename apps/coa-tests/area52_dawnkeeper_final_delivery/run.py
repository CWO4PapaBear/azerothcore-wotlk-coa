from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
header=(root/'src/server/game/Entities/Unit/Unit.h').read_text()
spell=(root/'src/server/game/Spells/Spell.cpp').read_text()
code=Path(__file__).with_name('harness.cpp').read_text()
for key,body in [('HEALINFO',block(header,'class HealInfo\n')+';'),('ABSORB',block(unit,'void Unit::CalcHealAbsorb(')),('DELIVERY',block(unit,'int32 Unit::HealBySpell(')),('PACKET',block(unit,'void Unit::SendHealSpellLog(HealInfo')),('HIT',block(spell,'if (m_healing > 0)'))]:
 code=code.replace('@'+key+'@',body)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact native HealInfo, CalcHealAbsorb, HealBySpell, heal packet serialization and direct-heal hit branch: finite school absorbs, expiry, before-recipient copy basis, critical/normal/overheal/absorb proc payload, threat, forced visual crit and disabled proc controls. Health mutation, packet transport, world hooks, critical multiplier and downstream proc execution use explicit deterministic adapters; separate native critical/proc eligibility harnesses cover those consumers.')

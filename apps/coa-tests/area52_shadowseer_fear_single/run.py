
from pathlib import Path
import os,json,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();aura=(R/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text()
data=json.loads((T/'dependency-records.json').read_text());ids=[5782,6213,6215]
mask=re.search(r'SPELL_ATTR5_LIMIT_N\s*=\s*(0x[0-9a-fA-F]+)',defs)[1]
rows=''.join('{'+str(i)+','+str(data[str(i)]['fields'][9])+',5782},' for i in ids)
native='\n'.join([block(info,'bool SpellInfo::IsSingleTarget()'),block(aura,'bool Aura::IsSingleTargetWith('),block(unit,'void Unit::_AddAura(')])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@ROWS@',rows).replace('@MASK@',mask)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native SpellInfoIsSingleTarget, AuraIsSingleTargetWith and Unit_AddAura: all9 Fear rank pairs replace prior same-caster target, unrelated aura and another caster retained, repeated self registration and pre-removed guards. Raw LIMIT_N flag used; rank-chain lookup, unrelated aura stacking and world ownership transport adapted.')

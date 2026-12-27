from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/shared/SharedDefines.h').read_text();enums='\n'.join(block(s,'enum '+x)+';' for x in ['SpellAttr1','SpellAttr5','SpellAttr6','SpellCastResult','Mechanics','SpellPreventionType','DispelType']);enums+=block((root/'src/server/game/Entities/Unit/UnitDefines.h').read_text(),'enum UnitFlags :')+';'
native=block((root/'src/server/game/Spells/Spell.cpp').read_text(),'SpellCastResult Spell::CheckCasterAuras(')
r=json.loads((scope/'dependency-records.json').read_text())['47585']['fields'];assert r[9]&8 and r[9]&0x20000
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@NATIVE@',native).replace('@ATTR1@',str(r[5])).replace('@ATTR5@',str(r[9])).replace('@ATTR6@',str(r[10])).replace('@PREVENT@',str(r[214]))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native CheckCasterAuras with actual47585 attributes/prevention and native enums: stun/freeze/horror, fear, silence, combined flags accepted; confusion/sleep/knockout rejected; unrelated ordinary spells blocked and prevention-only semantics checked. Generic aura/world/ownership lookups adapted; no client gameplay claim.')

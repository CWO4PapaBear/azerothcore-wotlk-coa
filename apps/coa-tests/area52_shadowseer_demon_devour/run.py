from pathlib import Path
import json,os,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();r=json.loads((scope/'dependency-records.json').read_text())['370']['fields'];assert r[71]==38 and r[80]+1==1 and r[110]==1 and r[86]==6
native='\n'.join([block(unit,'void Unit::GetDispellableAuraList('),block(effects,'void Spell::EffectDispel('),block(spell,'void Spell::SendSpellCooldown(')])
records=json.loads((scope/'dependency-records.json').read_text());grants=json.loads((scope/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'];calls=[]
for sid in grants:
 record=records[str(sid)];f=record['fields']
 if record['name']!='Devour Magic':continue
 assert f[71]==38 and f[1]==12 and f[208]==5 and f[75]==1
 amount=(f[81]^0x80000000)-0x80000000+1
 calls.append('Run('+str(sid)+','+str(amount)+');')
assert len(calls)==7 and [sid for sid in grants if records[str(sid)]['name']=='Devour Magic']==[19505,19731,19734,19736,27276,27277,48011]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@DEVOUR_CASES@',''.join(calls))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS extracted whole EffectDispel Devour category/family branch: successful selfheal, owner glyph heal, no-glyph owner and empty/resisted exclusion; all7frozen ranks/category/family/actualE1heal amounts; generic native heal arithmetic covered separately.')

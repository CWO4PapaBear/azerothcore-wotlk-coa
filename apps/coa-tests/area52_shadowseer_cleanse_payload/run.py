from pathlib import Path
import json,os,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();r=json.loads((scope/'dependency-records.json').read_text())['370']['fields'];assert r[71]==38 and r[80]+1==1 and r[110]==1 and r[86]==6
records=json.loads((scope/'dependency-records.json').read_text())
for id in [527,988,4987]:
 r=records[str(id)]['fields'];indices=[i for i in range(3) if r[71+i]==38];assert len(indices)==(3 if id==4987 else 1)
 assert [r[110+i] for i in indices]==([4,3,1] if id==4987 else [1])
 assert all(r[80+i]+r[74+i]==1 for i in indices)
native='\n'.join([block(unit,'void Unit::GetDispellableAuraList('),block(effects,'void Spell::EffectDispel('),block(spell,'void Spell::SendSpellCooldown(')])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native GetDispellableAuraList and EffectDispel for527/988 oneharmfulMagic and4987 onePoison+oneDisease+oneMagic; actualall3effects and basevalues, repeatcast/empty, beneficial/passive/Banish/Curse exclusions and UnholyBlight diseaseprotection; success callbacks/charges/resist controls retained fromPurge. Target admission/SpiritCD separatelynative-qualified; aura storage/RNG/log/removaltransport adapters, no livegameplayclaim.')

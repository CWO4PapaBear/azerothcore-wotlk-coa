from pathlib import Path
import json,os,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();r=json.loads((scope/'dependency-records.json').read_text())['370']['fields'];assert r[71]==38 and r[80]+1==1 and r[110]==1 and r[86]==6
native='\n'.join([block(unit,'void Unit::GetDispellableAuraList('),block(effects,'void Spell::EffectDispel('),block(spell,'void Spell::SendSpellCooldown(')])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native dispellable-aura selection + EffectDispel on actual one-effect enemy Magic Purge: one beneficial buff only, harmful/passive/other-type/Banish excluded, immunity/resist and empty controls, charge reduction/log/success callback; whole SendSpellCooldown returns for fully triggered helper before personal cooldown/charge settlement. Aura storage/RNG/log packets/removal and other script hooks adapted; no live combat claim.')

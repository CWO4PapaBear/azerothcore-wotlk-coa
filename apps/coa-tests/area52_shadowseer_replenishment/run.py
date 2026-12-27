from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_generic.cpp').read_text();native='\n'.join(block(s,key)+';' for key in ['enum Replenishment','class spell_gen_replenishment :','class spell_gen_replenishment_aura :']);assert 'RegisterSpellAndAuraScriptPair(spell_gen_replenishment, spell_gen_replenishment_aura);' in s
predicates='namespace Acore{'+block((root/'src/server/game/Grids/Notifiers/GridNotifiers.h').read_text(),'class PowerCheck')+';'+block((root/'src/server/game/Entities/Unit/Unit.h').read_text(),'class PowerPctOrderPred')+';}';bindings=(scope/'sql/scripts.tsv').read_text()
records=json.loads((scope/'dependency-records.json').read_text())
for id in [57669,61782]:
 assert str(id)+'\tspell_gen_replenishment' in bindings
 r=records[str(id)]['fields'];assert r[71]==6 and r[95]==24 and r[98]==1000 and r[110]==0 and r[86]==56 and r[92]==12
code=Path(__file__).with_name('harness.cpp').read_text().replace('@PREDICATES@',predicates).replace('@CLASSES@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native Replenishment spell/aura classes and PowerCheck/PowerPctOrderPred, pair registration/current SQL binding; exact10lowest mana percentages out of16, nonmana rejected, <=10 retained, arenacasteronly/nonplayer; Validate missinghelper and effectall/raid+effect0periodic hooks. Both helper mana scaling0/1/499/500/1000/100000 maxmana, currentzero/full/partial eligibility,0max rejection and recalculation. Timer/mana delivery and raid/faction selection are separate native gates; actual world transport adapted.')

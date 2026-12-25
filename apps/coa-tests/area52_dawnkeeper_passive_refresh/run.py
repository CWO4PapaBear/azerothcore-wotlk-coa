from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for modifier in [947509,916266]:
 for slot in ([0] if modifier==947509 else [0,1]):
  r=records[str(modifier)]['fields'];mask=r[122+3*slot:125+3*slot];operation=r[110+slot]
  for id,v in records.items():
   f=v['fields'];eligible=v['name']=='Divine Aegis' and int(id) in [47509,47511,47515] if modifier==947509 else v['name'] in (['Earthliving Weapon (Passive)','Frostbrand Weapon (Passive)'] if slot==0 else ['Flametongue Weapon (Passive)'])
   if not eligible:continue
   assert f[4]&64
   cases.append('Check('+str(modifier)+','+str(slot)+','+str(operation)+','+id+','+str(f[208])+',{'+','.join(str(x)+'u' for x in f[209:212])+'},{'+','.join(str(x)+'u' for x in mask)+'});')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@APPLY@',block((root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::ApplySpellMod(')).replace('@CASES@','\n'.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native ApplySpellMod dispatch/recalculation for everycaptured Earthliving/Flametongue/Frostbrand passive and3Aegis ranks: expected effect1/effect2 only on add/remove/reapply, owned passive/permanent and shapeshift checks; foreigncaster/active/ineligible/nonplayer/charged/recursive controls. RecalculateAmount endpoint and modifier registration stores adapted; actual amount/targeting/copies qualified by rare suite, stat delivery separate.')

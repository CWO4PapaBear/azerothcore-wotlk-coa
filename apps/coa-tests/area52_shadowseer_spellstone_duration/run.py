from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text());raw=(scope/'dbc/SpellItemEnchantment.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert f==38;enchants={r[0]:r for r in struct.iter_unpack('<38I',raw[20:20+n*z])};setup=[];cases=[];audit=[]
for id in [55171,55175,55178,55188,55190,55194]:
 r=records[str(id)]['fields'];assert r[71]==54 and r[208]==5;enchant=enchants[r[110]];assert enchant[2:5]==(3,0,0);assert str(enchant[11]) in records
 setup.append('manager.rows['+str(id)+']={'+str(id)+',5,{'+','.join(str(x)+'u' for x in r[209:212])+'},{{'+str(r[110])+'}}};store.rows['+str(r[110])+']={'+str(enchant[1])+'};')
 cases.append('Check('+str(id)+','+str(r[110])+','+str(enchant[1])+');');audit.append({'spell':id,'enchant':r[110],'passive':enchant[11],'charges':enchant[1]})
source=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();code=Path(__file__).with_name('harness.cpp').read_text().replace('@HANDLER@',block(source,'void Spell::EffectEnchantItemTmp(')).replace('@SETUP@',''.join(setup)).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
(scope/'spellstone-enchant-audit.json').write_text(json.dumps(audit,indent=2))
print('PASS whole native temporary enchant handler all6current Spellstone ranks: exact enchant/passive/charge mapping, Area52twohours, preserved legacyonehour, owner/trade remove-old/set/apply-new order, noowner/missingzeroenchant/nulltarget/nonplayer/wrongmode guards. Item persistence/equipped-effect dispatch and actual timer expiration separately qualified.')

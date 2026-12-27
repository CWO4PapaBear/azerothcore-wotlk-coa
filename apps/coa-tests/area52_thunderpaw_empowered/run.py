from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/Area52Thunderpaw.inc').read_text();native=''.join(block(source,key) for key in ['bool AuthorizedVoltaicBite(','uint32 EmpoweredRank(','uint32 EmpoweredElement(','void EmpoweredHit(','void EmpoweredAfterCast('])
def dbc(path):
 b=path.read_bytes();_,n,f,z,ss=struct.unpack_from('<4s4I',b);return {r[0]:r for r in struct.iter_unpack('<'+str(f)+'I',b[20:20+n*z])}
spells=dbc(scope/'staged/server/Spell.dbc');enchants=dbc(scope/'staged/server/SpellItemEnchantment.dbc');setup=[];positive={987622:[],987623:[]}
for id,r in enchants.items():
 found=0
 for slot in range(3):
  spell=spells.get(r[11+slot])
  if r[2+slot]!=3 or not spell or spell[208]!=11:continue
  if spell[209]&0x200000:found=987622
  if spell[211]&0x400000:found=987623
 if not found:continue
 positive[found].append(id);setup.append('store.rows['+str(id)+']={{{'+','.join(map(str,r[2:5]))+'}},{{'+','.join(map(str,r[11:14]))+'}}};')
 for sid in r[11:14]:
  if sid in spells:
   row=spells[sid];setup.append('manager.rows['+str(sid)+']={'+str(sid)+','+str(row[208])+',1,{{'+','.join(map(str,row[209:212]))+'}}};')
assert len(positive[987622])>=10 and len(positive[987623])>=9
for id in [30798,830798,17364,32175,32176,92826,92830,987622,987623]:
 r=spells[id];setup.append('manager.rows['+str(id)+']={'+str(id)+','+str(r[208])+','+str(2 if id==830798 else 1)+',{{'+','.join(map(str,r[209:212]))+'}}};')
setup.append('manager.rows[92826].effects[1].TriggerSpell=92830;')
for id,school in [(987622,4),(987623,16)]:assert spells[id][71]==31 and spells[id][80]+spells[id][74]==25 and spells[id][225]==school
spell=(root/'src/server/game/Spells/Spell.cpp').read_text();assert spell.count('Area52Thunderpaw::EmpoweredHit(caster, unitTarget, m_spellInfo, scriptDamageResult);')==1
assert spell.count('CallScriptAfterCastHandlers();'+chr(10)+'    Area52Thunderpaw::EmpoweredAfterCast(this);')==1
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@SETUP@',''.join(setup)).replace('@FIRE@',str(positive[987622][0])).replace('@FROST@',str(positive[987623][0])).replace('@ALL_FIRE@',','.join(str(id)+'u' for id in positive[987622])).replace('@ALL_FROST@',','.join(str(id)+'u' for id in positive[987623]))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual EmpoweredStormstrike rank/imbue/direct-hit/after-cast functions: native item-effect metadata for every captured Flame/Frost enchant, per-hand payload, independent3roll outcomes, guaranteedrank2 without random draws, missing/broken/disarmed/foreign/unlearned/zero/self/other spell rejection, authorizedBite mainhand and oneNature roll per parent. Weapon-percent damage engine, aura/cast implementation and actual ownership resolver are separate gates.')

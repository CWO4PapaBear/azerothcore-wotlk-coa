
from pathlib import Path
import os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
source=(root/'src/server/game/Entities/Player/Player.cpp').read_text().split('void Player::AddSpellAndCategoryCooldowns(',1)[1]
policy=source[source.index('    bool const area52SharedDefensive'):source.index('    time_t catrecTime;')]
dispatch=block(source,'    if (cat && catrec > 0)')
policy='bool const area52SharedGapCloser=false;\n'+policy
b=(scope/'dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);assert(f,z)==(234,936)
rows={r[0]:r for r in struct.iter_unpack('<234I',b[20:20+n*z])}
records=[]
for id in [954814,12328,13877,19263,31224,642,1022,45438,645438]:
 r=rows[id];records.append('{'+','.join(map(str,[id,r[208],r[1],r[29],r[30]]))+'}')
assert all(rows[id][1]==1000 for id in [954814,12328,13877])
assert rows[954814][208]==rows[12328][208]==4 and rows[13877][208]==8
assert [rows[id][30] for id in [954814,12328,13877]]==[60000,60000,120000]
code=(root/'apps/coa-tests/area52_wind_defensive_cooldown/harness.cpp').read_text().split('int main(){',1)[0]
code=code.replace('void cast(SpellInfo const*spellInfo){uint32 itemId=0,cat=spellInfo->category;', 'void cast(SpellInfo const*spellInfo,uint32 itemId=0){uint32 cat=spellInfo->category;')
code=code.replace('@POLICY@',policy).replace('@DISPATCH@',dispatch)
code+=r"""
int main(){
 for(SpellInfo row:std::initializer_list<SpellInfo>{@RECORDS@}){manager.rows.emplace(row.Id,row);sSpellsByCategoryStore[row.category].insert({false,row.Id});}
 manager.rows.emplace(900001,SpellInfo{900001,16,1000,60000,60000});sSpellsByCategoryStore[1000].insert({false,900001});
 manager.rows.emplace(900002,SpellInfo{900002,8,1000,60000,60000});sSpellsByCategoryStore[1000].insert({false,900002});
 manager.rows.emplace(900003,SpellInfo{900003,8,1000,60000,0});sSpellsByCategoryStore[1000].insert({false,900003});
 for(bool realm:{false,true})for(unsigned id:{954814u,12328u,13877u}){
  Player p;p.area=realm;p.cast(manager.GetSpellInfo(id));
  for(unsigned other:{954814u,12328u,13877u}){
   bool admitted=realm||manager.rows.at(id).SpellFamilyName==manager.rows.at(other).SpellFamilyName;
   assert(p.cooldowns.contains(other)==admitted);
   if(admitted)assert(p.cooldowns.at(other)==unsigned(manager.rows.at(id).CategoryRecoveryTime));
  }
  assert(!p.cooldowns.contains(900001));
  assert(p.cooldowns.contains(900002)==(id==13877));
  assert(!p.cooldowns.contains(900003));
 }
 for(unsigned id:{954814u,12328u,13877u}){Player p;p.cast(manager.GetSpellInfo(id),1);assert(p.cooldowns.size()==1&&p.cooldowns.contains(id));}
 for(unsigned id:{19263u,31224u,642u,1022u,45438u}){
  Player p;p.cast(manager.GetSpellInfo(id));
  for(unsigned other:{19263u,31224u,642u,1022u,45438u})assert(p.cooldowns.at(other)==(other==id?unsigned(manager.rows.at(id).RecoveryTime):30000u));
  assert(!p.cooldowns.contains(645438));
 }
 Player other;other.area=false;other.cast(manager.GetSpellInfo(19263));assert(other.cooldowns.size()==1&&other.cooldowns.at(19263)==120000);
}
""".replace('@RECORDS@',','.join(records))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS native category policy+complete dispatch for mounted Bloodbath/Sweeping/BladeFlurry: all directed pairs60/60/120seconds, otherrealm/family/item/zerocategory exclusions and all5existing defensive shared cooldowns. Category store populated from frozen records; cooldown storage/elapsed clock/cast admission remain adapters or separate gates. No pre-fix execution.')

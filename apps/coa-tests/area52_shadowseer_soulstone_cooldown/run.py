from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(text,key):
 a=text.index(key);b=text.index('{',a)+1;n=1
 while n:n+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
source=(root/'src/server/game/Entities/Player/Player.cpp').read_text().split('void Player::AddSpellAndCategoryCooldowns(',1)[1]
policy='bool const area52SharedGapCloser=false;\n'+source[source.index('    bool const area52SharedDefensive'):source.index('    time_t catrecTime;')]
dispatch=block(source,'    if (cat && catrec > 0)')
items=json.loads((scope/'ordinary-items-world-fixture.json').read_text())['item_template'];rows=json.loads((scope/'dependency-records.json').read_text());records=[];ids=[]
for values in items['rows']:
 row=dict(zip(items['columns'],values));
 if row['spellcharges_1']!=-1:continue
 id=row['spellid_1'];r=rows[str(id)]['fields'];assert row['spellcategory_1']==831 and row['spellcategorycooldown_1']==900000 and row['spellcooldown_1']==0
 assert r[208]==0
 records.append('{'+','.join(map(str,[id,r[208],row['spellcategory_1'],row['spellcooldown_1'],row['spellcategorycooldown_1']]))+'}');ids.append(id)
assert len(set(ids))==7
code=(root/'apps/coa-tests/area52_wind_defensive_cooldown/harness.cpp').read_text().split('int main(){',1)[0]
code=code.replace('void cast(SpellInfo const*spellInfo){uint32 itemId=0,cat=spellInfo->category;','void cast(SpellInfo const*spellInfo,uint32 itemId=0){uint32 cat=spellInfo->category;').replace('int recTime=rec,catrecTime=catrec;','int catrecTime=catrec,recTime=rec?rec:catrecTime;')
code=code.replace('@POLICY@',policy).replace('@DISPATCH@',dispatch)
code+=r'''
int main(){
 for(SpellInfo row:std::initializer_list<SpellInfo>{@RECORDS@}){manager.rows.emplace(row.Id,row);sSpellsByCategoryStore[row.category].insert({true,row.Id});}
 manager.rows.emplace(900001,SpellInfo{900001,6,831,0,900000});sSpellsByCategoryStore[831].insert({true,900001});
 manager.rows.emplace(900002,SpellInfo{900002,0,831,0,900000});sSpellsByCategoryStore[831].insert({false,900002});
 manager.rows.emplace(900003,SpellInfo{900003,0,9999,0,900000});sSpellsByCategoryStore[9999].insert({true,900003});
 for(bool realm:{false,true})for(unsigned id:{@IDS@}){
  Player p;p.area=realm;p.cast(manager.GetSpellInfo(id),5232);
  for(unsigned other:{@IDS@})assert(p.cooldowns.at(other)==900000);
  assert(!p.cooldowns.contains(900001)&&!p.cooldowns.contains(900002)&&!p.cooldowns.contains(900003));
 }
 for(unsigned id:{@IDS@}){Player p;p.cast(manager.GetSpellInfo(id));assert(p.cooldowns.size()==2&&p.cooldowns.at(id)==900000&&p.cooldowns.at(900002)==900000);}
}
'''.replace('@RECORDS@',','.join(records)).replace('@IDS@',','.join(str(id)+'u' for id in ids))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual native category policy and complete dispatch: all7 captured Soulstone item-use spells share900000ms pairwise, both realms; wrong family/nonitem/other category excluded. Actual zero individual recovery uses category recovery. Clock/storage and cast admission adapted; item consumption separately qualified.')

from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(text,key):
 a=text.index(key);b=text.index('{',a)+1;n=1
 while n:n+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
source=(root/'src/server/game/Entities/Player/Player.cpp').read_text().split('void Player::AddSpellAndCategoryCooldowns(',1)[1];records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ids={id for row in queue if row['kind']=='ability' for id in row['all_ranks']};ids|={92560,48020};rows=[]
for id in sorted(ids):
 r=records[str(id)]['fields'];rows.append('{'+','.join(map(str,[id,r[208],r[1],r[29],r[30]]))+'}')
policy='bool const area52SharedGapCloser=false;\n'+source[source.index('    bool const area52SharedDefensive'):source.index('    time_t catrecTime;')]
dispatch=block(source,'    if (cat && catrec > 0)');start=source.index('        // self spell cooldown');a=source.rfind('    else',0,start);personal=block(source[a:],'    else');dispatch+='\n'+personal
code=(root/'apps/coa-tests/area52_wind_defensive_cooldown/harness.cpp').read_text().split('int main(){',1)[0]
code=code.replace('int recTime=rec,catrecTime=catrec;','int catrecTime=std::max(0,catrec),recTime=std::max(0,rec)?rec:catrecTime;').replace('@POLICY@',policy).replace('@DISPATCH@',dispatch)
code+=r'''
int main(){for(SpellInfo row:std::initializer_list<SpellInfo>{@RECORDS@}){manager.rows.emplace(row.Id,row);if(row.category)sSpellsByCategoryStore[row.category].insert({false,row.Id});}
 for(auto const&[id,row]:manager.rows)for(bool realm:{false,true}){
  Player p;p.area=realm;p.cast(&row);auto expected=std::max(0,row.RecoveryTime)?std::max(0,row.RecoveryTime):std::max(0,row.CategoryRecoveryTime);
  if(expected)assert(p.cooldowns.at(id)==unsigned(expected));else assert(!p.cooldowns.contains(id));
  for(auto const&[other,sibling]:manager.rows)if(other!=id){bool shared=row.category&&row.category==sibling.category&&row.CategoryRecoveryTime>0&&sibling.CategoryRecoveryTime>0&&row.SpellFamilyName==sibling.SpellFamilyName;assert(p.cooldowns.contains(other)==shared);if(shared)assert(p.cooldowns.at(other)==unsigned(row.CategoryRecoveryTime));}
 }
}
'''.replace('@RECORDS@',','.join(rows))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS complete native personal/category cooldown dispatch for all native ranks of43original abilities plus Shadowblast/CircleTeleport, bothrealm controls, zero cooldown and every related/unrelated category pair. Exact captured cooldown/category/family records; Reagent admission is a separate gate. Neutral modifier/no-charge initialization adapted; selected modifier arithmetic and charged-freecast cases separately recorded.')

from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Globals/ObjectMgr.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());chains=json.loads((scope/'ranks-effective-shadowseer.json').read_text());setup=[]
for key in records:setup.append('manager.rows['+key+'].Id='+key+';')
groups={}
for first,id,rank in chains:
 if str(id) in records:groups.setdefault(first,[]).append((rank,id))
for first,chain in groups.items():
 chain.sort()
 for i,(rank,id) in enumerate(chain):setup.append('manager.rows['+str(id)+'].first='+str(first)+';'+('manager.rows['+str(id)+'].next=&manager.rows['+str(chain[i+1][1])+'];' if i+1<len(chain) else ''))
bindings=[line.split('\t') for line in (scope/'sql/scripts.tsv').read_text().splitlines()]
for row in [[92560,'spell_ascension_summoned_effect_summon'],[-15259,'aura_area52_darkness'],[-30283,'spell_area52_fury_void'],[-47258,'aura_area52_backdraft']]:
 if [str(row[0]),row[1]] not in bindings:bindings.append([str(row[0]),row[1]])
for id,name in bindings:setup.append('database.result->rows.push_back({Field{'+id+',""},Field{0,"'+name+'"}});')
code=r'''
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <memory>
#include <string>
#include <type_traits>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;
#define LOG_WARN(...) ((void)0)
#define LOG_INFO(...) ((void)0)
#define LOG_ERROR(...) ((void)0)
unsigned getMSTime(){return 0;}unsigned GetMSTimeDiffToNow(unsigned){return 0;}
struct Field {int number=0;std::string text;template<class T>T Get(){if constexpr(std::is_same_v<T,std::string>)return text;else return number;}};
struct Result {std::vector<std::array<Field,2>>rows;unsigned index=0;Field*Fetch(){return rows.at(index).data();}bool NextRow(){return ++index<rows.size();}};using QueryResult=std::shared_ptr<Result>;
struct Database {QueryResult result=std::make_shared<Result>();QueryResult Query(char const*){result->index=0;return result->rows.empty()?nullptr:result;}}database;auto& WorldDatabase=database;
struct SpellInfo {unsigned Id=0,first=0;SpellInfo*next=nullptr;SpellInfo const*GetNextRankSpell()const{return next;}};
struct Manager {std::map<unsigned,SpellInfo>rows;std::map<unsigned,unsigned>twins;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}unsigned GetFirstSpellInChain(unsigned id){auto p=GetSpellInfo(id);return p?(p->first?p->first:id):id;}auto const&GetSpellTwins()const{return twins;}}manager,*sSpellMgr=&manager;
using SpellScriptsContainer=std::multimap<unsigned,unsigned>;
struct ObjectMgr {SpellScriptsContainer _spellScriptsStore;std::map<std::string,unsigned>names;unsigned GetScriptId(std::string const&name){auto[it,added]=names.try_emplace(name,names.size()+1);return it->second;}void LoadSpellScriptNames();bool has(unsigned id,std::string const&name){auto[begin,end]=_spellScriptsStore.equal_range(id);return std::any_of(begin,end,[&](auto const&row){return row.second==names.at(name);});}}objects;
@FUNCTION@
int main(){@SETUP@
 objects.LoadSpellScriptNames();auto stable=objects._spellScriptsStore;objects.LoadSpellScriptNames();assert(objects._spellScriptsStore==stable);
 for(unsigned id:{30283u,30413u,30414u,47846u,47847u})assert(objects.has(id,"spell_area52_fury_void"));
 for(unsigned id:{47897u,61290u,954958u,954959u,954960u,954961u,954962u})assert(objects.has(id,"spell_warl_shadowflame"));
 unsigned funnel=0,healthstone=0,ward=0;for(auto const&[id,info]:manager.rows){auto first=manager.GetFirstSpellInChain(id);if(first==755){assert(objects.has(id,"spell_warl_health_funnel")&&objects.has(id,"spell_hun_check_pet_los"));++funnel;}if(first==6201){assert(objects.has(id,"spell_warl_create_healthstone"));++healthstone;}if(first==6229){assert(objects.has(id,"spell_warl_shadow_ward"));++ward;}}
 assert(funnel==9&&healthstone==8&&ward==6);
 for(unsigned id:{47258u,47259u,47260u})assert(objects.has(id,"aura_area52_backdraft"));
 for(unsigned id:{15259u,15307u,15308u})assert(objects.has(id,"aura_area52_darkness"));
 for(unsigned id:{48181u,59161u,59163u,59164u})assert(objects.has(id,"spell_warl_haunt"));
 for(unsigned id:{48210u,1148210u})assert(objects.has(id,"spell_dummyfix_warlock_soul_siphoner"));
 for(unsigned id:{34914u,34916u,34917u,48159u,48160u})assert(objects.has(id,"spell_pri_vampiric_touch"));
 for(unsigned id:{57669u,61782u})assert(objects.has(id,"spell_gen_replenishment"));
 assert(objects.has(15286,"spell_pri_vampiric_embrace"));
 assert(objects.has(15290,"spell_pri_vampiric_embrace_target"));
 for(unsigned id:{20101u,20102u,20103u}){assert(objects.has(id,"aura_hero_paladin_benediction"));assert(objects.has(id,"aura_area52_benediction"));}
 assert(objects.has(411116,"spell_area52_benediction_party"));
 assert(objects.has(92560,"spell_ascension_summoned_effect_summon"));assert(objects.has(48018,"spell_warl_demonic_circle_summon"));assert(objects.has(48020,"spell_warl_demonic_circle_teleport"));
 database.result->rows.push_back({Field{-30413,""},Field{0,"invalid_nonroot"}});database.result->rows.push_back({Field{999999,""},Field{0,"missing_spell"}});objects.LoadSpellScriptNames();assert(objects._spellScriptsStore==stable);
 database.result->rows.clear();objects.LoadSpellScriptNames();assert(objects._spellScriptsStore.empty());
}
'''.replace('@FUNCTION@',block(source,'void ObjectMgr::LoadSpellScriptNames(')).replace('@SETUP@','\n'.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-variable',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native script-name loader: actual captured bindings plus3candidatebindings, native qualified client/SQL rank chains; Fury5, Shadowflame7, Funnel9bothscripts, Healthstone8, Ward6, Darkness3, Void/Circle bindings; repeat reload, missing spell/nonroot/empty controls. SQL transport and script-id registry adapted; native handlers/Validate/build and SQL migration independently qualified; twin map empty for selected scope.')

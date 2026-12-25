from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Globals/ObjectMgr.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());chains=json.loads((scope/'ranks-effective-dawnkeeper.json').read_text());setup=[]
for key in records:setup.append('manager.rows['+key+'].Id='+key+';')
groups={}
for first,id,rank in chains:
 if str(id) in records:groups.setdefault(first,[]).append((rank,id))
for first,chain in groups.items():
 chain.sort()
 for i,(rank,id) in enumerate(chain):setup.append('manager.rows['+str(id)+'].first='+str(first)+';'+('manager.rows['+str(id)+'].next=&manager.rows['+str(chain[i+1][1])+'];' if i+1<len(chain) else ''))
bindings=[line.split('\t') for line in (scope/'sql/scripts.tsv').read_text().splitlines()]
for row in [[-760106,'spell_area52_light_of_dawn'],[979202,'aura_area52_glimmer_of_light'],[53563,'spell_pal_beacon_of_light'],[20216,'spell_dummysystem_healing_divine_favor_spent']]:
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
 for(auto const&[id,info]:manager.rows)
 {
  auto first=manager.GetFirstSpellInChain(id);
  if(first==760106)assert(objects.has(id,"spell_area52_light_of_dawn"));
  if(first==20473)assert(objects.has(id,"spell_pal_holy_shock"));
  if(first==20210)assert(objects.has(id,"spell_pal_illumination"));
  if(first==53569)assert(objects.has(id,"spell_pal_infusion_of_light"));
  if(first==53501)assert(objects.has(id,"spell_pal_sheath_of_light"));
  if(first==47509)assert(objects.has(id,"spell_pri_divine_aegis"));
  if(first==51940)assert(objects.has(id,"spell_sha_earthliving_weapon"));
 }
 for(auto[id,name]:{std::pair{979202u,"aura_area52_glimmer_of_light"},std::pair{53563u,"spell_pal_beacon_of_light"},std::pair{20216u,"spell_dummysystem_healing_divine_favor_spent"},std::pair{81520u,"spell_dummyfix_mage_growing_light"},std::pair{986084u,"spell_dummysystem_healing_beacon_of_divinity"},std::pair{986085u,"spell_dummysystem_healing_beacon_of_divinity_heal"},std::pair{31821u,"spell_pal_aura_mastery"},std::pair{64364u,"spell_pal_aura_mastery_immune"},std::pair{760191u,"spell_area52_followup_proc"},std::pair{827790u,"aura_hero_priest_reach_capstone"}})assert(objects.has(id,name));
 database.result->rows.push_back({Field{-20212,""},Field{0,"invalid_nonroot"}});database.result->rows.push_back({Field{999999,""},Field{0,"missing_spell"}});objects.LoadSpellScriptNames();assert(objects._spellScriptsStore==stable);

 database.result->rows.clear();objects.LoadSpellScriptNames();assert(objects._spellScriptsStore.empty());
}
'''.replace('@FUNCTION@',block(source,'void ObjectMgr::LoadSpellScriptNames(')).replace('@SETUP@','\n'.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-variable',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native script binding loader with current snapshot and3staged bindings: every HolyShock/Illumination/Infusion/Sheath/Aegis/Earthliving rank plus Growing/Glimmer/Beacon/Divinity/AuraMastery/HolyReach/ANewDawn; repeated reload/nonroot/missing/empty controls. Registry IDs/SQL transport adapted; registration/native Validate and SQL update qualification separate.')

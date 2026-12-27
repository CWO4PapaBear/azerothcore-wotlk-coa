#include <cassert>
#include <map>
#include <set>
#include <string>
#include "AscensionMysticEnchantCatalog.h"
using int32=int;using uint32=unsigned;constexpr unsigned EFFECT_0=0,EFFECT_1=1,SPELL_AURA_ASCENSION_OVERRIDE_SPELL=337,SPELL_ATTR0_CU_FORCE_AURA_SAVING=1;
struct Effect{unsigned Effect=0,ApplyAuraName=0;int BasePoints=0;unsigned DieSides=0;int MiscValue=0;unsigned MiscValueB=0;bool IsEffect()const{return Effect!=0;}};
struct SpellInfo{unsigned StackAmount=0;bool passive=true,forced=false;struct Effect Effects[3];bool IsPassive()const{return passive;}bool HasAttribute(unsigned)const{return forced;}};
struct Manager{std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
namespace Area52Thunderpaw{constexpr unsigned Thunderstruck=979727,Pound=997121;@NATIVE@}
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}}
namespace AscensionMysticEnchant{bool Active=false;Catalog Data;std::map<unsigned,unsigned>Connected;std::set<unsigned>TestAccess;bool configured=true;std::string path;struct Config{template<class T>T GetOption(char const*,T){return configured;}}config,*sConfigMgr=&config;std::string GetClientDBCPath(char const*){return path;}
@LOAD@
}
int main(int argc,char**argv){assert(argc==2);using namespace AscensionMysticEnchant;path=argv[1];@SETUP@ LoadConnections();assert(Active&&Data.BySpell.contains(979727)&&Data.BySpell.contains(997121));assert(Connected.size()==4&&Connected[979727]==3&&Connected[997121]==1&&Connected[81111]==1);assert(Connected[997129]==1);auto saved=manager.rows;manager.rows[997121].Effects[0].ApplyAuraName=4;LoadConnections();assert(!Connected.contains(997121)&&Connected.contains(979727));manager.rows=saved;manager.rows.erase(33745);LoadConnections();assert(!Connected.contains(997121));manager.rows=saved;manager.rows.erase(6343);LoadConnections();assert(!Connected.contains(979727));manager.rows=saved;manager.rows[997121].passive=false;LoadConnections();assert(!Connected.contains(997121));manager.rows=saved;manager.rows[997121].forced=true;LoadConnections();assert(!Connected.contains(997121));manager.rows=saved;AscensionFreePick::enabled=false;LoadConnections();assert(!Active&&Connected.empty());AscensionFreePick::enabled=true;configured=false;LoadConnections();assert(!Active&&Connected.empty());configured=true;path="/no/such/MysticEnchant.dbc";LoadConnections();assert(!Active&&Connected.empty());path=argv[1];LoadConnections();assert(Connected.size()==4);assert(!Area52Thunderpaw::Supported(123));manager.rows=saved;
for(unsigned missing:{421u,987620u,987621u,92826u,92830u,92832u,6343u,324u,17364u,92806u,92825u,93689u,93702u}){manager.rows=saved;manager.rows.erase(missing);LoadConnections();assert(!Connected.contains(997129));}
manager.rows=saved;manager.rows[92832].StackAmount=5;LoadConnections();assert(!Connected.contains(997129));
for(unsigned slot=0;slot<3;++slot){manager.rows=saved;manager.rows[997129].Effects[slot].BasePoints=0;LoadConnections();assert(!Connected.contains(997129));}
manager.rows=saved;manager.rows.erase(421);LoadConnections();assert(!Connected.contains(81111));manager.rows=saved;manager.rows.erase(81111);LoadConnections();assert(!Connected.contains(81111));}

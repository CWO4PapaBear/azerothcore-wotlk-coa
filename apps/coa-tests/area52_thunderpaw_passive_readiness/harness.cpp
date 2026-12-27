#include <cassert>
#include <algorithm>
#include <array>
#include "AscensionMysticSpellGrants.h"
#include <map>
#include <set>
#include <string>
#include "AscensionMysticEnchantCatalog.h"
using int32=int;using uint32=unsigned;constexpr unsigned EFFECT_0=0,EFFECT_1=1,SPELL_AURA_ASCENSION_OVERRIDE_SPELL=337,SPELL_ATTR0_CU_FORCE_AURA_SAVING=1;
struct Effect{unsigned Effect=0,ApplyAuraName=0;int BasePoints=0;unsigned DieSides=0;int MiscValue=0;unsigned MiscValueB=0;unsigned TriggerSpell=0;bool IsEffect()const{return Effect!=0;}};
struct SpellInfo{unsigned StackAmount=1;bool passive=true,forced=false;std::array<struct Effect,3> Effects;bool IsPassive()const{return passive;}bool HasAttribute(unsigned)const{return forced;}};
struct Manager{unsigned GetNextSpellInChain(unsigned)const{return 0;}void const*GetSpellProcEntry(unsigned)const{return nullptr;}std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
@TABLES@
namespace Area52Thunderpaw{constexpr unsigned Thunderstruck=979727,Pound=997121;@NATIVE@}
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}}
namespace AscensionMysticEnchant{bool Active=false;Catalog Data;std::map<unsigned,unsigned>Connected;std::set<unsigned>TestAccess;bool configured=true;std::string path;struct Config{template<class T>T GetOption(char const*,T){return configured;}}config,*sConfigMgr=&config;std::string GetClientDBCPath(char const*){return path;}
@LOAD@
}
int main(int argc,char**argv){assert(argc==2);using namespace AscensionMysticEnchant;path=argv[1];@SETUP@ LoadConnections();assert(Active&&Data.BySpell.contains(979727)&&Data.BySpell.contains(997121));assert(Connected.size()==7&&Connected[979727]==3&&Connected[997121]==1&&Connected[81111]==1);assert(Connected[103030]==3&&Connected[912287]==3&&Connected[965561]==3&&Connected[933589]==3);auto handler107=AuraEffectHandler[107];AuraEffectHandler[107]=&AuraEffect::HandleNULL;LoadConnections();assert(!Connected.contains(103030)&&!Connected.contains(912287)&&!Connected.contains(965561)&&Connected.contains(933589));AuraEffectHandler[107]=handler107;auto handler174=AuraEffectHandler[174];AuraEffectHandler[174]=&AuraEffect::HandleUnused;LoadConnections();assert(!Connected.contains(933589));AuraEffectHandler[174]=handler174;LoadConnections();auto saved=manager.rows;manager.rows[997121].Effects[0].ApplyAuraName=4;LoadConnections();assert(!Connected.contains(997121)&&Connected.contains(979727));manager.rows=saved;manager.rows.erase(33745);LoadConnections();assert(!Connected.contains(997121));manager.rows=saved;manager.rows.erase(6343);LoadConnections();assert(!Connected.contains(979727));manager.rows=saved;manager.rows[997121].passive=false;LoadConnections();assert(!Connected.contains(997121));manager.rows=saved;manager.rows[997121].forced=true;LoadConnections();assert(!Connected.contains(997121));manager.rows=saved;AscensionFreePick::enabled=false;LoadConnections();assert(!Active&&Connected.empty());AscensionFreePick::enabled=true;configured=false;LoadConnections();assert(!Active&&Connected.empty());configured=true;path="/no/such/MysticEnchant.dbc";LoadConnections();assert(!Active&&Connected.empty());path=argv[1];LoadConnections();assert(Connected.size()==7);assert(!Area52Thunderpaw::Supported(123));manager.rows=saved;manager.rows.erase(421);LoadConnections();assert(!Connected.contains(81111));manager.rows=saved;manager.rows.erase(81111);LoadConnections();assert(!Connected.contains(81111));}

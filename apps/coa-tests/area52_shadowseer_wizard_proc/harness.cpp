#include "Area52WorldforgedCatalog.h"
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <random>
#include <set>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using namespace Area52Worldforged;
constexpr unsigned EFFECT_0=0;
@POWERS@
struct AuraEffect{};struct Aura{unsigned owner=1,stack=1;AuraEffect effect;unsigned GetCasterGUID(){return owner;}unsigned GetStackAmount(){return stack;}AuraEffect*GetEffect(unsigned){return &effect;}};
struct Application{Aura aura;Aura*GetBase(){return &aura;}};
struct SpellInfo{unsigned Id=0;struct Effect{unsigned TriggerSpell=0;};Effect Effects[3];};
struct Manager{std::map<unsigned,SpellInfo>spells;std::map<unsigned,unsigned>roots,next;unsigned GetFirstSpellInChain(unsigned id){auto i=roots.find(id);return i==roots.end()?id:i->second;}unsigned GetNextSpellInChain(unsigned id){auto i=next.find(id);return i==next.end()?0:i->second;}SpellInfo const*GetSpellInfo(unsigned id){auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
struct Player;struct Unit{Player*player=nullptr;Player*ToPlayer(){return player;}};
struct Player:Unit{bool realm=true,alive=true,owned=true,failCD=false,ready=true;unsigned level=80,baseMana=1001,maxMana=5000,mana=0,energyCalls=0;int requestedMana=0;std::multimap<unsigned,Application*>auras;std::map<unsigned,int>casts;std::map<unsigned,std::vector<unsigned>>origins;Player(){player=this;}bool IsAlive(){return alive;}bool HasAura(unsigned id){return casts.contains(id);}unsigned GetGUID(){return 1;}unsigned GetLevel(){return level;}auto const&GetAppliedAuras(){return auras;}Aura*GetAura(unsigned id,unsigned caster){auto i=auras.find(id);return i!=auras.end()&&i->second->aura.owner==caster?&i->second->aura:nullptr;}void CastSpell(Player*target,unsigned id,bool triggered){assert(target==this&&triggered&&id==780999);if (!failCD)casts[id]=1;}void CastCustomSpell(Player*target,unsigned id,int32*amount,void*,void*,bool triggered,void*,AuraEffect*source){assert(target==this&&id==781300&&triggered&&source);casts[id]=*amount;}void EnergizeBySpell(Player*target,unsigned spell,int32 amount,Powers power){assert(target==this&&spell==781301&&power==POWER_MANA&&amount>=0);requestedMana=amount;++energyCalls;mana+=std::min(unsigned(amount),maxMana-mana);}unsigned GetCreateMana(){return baseMana;}bool MatchesSpellInteraction(unsigned id,unsigned root){return manager.GetFirstSpellInChain(id)==manager.GetFirstSpellInChain(root);}std::vector<unsigned>GetSpellInteractionOrigins(unsigned id){auto i=origins.find(id);return i==origins.end()?std::vector<unsigned>{}:i->second;}};
bool Applies(Player*p){return p&&p->realm;}
namespace AscensionMysticEnchant{bool GrantsActive(Player*p,unsigned){return p->owned&&p->ready;}}
bool WorldforgedRegistered=true,rollResult=true;unsigned rollChance=0,rollCalls=0;
bool roll_chance_i(unsigned chance){rollChance=chance;++rollCalls;return rollResult;}
struct RandomEngine{static std::mt19937&Instance(){static std::mt19937 random(1);return random;}};
constexpr std::array<unsigned,11>WorldforgedBuffs={781000,781300,781600,781900,782200,782201,782500,782501,782800,783100,783101};
@FUNCTIONS@
int main(){@SETUP@ auto const*entry=Find(781504);assert(entry&&entry->companion==781505&&entry->chance==50&&entry->family==Family::Wizard&&entry->event==EventKind::Damage&&entry->roots[0]==686);
 for (unsigned copies=1;copies<=3;++copies)for (unsigned level=1;level<=80;++level){Player p;p.level=level;Unit target;Application aura;aura.aura.stack=copies;p.auras.emplace(781504,&aura);auto*spell=manager.GetSpellInfo(686);rollResult=false;rollCalls=0;Damage(&p,&target,spell,100,1000,1000,false,false);assert(p.casts.empty()&&rollChance==50&&rollCalls==1&&p.energyCalls==0);rollResult=true;Damage(&p,&target,spell,100,1000,1000,false,false);assert(p.casts.at(781300)==int(level*copies*2/5)&&p.HasAura(780999));assert(p.requestedMana==int(std::uint64_t(1001)*copies*4/100)&&p.mana==unsigned(p.requestedMana));unsigned before=rollCalls;Damage(&p,&target,spell,200,1000,1000,false,false);assert(rollCalls==before&&p.energyCalls==1);}
 for (unsigned id:{@BOLTS@}){Player p;Unit target;Application aura;p.auras.emplace(781504,&aura);Damage(&p,&target,manager.GetSpellInfo(id),100,1000,1000,false,false);assert(p.HasAura(780999)&&p.casts.contains(781300));}
 manager.spells[900001].Id=900001;
 for (bool periodic:{false,true}){Player p;Unit target;Application aura;p.auras.emplace(781504,&aura);p.origins[900001]={686};p.mana=p.maxMana-1;Damage(&p,&target,manager.GetSpellInfo(900001),100,1000,1000,periodic,true);assert(p.HasAura(780999)&&p.mana==p.maxMana&&p.requestedMana==40);}
 for (unsigned invalid=0;invalid<15;++invalid){Player p;Unit target,pet;Unit*victim=&target;Unit*attacker=&p;Application aura;p.auras.emplace(781504,&aura);auto*spell=manager.GetSpellInfo(686);unsigned damage=100,hp=1000;WorldforgedRegistered=true;if (invalid==0)p.realm=false;if (invalid==1)p.alive=false;if (invalid==2)p.owned=false;if (invalid==3)aura.aura.owner=2;if (invalid==4)aura.aura.stack=0;if (invalid==5)damage=0;if (invalid==6)hp=0;if (invalid==7)WorldforgedRegistered=false;if (invalid==8)victim=&p;if (invalid==9)victim=nullptr;if (invalid==10)spell=nullptr;if (invalid==11)spell=manager.GetSpellInfo(8092);if (invalid==12)p.auras.clear();if (invalid==13)attacker=nullptr;if (invalid==14)attacker=&pet;Damage(attacker,victim,spell,damage,hp,1000,false,false);assert(p.casts.empty()&&p.energyCalls==0);}WorldforgedRegistered=true;
 {Player p;p.ready=false;Unit target;Application aura;p.auras.emplace(781504,&aura);Damage(&p,&target,manager.GetSpellInfo(686),100,1000,1000,false,false);assert(p.casts.empty());p.ready=true;p.failCD=true;Damage(&p,&target,manager.GetSpellInfo(686),100,1000,1000,false,false);assert(p.casts.empty()&&p.energyCalls==0);p.failCD=false;Damage(&p,&target,manager.GetSpellInfo(686),100,1000,1000,false,false);assert(p.HasAura(780999));}
 {Player p;Unit target;Application first,duplicate;p.auras.emplace(781504,&first);p.auras.emplace(781504,&duplicate);rollResult=false;rollCalls=0;Damage(&p,&target,manager.GetSpellInfo(686),100,1000,1000,false,false);assert(rollCalls==1&&p.casts.empty());rollResult=true;p.casts[780999]=1;Damage(&p,&target,manager.GetSpellInfo(686),100,1000,1000,false,false);assert(p.casts.size()==1&&p.energyCalls==0);}
 manager.spells[999010]={999010,{{999011},{0},{0}}};manager.spells[999011]={999011,{{999010},{0},{0}}};std::set<unsigned>visited;assert(!WorldforgedTriggerMatches(686,999010,visited));
 for (unsigned i=0;i<130;++i){manager.spells[991000+i]={991000+i,{{i==129?686u:991001+i},{0},{0}}};}
 visited.clear();assert(!WorldforgedTriggerMatches(686,991000,visited));assert(visited.size()==129);
}

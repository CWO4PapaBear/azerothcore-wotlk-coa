#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=std::uint32_t;
constexpr unsigned SPELL_CAST_OK=0,SPELL_FAILED_BAD_TARGETS=12,ARENA_TYPE_2v2=2,ARENA_TYPE_3v3=3;
struct Unit;struct Battleground{bool arena=true;unsigned type=2;bool isArena()const{return arena;}unsigned GetArenaType()const{return type;}};
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id==988?527:id;}}manager,*sSpellMgr=&manager;
struct Unit{bool player=true,area=true,spirit=false,friendly=true;Battleground*bg=nullptr;std::map<unsigned,std::vector<unsigned>>origins;Unit*ToPlayer(){return player?this:nullptr;}bool HasAura(unsigned id)const{assert(id==84867);return spirit;}bool IsFriendlyTo(Unit*target)const{return target->friendly;}Battleground const*GetBattleground(){return bg;}std::vector<unsigned>GetSpellInteractionOrigins(unsigned id)const{auto it=origins.find(id);return it==origins.end()?std::vector<unsigned>{}:it->second;}bool MatchesSpellInteraction(unsigned,unsigned)const;};using Player=Unit;
@MATCH@
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}}
struct Spell{Unit*m_caster;struct Targets{Unit*target;Unit*GetUnitTarget(){return target;}}m_targets;struct Info{unsigned Id;}info;Info const*m_spellInfo=&info;unsigned Check(){auto traceStanceCast=[](unsigned result,unsigned){return result;};@GATE@
return SPELL_CAST_OK;}};
int main(){Unit caster,target;Battleground bg;caster.bg=&bg;Spell spell{&caster,{&target},{527}};for(unsigned id:{527u,988u,4987u,998700u,172u})for(bool area:{false,true})for(bool spirit:{false,true})for(bool arena:{false,true})for(unsigned type:{0u,2u,3u,5u})for(bool friendly:{false,true})for(bool self:{false,true}){spell.info.Id=id;caster.origins[998700]={4987};caster.area=area;caster.spirit=spirit;bg.arena=arena;bg.type=type;target.friendly=friendly;caster.friendly=friendly;spell.m_targets.target=self?&caster:&target;bool reject=(id!=172)&&area&&!spirit&&arena&&(type==2||type==3)&&friendly&&!self;assert(spell.Check()==(reject?SPELL_FAILED_BAD_TARGETS:SPELL_CAST_OK));}caster={};caster.bg=&bg;bg={};spell.info.Id=4987;spell.m_targets.target=nullptr;assert(spell.Check()==0);spell.m_targets.target=&target;target.friendly=true;caster.player=false;assert(spell.Check()==0);caster.player=true;caster.bg=nullptr;assert(spell.Check()==0);}

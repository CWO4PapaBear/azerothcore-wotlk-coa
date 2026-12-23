#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;using SpellEffIndex=unsigned;
constexpr unsigned EFFECT_0=0;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1,SPELL_EFFECT_ASCENSION_SPREAD_AURA_2=170,TRIGGERED_FULL_MASK=1;
struct Player;
struct SpellEffectInfo {unsigned Effect=0;int MiscValue=0,MiscValueB=0;unsigned TriggerSpell=0;float radius=10;float CalcRadius(Player*)const{return radius;}};
struct SpellInfo {unsigned Id=0,MaxAffectedTargets=5,StackAmount=1;bool dead=false;std::array<SpellEffectInfo,3> Effects;SpellInfo* first=nullptr;SpellInfo* next=nullptr;bool IsAllowingDeadTarget()const{return dead;}SpellInfo const* GetFirstRankSpell()const{return first?first:this;}SpellInfo const* GetNextRankSpell()const{return next;}};
struct AuraEffect {};
struct Aura {unsigned stacks=0;SpellInfo info;AuraEffect effect;unsigned GetStackAmount(){return stacks;}SpellInfo const* GetSpellInfo(){return &info;}AuraEffect const* GetEffect(unsigned){return &effect;}};
struct Unit {bool alive=true,hostile=true,los=true;float x=0;virtual Player* ToPlayer(){return nullptr;}bool IsAlive()const{return alive;}bool IsWithinLOSInMap(Unit* other)const{return los&&other->los;}};
struct Player:Unit {bool world=true;Aura dusk;std::vector<bool> tags;Aura* GetAura(unsigned id,unsigned){return id==414497&&dusk.stacks?&dusk:nullptr;}std::set<unsigned> known;std::vector<std::pair<Unit*,unsigned>> casts;Player* ToPlayer()override{return this;}bool IsInWorld(){return world;}bool HasSpell(unsigned id){return known.contains(id);}bool IsValidAttackTarget(Unit* target,SpellInfo const* info=nullptr){return target->hostile&&(target->alive||(info&&info->dead));}unsigned GetGUID(){return 7;}void CastSpell(Unit* target,SpellInfo const* payload,unsigned mask,void*,AuraEffect const* tag,unsigned guid){assert(mask==1&&guid==7);casts.emplace_back(target,payload->Id);tags.push_back(tag!=nullptr);}};
namespace AscensionFreePick {bool Applies(Player const* p){return p!=nullptr;}}
struct Manager {std::map<unsigned,SpellInfo> info;SpellInfo const* GetSpellInfo(unsigned id){auto it=info.find(id);return it==info.end()?nullptr:&it->second;}}manager;auto* sSpellMgr=&manager;
std::vector<Unit*> grid;
namespace Acore {
struct AnyUnfriendlyUnitInObjectRangeCheck {Unit* center;Player* caster;float radius;AnyUnfriendlyUnitInObjectRangeCheck(Unit* a,Player* b,float r):center(a),caster(b),radius(r){}bool operator()(Unit* p){return p->hostile&&std::abs(p->x-center->x)<=radius;}};
template<class Check>struct UnitListSearcher {std::list<Unit*>& out;Check& check;UnitListSearcher(Unit*,std::list<Unit*>& a,Check& b):out(a),check(b){}};
namespace Containers {template<class T>void RandomResize(std::list<T>& targets,unsigned size){while(targets.size()>size)targets.pop_back();}}
}
namespace Cell {template<class Search>void VisitObjects(Unit*,Search& search,float){for(Unit* p:grid)if(search.check(p))search.out.push_back(p);}}
struct Spell {unsigned effectHandleMode=1;Unit* unitTarget=nullptr;SpellInfo const* m_spellInfo=nullptr;Unit* original=nullptr;std::map<unsigned,unsigned> values;Unit* GetOriginalCaster(){return original;}unsigned GetScriptValue(unsigned id){return values[id];}void SetScriptValue(unsigned id,unsigned value){values[id]=value;}void EffectAscensionSpellFanout(SpellEffIndex);};
@NATIVE@
int main()
{
 @SETUP@
 for(unsigned id:{17877u,18867u,172u,6222u,1117877u,997103u,1100172u})manager.info[id].Id=id;
 manager.info[17877].next=&manager.info[18867];manager.info[18867].first=&manager.info[17877];manager.info[172].next=&manager.info[6222];manager.info[6222].first=&manager.info[172];
 Player caster;caster.known={17877,18867,172,6222};Unit primary;std::array<Unit,9> neighbors;grid={&primary};for(auto& unit:neighbors)grid.push_back(&unit);
 caster.dusk.info.StackAmount=5;
 for(unsigned stacks:{4u,5u})
 {
  caster.dusk.stacks=stacks;caster.casts.clear();caster.tags.clear();
  auto& info=manager.info[414495];Spell spell;spell.original=&caster;spell.unitTarget=&primary;spell.m_spellInfo=&info;spell.EffectAscensionSpellFanout(0);
  assert(caster.casts.size()==4&&caster.tags.size()==4);
  for(bool tag:caster.tags)assert(tag==(stacks==5));
 }
 caster.dusk.stacks=0;
 for(unsigned helper:{414495u,414499u})
 {
  auto& info=manager.info[helper];info.dead=true;Spell spell;spell.original=&caster;spell.unitTarget=&primary;spell.m_spellInfo=&info;caster.casts.clear();spell.EffectAscensionSpellFanout(0);
  assert(caster.casts.size()==(helper==414495?4u:5u));for(auto [target,id]:caster.casts){assert(id==(helper==414495?18867u:6222u));assert(helper==414499||target!=&primary);}auto count=caster.casts.size();spell.EffectAscensionSpellFanout(0);assert(caster.casts.size()==count);
  spell.values.clear();caster.casts.clear();primary.alive=false;spell.EffectAscensionSpellFanout(0);assert(caster.casts.size()==4);for(auto [target,id]:caster.casts)assert(target!=&primary);spell.values.clear();caster.casts.clear();info.dead=false;spell.EffectAscensionSpellFanout(0);assert(caster.casts.empty());info.dead=true;primary.alive=true;
  grid={&primary,&neighbors[0],&neighbors[1],&neighbors[2],&neighbors[3],&neighbors[4]};neighbors[0].alive=false;neighbors[1].hostile=false;neighbors[2].los=false;neighbors[3].x=11;spell.values.clear();caster.casts.clear();spell.EffectAscensionSpellFanout(0);assert(caster.casts.size()==(helper==414495?1u:2u));assert(caster.casts.back().first==&neighbors[4]);
  spell.values.clear();caster.casts.clear();caster.los=false;spell.EffectAscensionSpellFanout(0);assert(caster.casts.size()==(helper==414495?0u:1u));caster.los=true;
  spell.values.clear();caster.casts.clear();caster.known.clear();spell.EffectAscensionSpellFanout(0);assert(caster.casts.empty());caster.known={17877,172};spell.values.clear();spell.EffectAscensionSpellFanout(0);for(auto [target,id]:caster.casts)assert(id==(helper==414495?17877u:172u));caster.known={17877,18867,172,6222};
  spell.values.clear();caster.casts.clear();auto saved=info.Effects;info.Effects[0].MiscValueB=1;spell.EffectAscensionSpellFanout(0);assert(caster.casts.empty());info.Effects=saved;spell.values.clear();spell.original=nullptr;spell.EffectAscensionSpellFanout(0);assert(caster.casts.empty());spell.original=&caster;caster.world=false;spell.EffectAscensionSpellFanout(0);assert(caster.casts.empty());caster.world=true;
  spell.values.clear();spell.EffectAscensionSpellFanout(1);assert(caster.casts.empty());spell.effectHandleMode=0;spell.EffectAscensionSpellFanout(0);assert(caster.casts.empty());
  for(auto& unit:neighbors) { unit=Unit{}; }
  grid={&primary};
  for(auto& unit:neighbors) { grid.push_back(&unit); }
 }
}

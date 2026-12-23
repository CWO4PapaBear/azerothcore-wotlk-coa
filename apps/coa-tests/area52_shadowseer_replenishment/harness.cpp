#include <algorithm>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <list>
#include <vector>
using uint8=std::uint8_t;using int32=std::int32_t;using Powers=unsigned;
constexpr unsigned POWER_MANA=0,EFFECT_ALL=32,EFFECT_0=0,TARGET_UNIT_CASTER_AREA_RAID=56,SPELL_AURA_PERIODIC_ENERGIZE=24;
bool helper=true;
struct Unit;using Player=Unit;struct WorldObject{virtual~WorldObject()=default;virtual Unit const*ToUnit()const{return nullptr;}};
struct Unit:WorldObject{unsigned power=0,mana=0,max=1000;bool player=true,arena=false;Unit*ToPlayer(){return player?this:nullptr;}Unit const*ToUnit()const{return this;}unsigned getPowerType()const{return power;}unsigned GetPower(unsigned)const{return mana;}unsigned GetMaxPower(unsigned)const{return max;}bool InArena()const{return arena;}};
@PREDICATES@
struct SpellInfo{unsigned Id=57669;};struct AuraEffect{};
struct HookRecord{unsigned effect=0,type=0;};struct Hook{std::vector<HookRecord>records;void operator+=(HookRecord record){records.push_back(record);}};
#define PrepareSpellScript(...) public:
#define PrepareAuraScript(...) public:
#define SpellObjectAreaTargetSelectFn(method,effect,target) HookRecord{effect,target}
#define AuraEffectCalcAmountFn(method,effect,type) HookRecord{effect,type}
struct SpellScript{virtual~SpellScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*caster=nullptr;Hook OnObjectAreaTargetSelect;Unit*GetCaster(){return caster;}bool ValidateSpellInfo(std::initializer_list<unsigned>ids){return helper&&ids.size()==2;}};
struct AuraScript{virtual~AuraScript()=default;virtual bool Load(){return true;}virtual void Register(){}Unit*owner=nullptr;SpellInfo info;Hook DoEffectCalcAmount;Unit*GetUnitOwner(){return owner;}SpellInfo const*GetSpellInfo(){return &info;}};
@CLASSES@
int main(){Unit owner;spell_gen_replenishment spell;spell.caster=&owner;assert(spell.Validate(nullptr));helper=false;assert(!spell.Validate(nullptr));helper=true;spell.Register();assert(spell.OnObjectAreaTargetSelect.records.size()==1&&spell.OnObjectAreaTargetSelect.records[0].effect==32&&spell.OnObjectAreaTargetSelect.records[0].type==56);std::vector<Unit>units(16);std::list<WorldObject*>targets;for(unsigned i=0;i<16;++i){units[i].mana=i*50;units[i].max=1000;targets.push_front(&units[i]);}units[15].power=1;spell.RemoveInvalidTargets(targets);assert(targets.size()==10);unsigned i=0;for(auto*target:targets){assert(target==&units[i]);++i;}targets={&units[1],&units[15],&units[3]};spell.RemoveInvalidTargets(targets);assert(targets.size()==2&&targets.front()==&units[1]);owner.arena=true;spell.RemoveInvalidTargets(targets);assert(targets.size()==1&&targets.front()==&owner);owner.player=false;targets={&units[1],&units[15]};spell.RemoveInvalidTargets(targets);assert(targets.size()==1&&targets.front()==&units[1]);owner.player=true;owner.arena=false;
spell_gen_replenishment_aura aura;aura.owner=&owner;aura.Register();assert(aura.DoEffectCalcAmount.records.size()==1&&aura.DoEffectCalcAmount.records[0].effect==0&&aura.DoEffectCalcAmount.records[0].type==24);for(unsigned id:{57669u,61782u})for(unsigned max:{0u,1u,499u,500u,1000u,100000u})for(unsigned current:{0u,1u,100u}){owner.max=max;owner.mana=std::min(current,max);aura.info.Id=id;assert(aura.Load()==(max>0));int amount=-1;bool recalc=true;aura.CalculateAmount(nullptr,amount,recalc);assert(amount==int(max*(id==57669?.002f:.0025f))&&recalc);}owner.max=1000;owner.mana=0;assert(aura.Load());int amount=0;bool recalc=true;aura.info.Id=57669;aura.CalculateAmount(nullptr,amount,recalc);assert(amount==2);owner.max=10000;aura.CalculateAmount(nullptr,amount,recalc);assert(amount==20);aura.info.Id=1;amount=17;aura.CalculateAmount(nullptr,amount,recalc);assert(amount==17);}

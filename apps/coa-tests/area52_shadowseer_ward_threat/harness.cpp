#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using ObjectGuid=unsigned;using SpellEffIndex=unsigned;
constexpr unsigned SPELL_AURA_SCHOOL_ABSORB=69,AURA_REMOVE_BY_ENEMY_SPELL=1,SPELL_EFFECT_HANDLE_HIT_TARGET=1;
template<class T>T RoundToInterval(T n,T low,T high){return std::clamp(n,low,high);}template<class T,class U>T& AddPct(T& n,U pct){n+=n*pct/100;return n;}
struct Unit;struct AuraEffect;struct AuraApplication{};
struct SpellInfo {unsigned Id=6229;unsigned GetSchoolMask()const{return 32;}};
struct DamageInfo {unsigned amount=0,absorb=0;unsigned GetDamage(){return amount;}unsigned GetAbsorb(){return absorb;}void AbsorbDamage(unsigned n){assert(n<=amount);amount-=n;absorb+=n;}};
struct Aura {AuraApplication app;bool active=true;AuraApplication const* GetApplicationOfTarget(unsigned){return active?&app:nullptr;}void CallScriptEffectAbsorbHandlers(AuraEffect*,AuraApplication const*,DamageInfo&,uint32&,bool&){}void CallScriptEffectAfterAbsorbHandlers(AuraEffect*,AuraApplication const*,DamageInfo&,uint32&){}void Remove(unsigned mode){assert(mode==1);active=false;}};
struct AuraEffect {Aura aura;int amount=0;unsigned id=6229,school=32;Aura* GetBase(){return &aura;}int GetMiscValue(){return school;}int GetAmount(){return amount;}void SetAmount(int n){amount=n;}unsigned GetCasterGUID(){return 7;}unsigned GetId(){return id;}};
struct ThreatManager;struct ThreatReference {float _baseAmount=0;ThreatManager& _mgr;unsigned increases=0,decreases=0;void HeapNotifyIncreased(){++increases;}void HeapNotifyDecreased(){++decreases;}void ScaleThreat(float);};
struct ThreatManager {bool _needClientUpdate=false;std::map<unsigned,ThreatReference*> _myThreatListEntries;void ScaleThreat(Unit*,float);@MODIFY@};
struct Unit {unsigned guid=7;float sp=0;std::vector<AuraEffect*> absorbs;ThreatManager threat;unsigned GetGUID()const{return guid;}float SpellBaseDamageBonusDone(unsigned mask){assert(mask==32);return sp;}float CalculateLevelPenalty(SpellInfo const*){return 1;}auto const& GetAuraEffectsByType(unsigned){return absorbs;}ThreatManager& GetThreatMgr(){return threat;}};
namespace Acore {struct AbsorbAuraOrderPred {bool operator()(AuraEffect* a,AuraEffect* b){return a->id<b->id;}};}
unsigned notifications=0,lastId=0,lastCaster=0;void NotifyCombatLogAbsorb(Unit*,ObjectGuid caster,unsigned id,Unit*,SpellInfo const*,unsigned after,unsigned before){assert(after>=before);++notifications;lastId=id;lastCaster=caster;}
struct Ward {Unit* caster=nullptr;SpellInfo info;Unit* GetCaster(){return caster;}SpellInfo const* GetSpellInfo(){return &info;}@WARD@};
using AuraEffectList=std::vector<AuraEffect*>;
void Absorb(Unit* victim,Unit* attacker,SpellInfo const* spellInfo,unsigned schoolMask,DamageInfo& dmgInfo,float auraAbsorbMod=0){@ABSORB@}
struct Spell {unsigned effectHandleMode=1;Unit* unitTarget=nullptr;Unit* m_caster=nullptr;int damage=-50;void EffectModifyThreatPercent(SpellEffIndex);};
@THREAT@
void RunAbsorb(unsigned id,int capacity)
{
 for(unsigned school:{1u,4u,8u,16u,32u,36u,64u})for(unsigned damage:{0u,1u,unsigned(capacity),unsigned(capacity+1)})
 {
  Unit owner,attacker;AuraEffect shield;shield.id=id;shield.amount=capacity;owner.absorbs={&shield};SpellInfo info;DamageInfo hit{damage,0};notifications=0;Absorb(&owner,&attacker,&info,school,hit);unsigned expected=school&32?std::min(damage,unsigned(capacity)):0;assert(hit.absorb==expected&&hit.amount==damage-expected&&shield.amount==capacity-int(expected));assert(shield.aura.active==(expected<unsigned(capacity)));assert(notifications==unsigned(bool(damage&&(school&32))));if(notifications)assert(lastId==id&&lastCaster==7);
 }
 Unit owner,attacker;AuraEffect shield;shield.amount=capacity;shield.aura.active=false;owner.absorbs={&shield};SpellInfo info;DamageInfo hit{100,0};Absorb(&owner,&attacker,&info,32,hit);assert(!hit.absorb&&hit.amount==100);
}
int main()
{
 @CASES@
 Unit caster,other,enemy;other.guid=8;ThreatReference own{1000,enemy.threat},theirs{500,enemy.threat};enemy.threat._myThreatListEntries={{7,&own},{8,&theirs}};Spell spell;spell.m_caster=&caster;spell.unitTarget=&enemy;spell.EffectModifyThreatPercent(0);assert(own._baseAmount==500&&theirs._baseAmount==500&&own.decreases==1&&enemy.threat._needClientUpdate);spell.EffectModifyThreatPercent(0);assert(own._baseAmount==250);spell.effectHandleMode=0;spell.EffectModifyThreatPercent(0);assert(own._baseAmount==250);spell.effectHandleMode=1;spell.unitTarget=nullptr;spell.EffectModifyThreatPercent(0);spell.unitTarget=&enemy;Unit missing;missing.guid=9;spell.m_caster=&missing;spell.EffectModifyThreatPercent(0);assert(own._baseAmount==250&&theirs._baseAmount==500);spell.m_caster=&caster;spell.damage=0;spell.EffectModifyThreatPercent(0);assert(own._baseAmount==250);
}

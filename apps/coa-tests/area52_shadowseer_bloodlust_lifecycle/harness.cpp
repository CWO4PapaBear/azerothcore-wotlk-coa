#include <algorithm>
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;struct SpellInfo{};struct AuraEffect{};

namespace BloodlustFixture {
namespace Area52MysticRealm{bool enabled=false;bool UsesFreePickEngine(){return enabled;}}
using SpellInfo=::SpellInfo;
constexpr uint32 SPELL_SHAMAN_SATED=@SATED@,SPELL_SHAMAN_EXHAUSTION=@EXHAUSTION@,EFFECT_ALL=@ALL@,EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,TARGET_UNIT_CASTER_AREA_RAID=@TARGET@;
struct ObjectGuid{uint32 value=0;static ObjectGuid const Empty;};ObjectGuid const ObjectGuid::Empty{};
struct Unit;struct TimedAura;
namespace Area52Steward{bool PausesAlignedDuration(TimedAura const*);}
struct TimerInfo{int ManaPerSecond=0,ManaPerSecondPerLevel=0,PowerType=0;};TimerInfo timerInfo;
struct TimedAura{int32 m_duration=0,m_timeCla=0;bool paused=false,removed=false;TimerInfo const*m_spellInfo=&timerInfo;TimedAura(int32 duration=0):m_duration(duration){}void Remove(){removed=true;}void Update(uint32,Unit*);};
namespace Area52Steward{bool PausesAlignedDuration(TimedAura const* aura){return aura->paused;}}
using Powers=int;constexpr int POWER_HEALTH=-2;
struct WorldObject{virtual~WorldObject()=default;virtual Unit const* ToUnit()const{return nullptr;}};
struct Unit:WorldObject{std::map<uint32,TimedAura>auras;std::vector<uint32>casts;Unit const*ToUnit()const override{return this;}bool HasAura(uint32 id,ObjectGuid)const{auto i=auras.find(id);return i!=auras.end()&&i->second.m_duration>0&&!i->second.removed;}void CastSpell(Unit*target,uint32 id,bool triggered){assert(target==this&&triggered&&(id==SPELL_SHAMAN_SATED||id==SPELL_SHAMAN_EXHAUSTION));casts.push_back(id);auras[id]=TimedAura(600000);}uint32 GetLevel()const{return 80;}int GetHealth()const{return 1000;}int GetPower(Powers)const{return 0;}void ModifyHealth(int){assert(false);}void ModifyPower(Powers,int){assert(false);}void Advance(uint32 diff){for(auto&[id,aura]:auras){(void)id;aura.Update(diff,this);}}};
@DURATION@
namespace Acore{@FILTER@}
struct HookRecord{uint32 effect,target,kind;};struct Hook{std::vector<HookRecord>records;void operator+=(HookRecord record){records.push_back(record);}};
std::set<uint32>valid={SPELL_SHAMAN_SATED,SPELL_SHAMAN_EXHAUSTION};
struct SpellScript{virtual~SpellScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*hit=nullptr;Hook OnObjectAreaTargetSelect,AfterHit;Unit*GetHitUnit(){return hit;}bool ValidateSpellInfo(std::initializer_list<uint32>ids){for(auto id:ids)if(!valid.contains(id))return false;return true;}};
using AuraEffectHandleModes=int;constexpr uint32 SPELL_AURA_MOD_CASTING_SPEED_NOT_STACK=65,AURA_EFFECT_HANDLE_REAL=1;
struct AuraScript{virtual~AuraScript()=default;virtual bool Load(){return true;}virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*target=nullptr;Hook AfterEffectRemove;Unit*GetTarget(){return target;}bool ValidateSpellInfo(std::initializer_list<uint32>ids){for(auto id:ids)if(!valid.contains(id))return false;return true;}};
#define PrepareAuraScript(...) public:
#define AuraEffectRemoveFn(method,effect,type,mode) HookRecord{effect,type,mode}
#define PrepareSpellScript(...) public:
#define SpellObjectAreaTargetSelectFn(method,effect,target) HookRecord{effect,target,0}
#define SpellHitFn(...) HookRecord{0,0,1}
@BLOODLUST@
@HEROISM@
@DELAYED@

void CheckDelayed(){
 Area52MysticRealm::enabled=true;
 aura_area52_bloodlust_sated ended;assert(ended.Load()&&ended.Validate(nullptr));valid.erase(SPELL_SHAMAN_SATED);assert(!ended.Validate(nullptr));valid.insert(SPELL_SHAMAN_SATED);ended.Register();assert(ended.AfterEffectRemove.records.size()==1&&ended.AfterEffectRemove.records[0].effect==0&&ended.AfterEffectRemove.records[0].target==65&&ended.AfterEffectRemove.records[0].kind==1);
 spell_sha_bloodlust lust;spell_sha_heroism hero;Unit player;lust.hit=&player;lust.ApplyDebuff();assert(player.casts.empty()&&!player.HasAura(SPELL_SHAMAN_SATED,{}));player.auras.emplace(2825,30000);
 Unit heroActive;heroActive.auras.emplace(32182,40000);Unit eligible;std::list<WorldObject*>targets={&player,&heroActive,&eligible};lust.RemoveInvalidTargets(targets);assert(targets==std::list<WorldObject*>{&eligible});targets={&player,&heroActive,&eligible};hero.RemoveInvalidTargets(targets);assert(targets==std::list<WorldObject*>{&eligible});
 ended.target=&player;player.Advance(29999);assert(player.auras.at(2825).m_duration==1&&player.casts.empty());player.Advance(1);assert(player.auras.at(2825).m_duration==0&&player.casts.empty());ended.ApplySated(nullptr,1);assert(player.casts==std::vector<uint32>{SPELL_SHAMAN_SATED}&&player.auras.at(SPELL_SHAMAN_SATED).m_duration==600000);ended.ApplySated(nullptr,1);assert(player.casts.size()==1);
 player.Advance(599999);targets={&player};lust.RemoveInvalidTargets(targets);assert(targets.empty()&&player.auras.at(SPELL_SHAMAN_SATED).m_duration==1);player.Advance(1);targets={&player};hero.RemoveInvalidTargets(targets);assert(targets.size()==1);
 for(int ending:{1,2,3,4,5}){Unit target;aura_area52_bloodlust_sated removed;assert(removed.Load());removed.target=&target;removed.ApplySated(nullptr,ending);removed.ApplySated(nullptr,ending);assert(target.casts==std::vector<uint32>{SPELL_SHAMAN_SATED}&&target.auras.at(SPELL_SHAMAN_SATED).m_duration==600000);}
 aura_area52_bloodlust_sated missing;missing.ApplySated(nullptr,1);Unit later;missing.target=&later;missing.ApplySated(nullptr,1);assert(later.casts.size()==1);
 Unit heroTarget;hero.hit=&heroTarget;hero.ApplyDebuff();assert(heroTarget.casts==std::vector<uint32>{SPELL_SHAMAN_EXHAUSTION});
 Area52MysticRealm::enabled=false;aura_area52_bloodlust_sated legacy;assert(!legacy.Load());Unit outside;lust.hit=&outside;lust.ApplyDebuff();assert(outside.casts==std::vector<uint32>{SPELL_SHAMAN_SATED});
}

void Check(){
 spell_sha_bloodlust lust;spell_sha_heroism hero;assert(lust.Validate(nullptr)&&hero.Validate(nullptr));valid.erase(SPELL_SHAMAN_EXHAUSTION);assert(!lust.Validate(nullptr)&&!hero.Validate(nullptr));valid.insert(SPELL_SHAMAN_EXHAUSTION);valid.erase(SPELL_SHAMAN_SATED);assert(!lust.Validate(nullptr)&&!hero.Validate(nullptr));valid.insert(SPELL_SHAMAN_SATED);
 lust.Register();hero.Register();assert(lust.OnObjectAreaTargetSelect.records.size()==1&&lust.OnObjectAreaTargetSelect.records[0].effect==EFFECT_ALL&&lust.OnObjectAreaTargetSelect.records[0].target==TARGET_UNIT_CASTER_AREA_RAID);assert(hero.OnObjectAreaTargetSelect.records.size()==3);for(uint32 i=0;i<3;++i)assert(hero.OnObjectAreaTargetSelect.records[i].effect==i&&hero.OnObjectAreaTargetSelect.records[i].target==TARGET_UNIT_CASTER_AREA_RAID);assert(lust.AfterHit.records.size()==1&&hero.AfterHit.records.size()==1);
 Unit healthy,sated,exhausted,both;sated.auras.emplace(SPELL_SHAMAN_SATED,600000);exhausted.auras.emplace(SPELL_SHAMAN_EXHAUSTION,600000);both.auras=sated.auras;both.auras.emplace(SPELL_SHAMAN_EXHAUSTION,600000);WorldObject nonunit;
 for(bool useHero:{false,true}){std::list<WorldObject*>targets={&healthy,&sated,&exhausted,&both,&nonunit};if(useHero)hero.RemoveInvalidTargets(targets);else lust.RemoveInvalidTargets(targets);assert(targets.size()==2&&targets.front()==&healthy&&targets.back()==&nonunit);}
 lust.hit=&healthy;lust.ApplyDebuff();assert(healthy.casts==std::vector<uint32>{SPELL_SHAMAN_SATED});assert(healthy.auras.at(SPELL_SHAMAN_SATED).m_duration==600000);lust.hit=nullptr;lust.ApplyDebuff();assert(healthy.casts.size()==1);
 healthy.auras.emplace(2825,30000);healthy.Advance(29999);assert(healthy.auras.at(2825).m_duration==1&&healthy.auras.at(SPELL_SHAMAN_SATED).m_duration==570001);healthy.Advance(1);assert(healthy.auras.at(2825).m_duration==0&&healthy.auras.at(SPELL_SHAMAN_SATED).m_duration==570000);
 std::list<WorldObject*>blocked={&healthy};lust.RemoveInvalidTargets(blocked);assert(blocked.empty());healthy.Advance(569999);blocked={&healthy};hero.RemoveInvalidTargets(blocked);assert(blocked.empty());healthy.Advance(1);blocked={&healthy};lust.RemoveInvalidTargets(blocked);assert(blocked.size()==1);healthy.Advance(1000);assert(healthy.auras.at(SPELL_SHAMAN_SATED).m_duration==0);
 Unit heroTarget;hero.hit=&heroTarget;hero.ApplyDebuff();assert(heroTarget.casts==std::vector<uint32>{SPELL_SHAMAN_EXHAUSTION});blocked={&heroTarget};lust.RemoveInvalidTargets(blocked);assert(blocked.empty());
 TimedAura paused(30000);paused.paused=true;paused.Update(1000,nullptr);assert(paused.m_duration==30000);
}
}

int main(){BloodlustFixture::Check();BloodlustFixture::CheckDelayed();}

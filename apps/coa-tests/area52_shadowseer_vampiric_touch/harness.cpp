#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr unsigned SPELL_PRIEST_VAMPIRIC_TOUCH_DISPEL=64085,SPELLFAMILY_PRIEST=6,EFFECT_0=0,EFFECT_1=1,SPELL_AURA_DUMMY=4;
bool enabled=true,helper=true;
namespace AscensionFreePick{bool Enabled(){return enabled;}}
struct Unit;struct AuraEffect;
struct SpellInfo{unsigned Id=34914,SpellFamilyName=6;std::array<unsigned,3>SpellFamilyFlags{8192,0,0};struct Effect{int value=103;int CalcValue(Unit*,int*,void*)const{return value;}};std::array<Effect,3>Effects;};
struct DamageInfo{unsigned amount=100;unsigned GetDamage()const{return amount;}};
struct Unit{unsigned guid=1,casts=0,lastSpell=0;int amount=0;Unit*recipient=nullptr;AuraEffect const*source=nullptr;unsigned GetGUID()const{return guid;}void CastSpell(Unit*target,unsigned id,bool triggered,void*,AuraEffect const*effect){assert(triggered);++casts;lastSpell=id;recipient=target;source=effect;}void CastCustomSpell(Unit*target,unsigned id,int*value,void*,void*,bool triggered,void*,AuraEffect const*effect){CastSpell(target,id,triggered,nullptr,effect);amount=*value;}};
struct AuraEffect{SpellInfo info;int base=103;int GetBaseAmount()const{return base;}SpellInfo const*GetSpellInfo()const{return &info;}};
struct ProcEventInfo{Unit*actor=nullptr,*target=nullptr;SpellInfo*spell=nullptr;DamageInfo*damage=nullptr;Unit*GetActor()const{return actor;}Unit*GetActionTarget()const{return target;}SpellInfo const*GetSpellInfo()const{return spell;}DamageInfo*GetDamageInfo()const{return damage;}};
struct DispelInfo{};
struct HookRecord{unsigned effect=0,type=0;};struct Hook{std::vector<HookRecord>records;void operator+=(HookRecord record){records.push_back(record);}};
#define PrepareAuraScript(...) public:
#define AuraDispelFn(...) HookRecord{0,0}
#define AuraCheckProcFn(...) HookRecord{0,0}
#define AuraEffectProcFn(method,effect,type) HookRecord{effect,type}
struct AuraScript{virtual~AuraScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*caster=nullptr,*owner=nullptr;unsigned casterGuid=1;AuraEffect*effect=nullptr;bool prevented=false;Hook AfterDispel,DoCheckProc,OnEffectProc;bool ValidateSpellInfo(std::initializer_list<unsigned>ids){return helper&&ids.size()==1&&*ids.begin()==64085;}Unit*GetCaster(){return caster;}Unit*GetOwner(){return owner;}Unit*GetUnitOwner(){return owner;}unsigned GetCasterGUID()const{return casterGuid;}AuraEffect const*GetEffect(unsigned i){return i==1?effect:nullptr;}void PreventDefaultAction(){prevented=true;}};
@CLASS@
void Run(unsigned id,int value){Unit owner,victim,foreign;victim.guid=2;foreign.guid=3;SpellInfo mind;DamageInfo damage;AuraEffect effect;effect.info.Id=id;effect.base=effect.info.Effects[1].value=value;spell_pri_vampiric_touch aura;aura.caster=&owner;aura.owner=&victim;aura.effect=&effect;assert(aura.Validate(nullptr));helper=false;assert(!aura.Validate(nullptr));helper=true;aura.Register();assert(aura.AfterDispel.records.size()==1&&aura.DoCheckProc.records.size()==1&&aura.OnEffectProc.records.size()==1&&aura.OnEffectProc.records[0].effect==0&&aura.OnEffectProc.records[0].type==4);ProcEventInfo event{&owner,&victim,&mind,&damage};assert(aura.CheckProc(event));aura.HandleProc(&effect,event);assert(aura.prevented&&owner.casts==1&&owner.lastSpell==57669&&owner.recipient==&owner&&owner.source==&effect);
event.actor=&foreign;assert(!aura.CheckProc(event));event.actor=nullptr;assert(!aura.CheckProc(event));event.actor=&owner;damage.amount=0;assert(!aura.CheckProc(event));damage.amount=100;event.damage=nullptr;assert(!aura.CheckProc(event));event.damage=&damage;event.target=&foreign;assert(!aura.CheckProc(event));event.target=nullptr;assert(!aura.CheckProc(event));event.target=&victim;event.spell=nullptr;assert(!aura.CheckProc(event));event.spell=&mind;mind.SpellFamilyName=5;assert(!aura.CheckProc(event));mind.SpellFamilyName=6;mind.SpellFamilyFlags[0]=0;assert(!aura.CheckProc(event));mind.SpellFamilyFlags[0]=8192;enabled=false;event.actor=&foreign;assert(aura.CheckProc(event));enabled=true;event.actor=&owner;
aura.HandleDispel(nullptr);assert(owner.casts==2&&owner.lastSpell==64085&&owner.recipient==&victim&&owner.amount==8*value&&owner.source==&effect);aura.caster=nullptr;aura.HandleDispel(nullptr);aura.caster=&owner;aura.owner=nullptr;aura.HandleDispel(nullptr);aura.owner=&victim;aura.effect=nullptr;aura.HandleDispel(nullptr);assert(owner.casts==2);}
int main(){@CASES@}

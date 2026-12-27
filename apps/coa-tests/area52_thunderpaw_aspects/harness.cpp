#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <string>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using Classes=unsigned;using AuraEffectHandleModes=unsigned;
constexpr unsigned MAX_CLASSES=11,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,AURA_EFFECT_HANDLE_SEND_FOR_CLIENT_MASK=4,SKILL_DEFENSE=1,CR_DEFENSE_SKILL=2,CR_DODGE=3,SPELL_AURA_MOD_DODGE_PERCENT=49,PLAYER_DODGE_PERCENTAGE=1,UNIT_FIELD_BYTES_1=2,UNIT_BYTES_1_OFFSET_VIS_FLAG=3,UNIT_STAND_FLAGS_UNTRACKABLE=1,EFFECT_0=0,SPELL_AURA_UNTRACKABLE=120,AURA_EFFECT_HANDLE_REAL=1;
constexpr unsigned SPELL_HUNTER_ASPECT_OF_THE_BEAST=13161,SPELL_HUNTER_ASPECT_OF_THE_BEAST_PET=61669;
unsigned GetLegacyClassForCustomClass(Classes value){return value;}
struct Config{bool limit=false;template<class T>T GetOption(std::string const&key,T){return key=="Stats.Limits.Enable"?T(limit):T(6);}}config,*sConfigMgr=&config;
struct Unit;using Player=Unit;using Pet=Unit;
struct Unit
{
    bool player=true,aspect=false,helper=false,other=false;
    unsigned flags=8,updates=0;float dodgeAura=0,result=0,m_realDodge=0;float m_diminishing_k[11]={1,1,1,1,1,1,1,1,1,1,1};
    Unit*pet=nullptr,*owner=nullptr;
    bool IsPlayer()const{return player;}
    Player*ToPlayer(){return player?this:nullptr;}
    Pet*GetPet(){return pet;}
    Unit*GetOwner(){return owner;}
    bool HasAura(unsigned id)const{assert(id==13161);return aspect;}
    void RemoveAurasDueToSpell(unsigned id){assert(id==61669);helper=false;}
    void CastSpell(Unit*target,unsigned id,bool triggered){assert(target==this&&id==61669&&triggered&&pet);pet->helper=true;}
    void UpdateDodgePercentage();
    void GetDodgeFromAgility(float&d,float&n){d=0;n=5;}
    unsigned GetSkillValue(unsigned id)const{assert(id==SKILL_DEFENSE);return 400;}
    unsigned GetMaxSkillValueForLevel()const{return 400;}
    float GetRatingBonusValue(unsigned)const{return 0;}
    float GetTotalAuraModifier(unsigned id)const{assert(id==49);return dodgeAura;}
    unsigned getClass()const{return 1;}
    void SetStatFloatValue(unsigned id,float value){assert(id==PLAYER_DODGE_PERCENTAGE);result=value;++updates;}
    void SetByteFlag(unsigned field,unsigned offset,unsigned value){assert(field==2&&offset==3);flags|=value;}
    void RemoveByteFlag(unsigned field,unsigned offset,unsigned value){assert(field==2&&offset==3);flags&=~value;}
    bool HasAuraType(unsigned id)const{assert(id==120);return other;}
};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect{unsigned GetAuraType()const{return 120;}void HandleAuraModDodgePercent(AuraApplication const*,uint8,bool)const;void HandleAuraUntrackable(AuraApplication const*,uint8,bool)const;};
@NATIVE@
struct Manager{unsigned GetSpellTwinFor(unsigned id,unsigned)const{return id;}unsigned GetSpellTwinSource(unsigned id)const{return id;}}manager,*sSpellMgr=&manager;
struct SpellInfo{};
struct Hook{std::string method;unsigned index,type,mode;};
struct Hooks{std::vector<Hook>values;void operator+=(Hook value){values.push_back(value);}};
struct AuraScript
{
    Unit*caster=nullptr,*unitOwner=nullptr;unsigned id=13161,m_scriptSpellId=13161;int duration=1;bool valid=true;
    Hooks AfterEffectApply,AfterEffectRemove;
    virtual~AuraScript()=default;virtual bool Load(){return true;}virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}
    Unit*GetCaster(){return caster;}Unit*GetUnitOwner(){return unitOwner;}unsigned GetId()const{return id;}
    void SetDuration(int value){duration=value;}
    bool ValidateSpellInfo(std::initializer_list<unsigned>ids){assert(ids.size()==1&&*ids.begin()==61669);return valid;}
};
#define PrepareAuraScript(name) public:
#define AuraEffectApplyFn(method,index,type,mode) Hook{#method,index,type,mode}
#define AuraEffectRemoveFn(method,index,type,mode) Hook{#method,index,type,mode}
@SCRIPT@
int main()
{
    AuraEffect effect;Unit unit;AuraApplication app{&unit};
    unit.dodgeAura=2;effect.HandleAuraModDodgePercent(&app,0,true);assert(unit.updates==0);
    effect.HandleAuraModDodgePercent(&app,1,true);assert(unit.result==7&&unit.m_realDodge==7);
    unit.dodgeAura=0;effect.HandleAuraModDodgePercent(&app,1,false);assert(unit.result==5);
    unit.player=false;effect.HandleAuraModDodgePercent(&app,1,true);assert(unit.updates==2);unit.player=true;
    unit.dodgeAura=2;config.limit=true;effect.HandleAuraModDodgePercent(&app,1,true);assert(unit.result==6&&unit.m_realDodge==7);config.limit=false;
    effect.HandleAuraUntrackable(&app,0,true);assert(unit.flags==8);
    effect.HandleAuraUntrackable(&app,4,true);assert(unit.flags==9);
    unit.other=true;effect.HandleAuraUntrackable(&app,4,false);assert(unit.flags==9);
    unit.other=false;effect.HandleAuraUntrackable(&app,4,false);assert(unit.flags==8);
    Unit owner,pet;owner.pet=&pet;pet.owner=&owner;owner.aspect=true;
    spell_hun_aspect_of_the_beast script;script.caster=&owner;script.unitOwner=&pet;
    assert(script.Load()&&script.Validate(nullptr));script.Register();assert(script.AfterEffectApply.values.size()==1&&script.AfterEffectRemove.values.size()==1);
    assert(script.AfterEffectApply.values[0].method=="spell_hun_aspect_of_the_beast::OnApply");
    script.OnApply(nullptr,1);assert(pet.helper);script.OnRemove(nullptr,1);assert(!pet.helper);
    owner.pet=nullptr;script.OnApply(nullptr,1);script.OnRemove(nullptr,1);owner.pet=&pet;
    script.OnPetApply(nullptr,1);assert(script.duration==1);owner.aspect=false;script.OnPetApply(nullptr,1);assert(script.duration==0);
    script.duration=1;pet.owner=nullptr;script.OnPetApply(nullptr,1);assert(script.duration==0);
    script.caster=nullptr;assert(!script.Load());script.OnApply(nullptr,1);script.OnRemove(nullptr,1);
    script.caster=&owner;owner.player=false;assert(!script.Load());script.OnApply(nullptr,1);script.OnRemove(nullptr,1);owner.player=true;
    script.valid=false;assert(!script.Validate(nullptr));
    spell_hun_aspect_of_the_beast helper;helper.m_scriptSpellId=61669;helper.Register();assert(helper.AfterEffectApply.values.size()==1&&helper.AfterEffectRemove.values.empty());
    assert(helper.AfterEffectApply.values[0].method=="spell_hun_aspect_of_the_beast::OnPetApply");
}

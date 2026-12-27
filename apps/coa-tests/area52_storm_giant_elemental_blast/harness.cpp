
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <set>
#include <vector>
using int32=std::int32_t;using uint32=std::uint32_t;using uint8=std::uint8_t;using SpellEffIndex=int;
constexpr int EFFECT_1=1,EFFECT_2=2,SPELL_EFFECT_TRIGGER_SPELL=64,TRIGGERED_FULL_MASK=255,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,UNIT_MOD_CAST_SPEED=0;
constexpr uint32 ELEMENTAL_LORD=@LORD@;
@BUFF_ENUM@
unsigned randomValue=0,randomCalls=0;
unsigned urand(unsigned low,unsigned high){assert(low==0&&high==1);++randomCalls;return randomValue;}
struct Unit {
    bool lord=false,instant=false;int strongest=0;
    float speed=1;
    std::vector<uint32> casts;
    bool HasAura(uint32 id)const{return lord && id==ELEMENTAL_LORD;}
    void CastSpell(Unit* target,uint32 id,int mode){assert(target==this&&mode==TRIGGERED_FULL_MASK);casts.push_back(id);}
    void SetInstantCast(bool value){instant=value;}
    template<class T>int GetHighestExclusiveSameEffectSpellGroupValue(T const*,unsigned){return strongest;}
    float GetFloatValue(int)const{return speed;}
    void SetFloatValue(int,float value){speed=value;}
    void ApplyCastTimePercentMod(float,bool);
};
template<class T>void ApplyPercentModFloatVar(T& value,float amount,bool apply){if (apply)value*=1+amount/100;else value/=1+amount/100;}
struct SpellInfo {};
#define PrepareSpellScript(...)
#define SpellHitFn(...) 1
#define SpellEffectFn(method,index,type) (1u<<index)
struct SpellScript {
    Unit* caster=nullptr;Unit* target=nullptr;int damage=0;
    int AfterHit=0;unsigned OnEffectHitTarget=0,prevented=0;
    std::set<uint32> helpers={954842,954843};
    virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}
    Unit* GetCaster()const{return caster;}Unit* GetHitUnit()const{return target;}int GetHitDamage()const{return damage;}
    bool ValidateSpellInfo(std::initializer_list<uint32> ids){for (auto id:ids)if (!helpers.contains(id))return false;return true;}
    void PreventHitDefaultEffect(int index){prevented|=1u<<index;}
};
@BLAST@
@VISUAL@
struct AuraApplication {Unit* target;Unit* GetTarget()const{return target;}};
struct AuraEffect {int GetAmount()const{return 5;}unsigned GetAuraType()const{return 65;}void HandleModCastingSpeed(AuraApplication const*,uint8,bool)const;};
@TIMING@
@HASTE@
int main()
{
    for (uint32 rank:{@RANKS@})
        for (unsigned outcome:{0u,1u})
        {
            (void)rank;Unit caster,target;
            spell_ascension_wildcard_elemental_blast script;script.caster=&caster;script.target=&target;
            assert(script.Validate(nullptr));script.helpers.erase(954842);assert(!script.Validate(nullptr));script.helpers.insert(954842);
            script.Register();assert(script.AfterHit==1);
            randomValue=outcome;auto before=randomCalls;
            script.GrantBuff();script.damage=-1;script.GrantBuff();script.damage=10;script.target=nullptr;script.GrantBuff();assert(caster.casts.empty()&&randomCalls==before);
            script.target=&target;script.GrantBuff();script.GrantBuff();assert(caster.casts.size()==1&&randomCalls==before+1);
            assert(caster.casts.back()==(outcome?954842u:954843u));assert(target.casts.empty());
            spell_ascension_wildcard_elemental_blast next;next.caster=&caster;next.target=&target;next.damage=10;next.GrantBuff();assert(caster.casts.size()==2);
            spell_dummysystem_healing_elemental_blast visual;visual.caster=&caster;visual.Register();assert(visual.OnEffectHitTarget==6);
            visual.HandleEmpowerment(1);visual.HandleEmpowerment(2);assert(!visual.prevented);
            caster.lord=true;visual.HandleEmpowerment(1);visual.HandleEmpowerment(2);assert(visual.prevented==6);
            visual.caster=nullptr;visual.prevented=0;visual.HandleEmpowerment(1);assert(!visual.prevented);
        }
    Unit caster;AuraApplication app{&caster};AuraEffect haste;
    haste.HandleModCastingSpeed(&app,0,true);assert(caster.speed==1);
    haste.HandleModCastingSpeed(&app,1,true);assert(std::abs(caster.speed-1.f/1.05f)<0.00001f);
    haste.HandleModCastingSpeed(&app,1,false);assert(std::abs(caster.speed-1.f)<0.00001f);
    caster.strongest=10;haste.HandleModCastingSpeed(&app,1,true);assert(std::abs(caster.speed-1.f)<0.00001f);
}

#include <cassert>
#include <map>
#include <cstdint>
using uint8=std::uint8_t;
constexpr unsigned AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,UNIT_MOD_ATTACK_POWER=0,UNIT_MOD_ATTACK_POWER_RANGED=1,TOTAL_VALUE=1,CLASSMASK_WAND_USERS=1;
struct Unit
{
    unsigned classMask=0;std::map<unsigned,float>values{{0,123},{1,456}};
    unsigned getClassMask()const{return classMask;}
    void HandleStatFlatModifier(unsigned stat,unsigned kind,float amount,bool apply){assert(kind==TOTAL_VALUE);values[stat]+=apply?amount:-amount;}
};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect
{
    int amount;int GetAmount()const{return amount;}
    void HandleAuraModAttackPower(AuraApplication const*,uint8,bool)const;
    void HandleAscensionModAttackPowerFlat(AuraApplication const*,uint8,bool)const;
    void HandleAuraModRangedAttackPower(AuraApplication const*,uint8,bool)const;
};
@NATIVE@
void Run(int amount,unsigned kind)
{
    for(unsigned mode:{0u,1u,2u})for(unsigned classMask:{0u,1u})
    {
        Unit unit;unit.classMask=classMask;AuraApplication app{&unit};AuraEffect effect{amount};
        auto call=[&](bool apply){if(kind==344)effect.HandleAscensionModAttackPowerFlat(&app,mode,apply);else if (kind==99)effect.HandleAuraModAttackPower(&app,mode,apply);else effect.HandleAuraModRangedAttackPower(&app,mode,apply);};
        call(true);
        assert(unit.values[0]==123+((mode&&kind!=124)?amount:0));
        assert(unit.values[1]==456+((mode&&kind!=99&&!classMask)?amount:0));
        call(false);assert(unit.values[0]==123&&unit.values[1]==456);
    }
}
int main(){@CASES@}

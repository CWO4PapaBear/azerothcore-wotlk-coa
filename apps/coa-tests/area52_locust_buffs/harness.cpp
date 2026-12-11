
#include <cassert>
#include <cmath>
#include <cstdint>
using int32=int;using uint8=unsigned char;using int8=signed char;using UnitMods=int;using SpellSchools=int;
constexpr int AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,SPELL_SCHOOL_MASK_NORMAL=1,SPELL_SCHOOL_NORMAL=0,MAX_SPELL_SCHOOL=7,UNIT_MOD_RESISTANCE_START=0,TOTAL_VALUE=0,CLASSMASK_WAND_USERS=1,UNIT_MOD_ATTACK_POWER_RANGED=7;
struct AuraEffect;
struct Unit{float stats[8]{};int strongest=0,mask=0;int32 GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,int,bool,int){return strongest;}void HandleStatFlatModifier(int stat,int,float value,bool apply){stats[stat]+=apply?value:-value;}bool IsPlayer(){return true;}bool IsPet(){return false;}void UpdateResistanceBuffModsMod(int){}int getClassMask(){return mask;}};
struct AuraApplication{Unit*u;Unit*GetTarget()const{return u;}};
struct AuraEffect{int type,amount,misc;int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetAuraType()const{return type;}void HandleAuraModResistance(AuraApplication const*,uint8,bool)const;void HandleAuraModRangedAttackPower(AuraApplication const*,uint8,bool)const;};
@ARMOR@
@RAP@
void Run(int type,int amount,int misc){Unit u;AuraApplication app{&u};AuraEffect aura{type,amount,misc};if(type==22){aura.HandleAuraModResistance(&app,0,true);for(float value:u.stats)assert(value==0);aura.HandleAuraModResistance(&app,1,true);for(int i=0;i<7;++i)assert(u.stats[i]==((misc&(1<<i))?amount:0));aura.HandleAuraModResistance(&app,1,false);for(float value:u.stats)assert(value==0);if(misc==1){u.strongest=amount;aura.HandleAuraModResistance(&app,1,true);assert(u.stats[0]==0);}}else{aura.HandleAuraModRangedAttackPower(&app,1,true);assert(u.stats[7]==amount);aura.HandleAuraModRangedAttackPower(&app,1,false);assert(u.stats[7]==0);u.mask=1;aura.HandleAuraModRangedAttackPower(&app,1,true);assert(u.stats[7]==0);}}
int main(){@CASES@}

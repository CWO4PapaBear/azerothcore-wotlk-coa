#include <algorithm>
#include <cassert>
#include <cmath>
using uint32=unsigned;using int32=int;using SpellEffIndex=unsigned;
constexpr unsigned NPC_EBON_GARGOYLE=27829,SPELLFAMILY_DEATHKNIGHT=15,EFFECT_0=0,BASE_ATTACK=0,PLAYER_PET_SPELL_POWER=1;
struct AuraEffect{int value=0;int GetAmount(){return value;}};
template<class T>void AddPct(T&v,int n){v+=v*n/100;}template<class T>int CalculatePct(T v,int n){return v*n/100;}
struct Unit{Unit*owner=nullptr;unsigned entry=27829,level=80,field=0;float ap=1000;bool player=true,impurity=false;float m_modAttackSpeedPct[1]={1};AuraEffect talent{20};unsigned GetEntry(){return entry;}Unit*GetOwner(){return owner;}AuraEffect*GetDummyAuraEffect(unsigned,unsigned,unsigned){return impurity?&talent:nullptr;}float GetTotalAttackPowerValue(unsigned){return ap;}bool IsPlayer(){return player;}void SetUInt32Value(unsigned,unsigned v){field=v;}unsigned GetLevel(){return level;}};
struct Scaling{Unit*unit;Unit*GetUnitOwner(){return unit;}
@SP@
@HASTE@
};
struct Strike{Unit*caster;int damage=100;Unit*GetCaster(){return caster;}int GetEffectValue(){return damage;}void SetEffectValue(int v){damage=v;}
@STRIKE@
};
int main(){Unit owner,pet;pet.owner=&owner;Scaling s{&pet};bool recalc=true;int amount=0;s.CalculateSPAmount(nullptr,amount,recalc);assert(amount==750&&owner.field==750);owner.ap=2000;s.CalculateSPAmount(nullptr,amount,recalc);assert(amount==1500);owner.impurity=true;s.CalculateSPAmount(nullptr,amount,recalc);assert(amount==1800);owner.ap=-100;s.CalculateSPAmount(nullptr,amount,recalc);assert(amount==0);pet.entry=1;amount=77;s.CalculateSPAmount(nullptr,amount,recalc);assert(amount==77);pet.entry=27829;pet.owner=nullptr;s.CalculateSPAmount(nullptr,amount,recalc);assert(amount==77);pet.owner=&owner;
for(float speed:{0.5f,1.0f,2.0f}){owner.m_modAttackSpeedPct[0]=speed;amount=-1;s.CalculateHasteAmount(nullptr,amount,recalc);assert(amount==(speed==0.5f?100:0));}
for(unsigned level:{1,59,60,61,70,80}){pet.level=level;Strike x{&pet};x.HandleDamageCalc(0);assert(x.damage==100+int(level>=60?(level-60)*3:0));}Strike x{nullptr};x.HandleDamageCalc(0);assert(x.damage==100);}

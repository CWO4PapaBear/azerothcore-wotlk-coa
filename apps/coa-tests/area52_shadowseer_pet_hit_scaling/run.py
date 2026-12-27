
from pathlib import Path
import subprocess, tempfile
R=Path(__file__).resolve().parents[3]
s=(R/'src/server/scripts/Spells/spell_generic.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=block(s,'class spell_pet_hit_expertise_scalling')
names=['int32 CalculatePercent','void CalculateHitAmount','void CalculateSpellHitAmount','void CalculateExpertiseAmount','void HandleEffectApply','void CalcPeriodic','void HandlePeriodic']
methods='\n'.join(block(s,name+'(') for name in names)
code=r"""
#include <cassert>
#include <set>
using int32=int;using uint32=unsigned;using AuraEffectHandleModes=int;
constexpr int CLASS_HUNTER=3,CLASS_CONTEXT_STATS=0,POWER_MANA=0,IMMUNITY_STATE=1,SPELL_BLOCK_TYPE_POSITIVE=1,IN_MILLISECONDS=1000;
struct Player
{
    bool hunter=false;int power=0;
    float m_modRangedHitChance=0,m_modSpellHitChance=0,m_modMeleeHitChance=0;
    bool IsClass(int c,int context){assert(c==3&&context==0);return hunter;}
    int getPowerType(){return power;}
};
struct Unit
{
    Player* owner=nullptr;bool pet=true;std::set<int> immunity;
    Player* GetSpellModOwner(){return owner;}
    bool IsPet(){return pet;}
    void ApplySpellImmune(int,int,int type,bool apply,int){assert(apply);immunity.insert(type);}
};
struct AuraEffect
{
    int index=0,type=0,recalcs=0;
    int GetAuraType()const{return type;}
    int GetEffIndex()const{return index;}
    void RecalculateAmount(){++recalcs;}
};
struct Scaling
{
    Unit* pet;AuraEffect effect;int prevented=0;
    Unit* GetUnitOwner(){return pet;}
    int GetId(){return 61017;}
    void PreventDefaultAction(){++prevented;}
    AuraEffect* GetEffect(int index){assert(index==effect.index);return &effect;}
@METHODS@
};
int main()
{
    Player owner;Unit pet;pet.owner=&owner;Scaling scaling{&pet,{},0};bool recalc=false;
    for (bool hunter : {false,true})
    for (int power : {0,1})
    for (float hit : {-1.0f,0.0f,0.5f,7.99f,8.0f,17.0f,34.0f})
    {
        owner.hunter=hunter;owner.power=power;
        owner.m_modRangedHitChance=hunter?hit:123;
        owner.m_modSpellHitChance=!hunter&&power==0?hit:234;
        owner.m_modMeleeHitChance=!hunter&&power!=0?hit:345;
        float cap=!hunter&&power==0?17.0f:8.0f;
        int n=999;scaling.CalculateHitAmount(nullptr,n,recalc);assert(n==int((hit/cap)*8.0f));
        scaling.CalculateSpellHitAmount(nullptr,n,recalc);assert(n==int((hit/cap)*17.0f));
        scaling.CalculateExpertiseAmount(nullptr,n,recalc);assert(n==int((hit/cap)*26.0f));
    }
    pet.owner=nullptr;int n=999;
    scaling.CalculateHitAmount(nullptr,n,recalc);assert(n==999);
    scaling.CalculateSpellHitAmount(nullptr,n,recalc);assert(n==999);
    scaling.CalculateExpertiseAmount(nullptr,n,recalc);assert(n==999);
    for (bool isPet : {false,true})
    {
        pet.pet=isPet;bool periodic=false;int amplitude=123;
        scaling.CalcPeriodic(nullptr,periodic,amplitude);
        assert(periodic==isPet&&amplitude==(isPet?3000:123));
    }
    for (int type : {54,55,240})
    {
        scaling.effect.type=type;pet.immunity.clear();
        scaling.HandleEffectApply(&scaling.effect,0);assert(pet.immunity==std::set<int>{type});
        int prior=scaling.effect.recalcs;
        scaling.HandlePeriodic(&scaling.effect);assert(scaling.effect.recalcs==prior+1);
    }
    assert(scaling.prevented==3);
}
""".replace('@METHODS@',methods)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS exact native pet hit/expertise callbacks: Hunter/ranged, mana/spell and other/melee sources; fractional, negative, zero, cap and overcap values; missing owner; positive-aura immunity; pet-only 3-second periodic recalculation. Class lookup, aura dispatcher and derived combat consumers adapted, not qualified by this check.')

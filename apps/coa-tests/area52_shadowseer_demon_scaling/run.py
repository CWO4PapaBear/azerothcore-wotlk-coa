
from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
src=(R/'src/server/scripts/Spells/spell_warlock.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
src=block(src,'class spell_warl_generic_scaling')
methods='\n'.join(block(src,'void '+name+'(') for name in ['CalculateResistanceAmount','CalculateStatAmount','CalculateAPAmount','CalculateSPAmount','CalcPeriodic','HandlePeriodic'])
code=r"""
#include <algorithm>
#include <cassert>
#include <cstdint>
using int32=int;using uint32=unsigned;using Stats=int;using SpellSchoolMask=int;
constexpr int SPELL_SCHOOL_MASK_NORMAL=1,SPELL_SCHOOL_MASK_FIRE=4,SPELL_SCHOOL_MASK_SHADOW=32,STAT_STAMINA=2,STAT_INTELLECT=3,PLAYER_PET_SPELL_POWER=1,IN_MILLISECONDS=1000,SPELL_AURA_MOD_STAT=29,POWER_MANA=0,SPELL_WARLOCK_PET_VOID_STAR_TALISMAN=37386,NPC_FELGUARD=17252,SPELL_GLYPH_OF_FELGUARD=56246,EFFECT_0=0,UNIT_MOD_ATTACK_POWER=0;
template<class T>int CalculatePct(T v,int p){return v*p/100;}
int GetStockPetEntry(int v){return v;}
struct SpellInfo{struct E{int MiscValue=1;int CalcValue()const{return 130;}}Effects[1];};
struct Manager{SpellInfo info;SpellInfo const*GetSpellInfo(int){return &info;}} manager;
Manager* sSpellMgr=&manager;
struct Unit;
struct AuraEffect
{
    SpellInfo info;int type=99,amount=0,fresh=0,changes=0,recalcs=0;Unit*pet=nullptr;
    SpellInfo const*GetSpellInfo()const{return &info;}
    int GetEffIndex()const{return 0;}
    int GetAuraType()const{return type;}
    int GetAmount()const{return amount;}
    int GetMiscValue()const{return info.Effects[0].MiscValue;}
    int CalculateAmount(Unit*){return fresh;}
    void ChangeAmount(int n,bool);
    void RecalculateAmount(){++recalcs;}
};
struct Unit
{
    Unit*owner=nullptr;int value=0,fire=0,shadow=0,display=-1;bool player=true,talisman=false;
    uint32 health=50,mana=60,maxhealth=100,maxmana=120;
    Unit*GetOwner(){return owner;}
    int GetResistance(int){return value;}
    int GetStat(int){return value;}
    int SpellBaseDamageBonusDone(int school){return school==4?fire:shadow;}
    bool IsPlayer(){return player;}
    void SetUInt32Value(int,unsigned n){display=n;}
    bool HasAura(int id){assert(id==37386);return talisman;}
    int GetEntry(){return 417;}
    AuraEffect*GetAuraEffectOfRankedSpellOrTwin(int,int){return nullptr;}
    int GetTotalAuraModValue(int){return 0;}
    uint32 GetHealth(){return health;}
    uint32 GetMaxHealth(){return maxhealth;}
    void SetHealth(uint32 n){health=n;}
    uint32 GetPower(int){return mana;}
    uint32 GetMaxPower(int){return maxmana;}
    void SetPower(int,uint32 n){mana=n;}
};
void AuraEffect::ChangeAmount(int n,bool){amount=n;++changes;pet->health=pet->maxhealth;pet->mana=pet->maxmana;}
struct Scaling
{
    Unit*pet;AuraEffect effect;int prevented=0;
    Unit*GetUnitOwner(){return pet;}
    Unit*GetCaster(){return pet;}
    AuraEffect*GetEffect(int index){assert(index==0);return &effect;}
    void PreventDefaultAction(){++prevented;}
@METHODS@
};
int main()
{
    Unit owner,pet;pet.owner=&owner;Scaling scaling{&pet,{},0};scaling.effect.pet=&pet;
    AuraEffect& effect=scaling.effect;bool recalc=false;
    for (int value : {-100,0,1,99,100,1234})
    {
        owner.value=value;int n=-1;
        for (int school : {1,4,8,16,32,64})
        for (bool talisman : {false,true})
        {
            owner.talisman=talisman;effect.info.Effects[0].MiscValue=school;
            scaling.CalculateResistanceAmount(&effect,n,recalc);
            assert(n==std::max(value,0)*(school==1?35:40)/100+(talisman&&school!=1?130:0));
        }
        for (int stat : {2,3})
        {
            effect.info.Effects[0].MiscValue=stat;scaling.CalculateStatAmount(&effect,n,recalc);
            assert(n==std::max(value,0)*(stat==2?75:30)/100);
        }
        for (int other : {-100,0,1,99,1234})
        {
            owner.fire=value;owner.shadow=other;int maximum=std::max({0,value,other});
            scaling.CalculateAPAmount(&effect,n,recalc);assert(n==maximum*57/100);
            scaling.CalculateSPAmount(&effect,n,recalc);assert(n==maximum*15/100&&owner.display==n);
            owner.player=false;owner.display=-1;scaling.CalculateSPAmount(&effect,n,recalc);assert(owner.display==-1);owner.player=true;
        }
    }
    pet.owner=nullptr;int n=777;
    scaling.CalculateResistanceAmount(&effect,n,recalc);assert(n==777);
    scaling.CalculateStatAmount(&effect,n,recalc);assert(n==777);
    scaling.CalculateAPAmount(&effect,n,recalc);assert(n==777);
    scaling.CalculateSPAmount(&effect,n,recalc);assert(n==777);
    bool periodic=false;int amplitude=1;scaling.CalcPeriodic(&effect,periodic,amplitude);assert(periodic&&amplitude==2000);
    for (int stat : {2,3})
    for (uint32 current : {0u,30u,100u,150u})
    for (uint32 maximum : {0u,50u,100u,200u})
    for (bool changed : {false,true})
    {
        effect.type=29;effect.info.Effects[0].MiscValue=stat;effect.amount=10;effect.fresh=changed?20:10;effect.changes=0;
        pet.health=current;pet.mana=current;pet.maxhealth=maximum;pet.maxmana=maximum;
        scaling.HandlePeriodic(&effect);assert(effect.changes==int(changed));
        uint32 got=stat==2?pet.health:pet.mana;
        assert(got==(changed?std::min(current,maximum):current));
    }
    for (int type : {99,13,22})
    {
        effect.type=type;int previous=effect.recalcs;scaling.HandlePeriodic(&effect);assert(effect.recalcs==previous+1);
    }
}
""".replace('@METHODS@',methods)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS exact native permanent-demon scaling callbacks and 2-second periodic resource preservation: armor/resists, stamina/intellect, max fire/shadow AP/SP, nonnegative clamps, missing/nonplayer owner, unchanged/growing/shrinking caps and zero resources. Unit stat dispatch/derived maxima and nonselected Felguard glyph branch adapted; no full summon qualification.')


from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
src=(R/'src/server/scripts/Spells/spell_warlock.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
src=block(src,'class spell_warl_seed_of_corruption_dummy')
methods='\n'.join(block(src,'void '+name+'(') for name in ['CalculateBuffer','Detonate','HandleProc','OnRemove'])
code=r"""
#include <cassert>
#include <vector>
#include <cstdint>
using int32=int;using uint32=unsigned;using AuraEffectHandleModes=int;
constexpr int SPELL_DIRECT_DAMAGE=0,SPELL_WARLOCK_SEED_OF_CORRUPTION_DAMAGE_R1=27285,SPELL_WARLOCK_SEED_OF_CORRUPTION_VISUAL=37826,AURA_REMOVE_BY_DEATH=4;
struct AuraEffect
{
    int amount=100;int GetAmount()const{return amount;}
    int GetEffIndex()const{return 1;}void SetAmount(int n){amount=n;}
};
struct SpellInfo{};
struct Unit
{
    bool player=true,area52=true;int x=1,y=2,z=3,bonus=50;std::vector<int>cast;
    Unit* ToPlayer(){return player?this:nullptr;}
    int GetPositionX(){return x;}int GetPositionY(){return y;}int GetPositionZ(){return z;}
    int SpellDamageBonusDone(Unit*,SpellInfo const*,int amount,int,int index){assert(index==1);return amount+bonus;}
    void CastSpell(Unit* target,int id,bool trigger,void*,AuraEffect const*){assert(trigger&&target);cast.push_back(id);}
    void CastSpell(int a,int b,int c,int id,bool trigger){assert(a==1&&b==2&&c==3&&trigger);cast.push_back(id);}
};
namespace AscensionFreePick{bool Applies(Unit* p){return p&&p->area52;}}
struct Manager
{
    int GetSpellWithRankFor(int root,int id){assert(root==27285);return id==27243?27285:id==47835?47833:47834;}
}manager;Manager*sSpellMgr=&manager;
struct DamageInfo{uint32 damage;uint32 GetDamage(){return damage;}};
struct ProcEventInfo{DamageInfo*damage;DamageInfo*GetDamageInfo(){return damage;}};
struct Application{int mode=0;int GetRemoveMode(){return mode;}};
struct Seed
{
    Unit*caster;Unit*host;int id;bool detonated=false;int prevented=0,removed=0;Application application;SpellInfo info;
    Unit*GetCaster(){return caster;}Unit*GetUnitOwner(){return host;}
    SpellInfo const*GetSpellInfo(){return &info;}
    int GetId(){return id;}void PreventDefaultAction(){++prevented;}
    void Remove(){++removed;}
    Application*GetTargetApplication(){return &application;}
@METHODS@
};
int main()
{
    for (int rank : {27243,47835,47836})
    for (bool player : {false,true})
    for (bool realm : {false,true})
    {
        Unit caster,host;caster.player=player;caster.area52=realm;
        Seed seed{&caster,&host,rank,false,0,0,{}, {}};AuraEffect effect;bool recalc=false;
        int amount=100;seed.CalculateBuffer(&effect,amount,recalc);assert(amount==150);
        ProcEventInfo missing{nullptr};seed.HandleProc(&effect,missing);assert(effect.amount==100&&seed.removed==0);
        DamageInfo damage{0};ProcEventInfo event{&damage};seed.HandleProc(&effect,event);assert(effect.amount==100&&seed.removed==0);
        for (uint32 hit : {30u,69u}){damage.damage=hit;seed.HandleProc(&effect,event);assert(seed.removed==0);}
        assert(effect.amount==1);damage.damage=1;seed.HandleProc(&effect,event);
        assert(seed.removed==1&&seed.detonated&&caster.cast.size()==1&&host.cast.size()==1);
        assert(caster.cast[0]==manager.GetSpellWithRankFor(27285,rank)&&host.cast[0]==37826);
        seed.application.mode=4;seed.OnRemove(&effect,0);seed.Detonate(&effect);assert(caster.cast.size()==1&&host.cast.size()==1);
        for (int mode : {0,1,2,3,4,5,6})
        {
            caster.cast.clear();host.cast.clear();Seed fresh{&caster,&host,rank,false,0,0,{}, {}};
            fresh.application.mode=mode;fresh.OnRemove(&effect,0);assert(fresh.detonated==(mode==4));
            assert(caster.cast.size()==(mode==4?1u:0u));
        }
        for (int threshold : {-10,0,1,100})
        {
            Seed fresh{&caster,&host,rank,false,0,0,{}, {}};effect.amount=threshold;damage.damage=100;
            fresh.HandleProc(&effect,event);assert(fresh.detonated&&fresh.removed==1);
        }
        Seed orphan{nullptr,&host,rank,false,0,0,{}, {}};amount=321;orphan.CalculateBuffer(&effect,amount,recalc);assert(amount==321);orphan.Detonate(&effect);assert(!orphan.detonated);
    }
}
""".replace('@METHODS@',methods)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS whole native Seed threshold/death callbacks: all3rank mappings, cumulative/zero/missing damage, exact/excess/nonpositive threshold, once-only threshold+death, removal modes, missing caster and realm/player routing. Spell scaling, rank lookup, aura removal order, proc gates and spatial explosion consumers adapted; those gates remain separate.')

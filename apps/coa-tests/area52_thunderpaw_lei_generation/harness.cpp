#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;
constexpr unsigned FORM_BEAR=5,FORM_DIREBEAR=8,SPELLFAMILY_DRUID=7;
constexpr unsigned LEI_SHENS_LEGACY=997129,VOLATILE_DISCHARGE=92832;
struct SpellInfo{unsigned Id=421,SpellFamilyName=11;};
struct Unit;
using Player=Unit;
struct Unit
{
    bool player=true,area=true,world=true,loaded=true,active=true,owned=true,foreign=false;
    unsigned form=5,casts=0;
    Player*ToPlayer(){return player?this:nullptr;}
    bool IsInWorld()const{return world;}
    unsigned GetShapeshiftForm()const{return form;}
    unsigned GetGUID()const{return 1;}
    bool HasAura(unsigned id,unsigned caster=0)const{assert(id==997129);return owned&&(!caster||!foreign);}
    void CastSpell(Unit*target,unsigned id,bool triggered){assert(target==this&&id==92832&&triggered);++casts;}
};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
namespace AscensionMysticEnchant{bool CollectionLoaded(Unit*p){return p->loaded;}bool GrantsActive(Unit*p,unsigned id){assert(id==997129);return p->active;}}
namespace Area52Thunderpaw{
void SpendVolatileDischarge(Player*,Unit*,SpellInfo const*){}
void EmpoweredHit(Unit*,Unit*,SpellInfo const*,uint32){}

@NATIVE@
}
@LEGACY@
void Resolve(Unit*caster,Unit*unitTarget,SpellInfo const*m_spellInfo,unsigned scriptDamageResult,bool reflected)
{
    struct Result{bool reflected;}damageInfo{reflected};
@CALL@
}
int main()
{
    @CASES@
    for(unsigned form:{5u,8u})
        for(unsigned targets:{1u,3u,21u,85u})
        {
            Unit player;player.form=form;SpellInfo info;
            for(unsigned id=0;id<targets;++id){Unit target;Resolve(&player,&target,&info,100,false);}
            assert(player.casts==targets);
        }
    for(unsigned failure=0;failure<12;++failure)
    {
        Unit player,target;SpellInfo info;unsigned damage=100;
        if (failure==0)player.area=false;
        if (failure==1)player.player=false;
        if (failure==2)player.world=false;
        if (failure==3)player.loaded=false;
        if (failure==4)player.active=false;
        if (failure==5)player.owned=false;
        if (failure==6)player.foreign=true;
        if (failure==7)player.form=1;
        if (failure==8)player.form=0;
        if (failure==9)damage=0;
        Resolve(&player,failure==10?&player:&target,&info,damage,failure==11);
        assert(player.casts==0);
    }
    Unit player,target;SpellInfo info;
    Area52Thunderpaw::GenerateVolatileDischarge(nullptr,&target,&info,100);
    Area52Thunderpaw::GenerateVolatileDischarge(&player,nullptr,&info,100);
    Area52Thunderpaw::GenerateVolatileDischarge(&player,&target,nullptr,100);
    assert(player.casts==0);
}

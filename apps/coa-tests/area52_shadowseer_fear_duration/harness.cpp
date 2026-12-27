#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using uint64=std::uint64_t;
@ENUMS@
@CONSTANTS@
constexpr unsigned MAX_SPELL_EFFECTS=3,EFFECT_0=0,IN_MILLISECONDS=1000;
bool enabled=true;namespace AscensionFreePick{bool Enabled(){return enabled;}}
struct SpellInfo{unsigned Id,SpellFamilyName;std::array<unsigned,3>SpellFamilyFlags;std::array<unsigned,2>SpellVisual{};unsigned SpellIconID=0;struct Effect{unsigned ApplyAuraName=0;bool IsAura(unsigned aura)const{return aura==ApplyAuraName;}};std::array<Effect,3>Effects{};bool IsPositive()const{return false;}uint64 GetAllEffectsMechanicMask()const{return uint64(1)<<MECHANIC_FEAR;}};
struct Unit{bool player=true;unsigned flags=0;Unit*owner=nullptr;Unit const*GetOwner()const{return owner;}bool IsPlayer()const{return player;}bool IsCreature()const{return !player;}Unit const*ToCreature()const{return this;}bool HasFlagsExtra(unsigned flag)const{return flags&flag;}float ApplyDiminishingToDuration(DiminishingGroup,int32&,Unit*,DiminishingLevels,int32);};
bool IsDiminishingReturnsGroupDurationLimited(DiminishingGroup);
@NATIVE@
void Run(unsigned id,unsigned family,unsigned f0,unsigned f1,unsigned f2,int base)
{
    SpellInfo info{id,family,{f0,f1,f2}};
    info.Effects[0].ApplyAuraName=SPELL_AURA_MOD_FEAR;
    auto group=GetDiminishingReturnsGroupForSpell(&info,false);
    assert(group==DIMINISHING_FEAR);
    assert(GetDiminishingReturnsGroupForSpell(&info,true)==group);
    Unit source,target;
    for (bool area:{false,true})
    {
        enabled=area;source.player=true;target.player=true;
        int limit=GetDiminishingReturnsLimitDuration(group,&info);
        assert(limit==(area?6000:10000));
        for (auto level:{DIMINISHING_LEVEL_1,DIMINISHING_LEVEL_2,DIMINISHING_LEVEL_3,DIMINISHING_LEVEL_IMMUNE})
        {
            int duration=base;
            target.ApplyDiminishingToDuration(group,duration,&source,level,limit);
            int expected=level==DIMINISHING_LEVEL_1?limit:level==DIMINISHING_LEVEL_2?limit/2:level==DIMINISHING_LEVEL_3?limit/4:0;
            assert(duration==expected);
        }
        target.player=false;
        int duration=base;
        target.ApplyDiminishingToDuration(group,duration,&source,DIMINISHING_LEVEL_1,limit);
        assert(duration==base);
        Unit owner;
        target.owner=&owner;duration=base;
        target.ApplyDiminishingToDuration(group,duration,&source,DIMINISHING_LEVEL_1,limit);
        assert(duration==limit);
        target.owner=nullptr;target.player=true;source.player=false;duration=base;
        target.ApplyDiminishingToDuration(group,duration,&source,DIMINISHING_LEVEL_1,limit);
        assert(duration==base);
    }
}
int main(){@CASES@}

#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
#include <iostream>
using uint32=uint32_t;using int32=int32_t;using uint8=uint8_t;using AuraType=unsigned;using SpellEffects=unsigned;
@CONSTANTS@
constexpr unsigned MAX_SPELL_EFFECTS=3;
struct flag96{unsigned a=0,b=0,c=0;bool operator&(flag96 const&o)const{return (a&o.a)||(b&o.b)||(c&o.c);}};
struct Spell;struct SpellInfo;struct Unit{bool IsPlayer(){return false;}int getClass(){return 0;}bool HasAura(unsigned){return false;}void ModSpellCastTime(SpellInfo const*,int&,Spell*){}};
struct Range{float RangeMax[1]={0};};struct Timing{int CastTime=0;};
struct SpellEffectInfo{unsigned Effect=0,ApplyAuraName=0,TriggerSpell=0;bool IsEffect(unsigned e)const{return Effect==e;}bool IsAreaAuraEffect()const;bool IsUnitOwnedAuraEffect()const;bool IsAura()const;bool IsAura(unsigned)const;};
struct SpellInfo{unsigned Id=0,AttributesEx=0,SpellFamilyName=0;flag96 SpellFamilyFlags;Range const*RangeEntry=nullptr;Timing const*CastTimeEntry=nullptr;std::array<SpellEffectInfo,3>Effects;bool HasEffect(unsigned)const;bool HasAura(unsigned)const;bool IsChanneled()const;unsigned CalcCastTime(Unit* =nullptr,Spell* =nullptr)const;};
struct Manager{std::map<unsigned,SpellInfo>spells;std::map<unsigned,Range>ranges;std::map<unsigned,Timing>times;SpellInfo const*GetSpellInfo(unsigned id){auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}}manager;auto*sSpellMgr=&manager;
namespace AscensionFreePick{bool enabled=true;bool Applies(void*){return enabled;}}
struct Mod{unsigned spellId;unsigned op=SPELLMOD_RANGE;unsigned type=0;int value=0;unsigned target=0;};
using SpellModifier=Mod;
struct Player{std::map<unsigned,std::vector<Mod*>>m_spellMods;bool IsAffectedBySpellmod(SpellInfo const*s,Mod*m,Spell*){return m->target==s->Id;}bool Eligible(SpellInfo const*,Mod const*);};
@NATIVE@
int main(){@SETUP@
Player player;
for(unsigned rank:{27789u,27790u,827790u})
{
    Mod mod{rank};
    for(unsigned id:{585u,14914u})
        assert(player.Eligible(&manager.spells.at(id),&mod));
    for(unsigned id:{635u,19750u,20216u})
        assert(!player.Eligible(&manager.spells.at(id),&mod));
    auto spell=manager.spells.at(585);
    Timing instant{};
    spell.CastTimeEntry=&instant;
    assert(!player.Eligible(&spell,&mod));
    spell.AttributesEx|=SPELL_ATTR1_IS_CHANNELED;
    assert(player.Eligible(&spell,&mod));
    spell.RangeEntry=nullptr;
    assert(!player.Eligible(&spell,&mod));
    spell=manager.spells.at(585);
    mod.op=999;
    assert(!player.Eligible(&spell,&mod));
    mod.op=SPELLMOD_RANGE;
    AscensionFreePick::enabled=false;
    assert(!player.Eligible(&spell,&mod));
    AscensionFreePick::enabled=true;
}
}

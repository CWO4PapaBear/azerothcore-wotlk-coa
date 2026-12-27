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
for(unsigned rank:{17322u,17323u,817323u}){
 Mod reach{rank};Mod cast{414494,SPELLMOD_CASTING_TIME,SPELLMOD_FLAT,2000,17877};
 player.m_spellMods[SPELLMOD_CASTING_TIME]={&cast};
 assert(player.Eligible(&manager.spells.at(17877),&reach));
 assert(!player.Eligible(&manager.spells.at(172),&reach));
 cast.value=0;assert(!player.Eligible(&manager.spells.at(17877),&reach));
 cast.value=-2000;assert(!player.Eligible(&manager.spells.at(17877),&reach));
 cast.value=2000;cast.type=SPELLMOD_PCT;assert(!player.Eligible(&manager.spells.at(17877),&reach));
 cast.type=SPELLMOD_FLAT;cast.target=19658;assert(!player.Eligible(&manager.spells.at(19658),&reach));
 Mod holy{16819};cast.target=17877;assert(!player.Eligible(&manager.spells.at(17877),&holy));
 player.m_spellMods.clear();assert(!player.Eligible(&manager.spells.at(17877),&reach));
}
for(unsigned rank:{17322u,17323u,817323u}){Mod mod{rank};for(unsigned id:{686u,8092u,15407u,689u,1120u}){auto&i=manager.spells.at(id);if(!player.Eligible(&i,&mod))std::cerr<<"eligibility id="<<id<<" cast="<<i.CalcCastTime()<<" channel="<<i.IsChanneled()<<" range="<<i.RangeEntry->RangeMax[0]<<" effects="<<i.Effects[0].Effect<<","<<i.Effects[0].ApplyAuraName<<"\n";assert(player.Eligible(&i,&mod));}for(unsigned id:{17877u,172u,15473u,6201u,755u,19658u})assert(!player.Eligible(&manager.spells.at(id),&mod));for(unsigned id:{@SEAR@}){auto&i=manager.spells.at(id);if(!player.Eligible(&i,&mod))std::cerr<<"eligibility id="<<id<<" cast="<<i.CalcCastTime()<<" channel="<<i.IsChanneled()<<" range="<<i.RangeEntry->RangeMax[0]<<" effects="<<i.Effects[0].Effect<<","<<i.Effects[0].ApplyAuraName<<"\n";assert(player.Eligible(&i,&mod));}auto spell=manager.spells.at(686);spell.RangeEntry=nullptr;assert(!player.Eligible(&spell,&mod));Range zero;spell.RangeEntry=&zero;assert(!player.Eligible(&spell,&mod));mod.op=999;assert(!player.Eligible(&manager.spells.at(686),&mod));}
}

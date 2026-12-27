#include <array>
#include <cassert>
#include <cstdint>
#include <map>
using uint32=std::uint32_t;using uint8=std::uint8_t;using ObjectGuid=unsigned;
constexpr unsigned EFFECT_1=1,SPELLMOD_ALL_EFFECTS=8,SPELLMOD_EFFECT1=3,SPELLMOD_EFFECT2=12,SPELLMOD_EFFECT3=23,SPELL_CAST_OK=0,MAX_SPELL_EFFECTS=3;
#define LOG_DEBUG(...) ((void)0)
struct flag96{unsigned a=0,b=0,c=0;bool overlaps(flag96 const&o)const{return (a&o.a)||(b&o.b)||(c&o.c);}};
struct SpellModifier{unsigned id=0,operation=3,family=0;flag96 mask;};
struct SpellInfo{unsigned SpellFamilyName=6;flag96 flags;bool shape=true;unsigned CheckShapeshift(unsigned)const{return shape?0:1;}bool IsAffectedBySpellMod(SpellModifier const*m)const{return SpellFamilyName==m->family&&flags.overlaps(m->mask);}};
struct AuraEffect;
struct Aura{unsigned caster=7;bool passive=true,permanent=false,charges=false;SpellInfo info;std::array<AuraEffect*,3>effects{};bool IsPassive()const{return passive;}bool IsPermanent()const{return permanent;}bool IsUsingCharges()const{return charges;}unsigned GetCasterGUID()const{return caster;}SpellInfo const*GetSpellInfo()const{return &info;}AuraEffect*GetEffect(unsigned i){return effects[i];}};
struct AuraApplication{Aura*base;Aura*GetBase()const{return base;}};
struct Unit;using Player=Unit;using Pet=Unit;
struct Unit{using AuraApplicationMap=std::map<unsigned,AuraApplication*>;AuraApplicationMap auras;bool player=true;unsigned guid=7,added=0,removed=0;bool IsPlayer()const{return player;}Unit*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}unsigned GetShapeshiftForm()const{return 0;}AuraApplicationMap&GetAppliedAuras(){return auras;}void AddSpellMod(SpellModifier*,bool apply){if(apply)++added;else ++removed;}Pet*GetPet(){return nullptr;}};
struct AuraEffect{unsigned id=947509,index=0,caster=7,operation=3,recalculations=0;bool m_isRecalculatingPassiveAuras=false;SpellModifier*m_spellmod=nullptr;Aura*base=nullptr;SpellInfo info;unsigned GetId()const{return id;}unsigned GetEffIndex()const{return index;}unsigned GetCasterGUID()const{return caster;}unsigned GetMiscValue()const{return operation;}Aura*GetBase()const{return base;}SpellInfo const*GetSpellInfo()const{return &info;}void RecalculateAmount(){++recalculations;}void ApplySpellMod(Unit*,bool);};
@APPLY@
void Check(unsigned modifier,unsigned index,unsigned operation,unsigned target,unsigned family,flag96 flags,flag96 mask){Unit player;Aura source,passive;passive.info.SpellFamilyName=family;passive.info.flags=flags;std::array<AuraEffect,3>effects;for(unsigned i=0;i<3;++i)passive.effects[i]=&effects[i];AuraApplication app{&passive};player.auras[target]=&app;SpellModifier mod{modifier,operation,family,mask};AuraEffect effect;effect.id=modifier;effect.index=index;effect.operation=operation;effect.base=&source;effect.m_spellmod=&mod;unsigned chosen=operation==3?0:1;
effect.ApplySpellMod(&player,true);assert(effects[chosen].recalculations==1&&player.added==1);effect.ApplySpellMod(&player,false);assert(effects[chosen].recalculations==2&&player.removed==1);effect.ApplySpellMod(&player,true);assert(effects[chosen].recalculations==3);for(unsigned i=0;i<3;++i)if(i!=chosen)assert(!effects[i].recalculations);
for(unsigned failure=0;failure<6;++failure){passive.caster=7;passive.passive=true;passive.info.shape=true;source.charges=false;player.player=true;effect.m_isRecalculatingPassiveAuras=false;if(failure==0)passive.caster=99;if(failure==1)passive.passive=false;if(failure==2)passive.info.shape=false;if(failure==3)source.charges=true;if(failure==4)player.player=false;if(failure==5)effect.m_isRecalculatingPassiveAuras=true;effect.ApplySpellMod(&player,true);assert(effects[chosen].recalculations==3);}
effect.m_isRecalculatingPassiveAuras=false;player.player=true;passive.info.shape=true;source.charges=false;passive.caster=7;passive.passive=false;passive.permanent=true;effect.ApplySpellMod(&player,true);assert(effects[chosen].recalculations==4);
}
int main(){@CASES@}

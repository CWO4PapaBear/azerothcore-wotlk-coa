
#include <cassert>
#include <map>
using uint32=unsigned;using uint8=unsigned char;
constexpr int DISPEL_ALL=1,MECHANIC_BLEED=15,SPELL_DAMAGE_CLASS_NONE=0,SPELL_DAMAGE_CLASS_MAGIC=1,SPELLFAMILY_GENERIC=0,EFFECT_0=0,MAX_SPELL_EFFECTS=3,SPELL_AURA_PERIODIC_DAMAGE=3,SPELL_AURA_PERIODIC_TRIGGER_SPELL=23,SPELL_AURA_DUMMY=4,SPELL_ATTR0_NO_IMMUNITIES=1;
struct SpellInfo{unsigned Id=31224,DmgClass=1,SpellFamilyName=1,dispel=0;bool bleed=false,protectedNpc=false;struct Effect{int ApplyAuraName=3;}Effects[3];static unsigned GetDispelMask(int){return 0xff;}unsigned GetDispelMask()const{return dispel;}unsigned long long GetAllEffectsMechanicMask()const{return bleed?1ull<<15:0;}bool HasAttribute(int)const{return protectedNpc;}};
struct Aura{SpellInfo info;bool passive=false;SpellInfo const*GetSpellInfo(){return &info;}bool IsPassive(){return passive;}};struct App{Aura aura;bool positive=false;Aura*GetBase(){return &aura;}unsigned GetEffectMask(){return 1;}bool IsPositive(){return positive;}};
struct Unit{using AuraApplicationMap=std::map<int,App*>;AuraApplicationMap auras;bool area=true;Unit*ToPlayer(){return this;}AuraApplicationMap&GetAppliedAuras(){return auras;}void RemoveAura(AuraApplicationMap::iterator&i){i=auras.erase(i);}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
struct Spell{Unit*m_caster,*unitTarget;SpellInfo*m_spellInfo;void Run(){switch(35729){@CLOAK@}}};
int main(){Unit unit;SpellInfo info;Spell s{&unit,&unit,&info};App magic,poison,bleed,positive,passive,protectedNpc,physical;poison.aura.info.DmgClass=2;poison.aura.info.dispel=4;bleed.aura.info.DmgClass=2;bleed.aura.info.bleed=true;positive.positive=true;passive.aura.passive=true;protectedNpc.aura.info.protectedNpc=true;protectedNpc.aura.info.SpellFamilyName=0;physical.aura.info.DmgClass=2;unit.auras={{1,&magic},{2,&poison},{3,&bleed},{4,&positive},{5,&passive},{6,&protectedNpc},{7,&physical}};s.Run();assert(unit.auras.size()==4&&unit.auras.contains(4)&&unit.auras.contains(5)&&unit.auras.contains(6)&&unit.auras.contains(7));s.Run();assert(unit.auras.size()==4);unit.area=false;unit.auras={{1,&bleed}};s.Run();assert(unit.auras.size()==1);}

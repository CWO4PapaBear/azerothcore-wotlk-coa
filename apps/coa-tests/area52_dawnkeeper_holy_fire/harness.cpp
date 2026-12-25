#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr unsigned DOT=1,SPELL_AURA_PERIODIC_DAMAGE=3,SPELL_AURA_MOD_HOT_PCT=259,SPELL_AURA_SCHOOL_ABSORB=69,SPELL_AURA_MANA_SHIELD=97,SPELL_AURA_ASCENSION_MOD_ABSORB_AMOUNT_PCT=317,UNIT_AURA_TYPE=1,CLASS_PYROMANCER=30,CLASS_CULTIST=31;
template<class T,class U>void AddPct(T&n,U p){n+=n*p/100;}
struct SpellInfo{unsigned Id=0,root=0,SpellFamilyName=0,school=2;SpellInfo const*GetFirstRankSpell()const;unsigned GetSchoolMask()const{return school;}};
struct Manager{std::map<unsigned,SpellInfo>rows;unsigned GetSpellTwinSource(unsigned id)const{return id;}}manager,*sSpellMgr=&manager;
SpellInfo const*SpellInfo::GetFirstRankSpell()const{return &manager.rows.at(root);}
struct Unit;
struct Base{Unit*owner;unsigned type=1;unsigned GetType()const{return type;}Unit*GetUnitOwner()const{return owner;}};
struct AuraEffect{SpellInfo const*m_spellInfo=nullptr;unsigned type=3;int amount=0,misc=0;bool mask=false,affected=true;Base*base=nullptr;Unit*caster=nullptr;SpellInfo const*GetSpellInfo()const{return m_spellInfo;}unsigned GetAuraType()const{return type;}unsigned GetId()const{return m_spellInfo->Id;}int GetMiscValue()const{return misc;}bool HasSpellClassMask()const{return mask;}bool IsAffectedOnSpell(SpellInfo const*)const{return affected;}Base*GetBase()const{return base;}Unit*GetCaster()const{return caster;}int Absorb(int amount);};
struct Unit{std::vector<AuraEffect const*>auras;mutable std::vector<AuraEffect const*>selected;int hotNegative=0,hotPositive=0;unsigned klass=0;bool player=true,realm=false;std::vector<AuraEffect const*>const&GetAuraEffectsByType(unsigned type)const{selected.clear();for(auto*a:auras)if(a->type==type)selected.push_back(a);return selected;}Unit*ToPlayer(){return this;}bool IsPlayer()const{return player;}unsigned getClass()const{return klass;}int GetMaxNegativeAuraModifier(unsigned)const{return hotNegative;}int GetMaxPositiveAuraModifier(unsigned)const{return hotPositive;}template<class F>float GetTotalAuraMultiplier(unsigned type,F filter)const{float n=1;for(auto*a:auras)if(a->type==type&&filter(a))n*=1+a->amount/100.f;return n;}float Healing(unsigned damagetype);};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
namespace Area52MysticRealm{bool profile=true;bool UsesFreePickEngine(){return profile;}}
namespace Area52Dawnkeeper{@HOLYFIRE@}
float Unit::Healing(unsigned damagetype){float TakenTotalMod=1;@HOT@return TakenTotalMod;}
int AuraEffect::Absorb(int amount){Unit* caster=GetCaster();@ABSORB@return amount;}
int main(){manager.rows[14914]={14914,14914};manager.rows[589]={589,589};@SETUP@
Unit target,healer;Base base{&target};SpellInfo shield{17,17};AuraEffect absorb;absorb.type=69;absorb.base=&base;absorb.caster=&healer;absorb.m_spellInfo=&shield;AuraEffect reduction;reduction.type=317;reduction.amount=-20;AuraEffect otherDot;otherDot.m_spellInfo=&manager.rows.at(589);
for(unsigned id:{@IDS@}){AuraEffect fire;fire.m_spellInfo=&manager.rows.at(id);target.auras={&fire};assert(Area52Dawnkeeper::HolyFireActive(&target));assert(std::abs(target.Healing(1)-.7f)<.00001f&&target.Healing(0)==1);for(int amount:{0,1,2,3,99,100,999,1000,10000,100000})assert(absorb.Absorb(amount)==int(float(amount)*.7f));target.auras={&fire,&fire};assert(absorb.Absorb(1000)==700);target.auras={&fire,&reduction};assert(absorb.Absorb(1000)==560);target.hotNegative=-10;target.hotPositive=20;assert(std::abs(target.Healing(1)-.7f*.9f*1.2f)<.00001f);target.hotNegative=target.hotPositive=0;Area52MysticRealm::profile=false;assert(absorb.Absorb(1000)==800&&target.Healing(1)==1);Area52MysticRealm::profile=true;target.auras.clear();assert(absorb.Absorb(1000)==1000&&target.Healing(1)==1);target.auras={&otherDot};assert(absorb.Absorb(1000)==1000);fire.type=69;target.auras={&fire};assert(!Area52Dawnkeeper::HolyFireActive(&target));}
assert(!Area52Dawnkeeper::HolyFireActive(nullptr));AuraEffect fire;fire.m_spellInfo=&manager.rows.at(14914);target.auras={&fire};for(unsigned type:{69u,97u}){absorb.type=type;assert(absorb.Absorb(1000)==700);}absorb.type=10;assert(absorb.Absorb(1000)==1000);absorb.type=69;base.type=2;assert(absorb.Absorb(1000)==1000);
base.type=1;absorb.type=69;target.auras={&reduction};reduction.misc=1;assert(absorb.Absorb(1000)==1000);reduction.misc=2;assert(absorb.Absorb(1000)==800);reduction.mask=true;reduction.affected=false;assert(absorb.Absorb(1000)==1000);healer.realm=true;shield.Id=47753;assert(absorb.Absorb(1000)==1000);healer.realm=false;shield.Id=17;base.type=1;reduction.mask=false;reduction.affected=true;reduction.misc=2;for(int modifier:{-80,-20,0,20,50}){reduction.amount=modifier;target.auras={&fire,&reduction};for(int value=1;value<=10000;++value){float expected=float(value);expected*=1+modifier/100.f;expected*=.7f;assert(absorb.Absorb(value)==int(expected));}}}

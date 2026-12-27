#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using AuraType=unsigned;using SpellGroup=unsigned;
enum{UNIT_AURA_TYPE=0,EFFECT_1=1,SPELL_AURA_MOD_DAMAGE_FROM_CASTER=271,SPELL_AURA_ABILITY_PERIODIC_CRIT=286,SPELL_AURA_OVERRIDE_CLASS_SCRIPTS=112,SPELL_SCHOOL_MASK_SHADOW=32,SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,DISPEL_ENRAGE=9};
struct flag96{std::array<unsigned,3>v{};flag96()=default;flag96(unsigned a,unsigned b,unsigned c):v{a,b,c}{}explicit operator bool()const{return v[0]||v[1]||v[2];}friend bool operator&(flag96 const&a,flag96 const&b){return(a.v[0]&b.v[0])||(a.v[1]&b.v[1])||(a.v[2]&b.v[2]);}};
struct SpellInfo{unsigned Id=0,SpellFamilyName=0,SchoolMask=32,Dispel=0;flag96 SpellFamilyFlags;struct Effect{flag96 SpellClassMask;unsigned ApplyAuraName=0;int MiscValue=0;};std::array<Effect,3>Effects;bool IsAffected(uint32,flag96 const&)const;unsigned GetSchoolMask()const{return SchoolMask;}};
struct Unit;using Player=Unit;
struct Aura{Unit*caster=nullptr;unsigned GetType()const{return 0;}Unit*GetUnitOwner()const{return caster;}};
struct AuraEffect{SpellInfo const*m_spellInfo;unsigned m_effIndex=2,casterGUID=1;Aura*base=nullptr;unsigned GetId()const{return m_spellInfo->Id;}unsigned GetEffIndex()const{return m_effIndex;}unsigned GetAuraType()const{return m_spellInfo->Effects[m_effIndex].ApplyAuraName;}int GetMiscValue()const{return m_spellInfo->Effects[m_effIndex].MiscValue;}int GetAmount()const{return 20;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}Aura*GetBase()const{return base;}Unit*GetCaster()const{return base?base->caster:nullptr;}unsigned GetCasterGUID()const{return casterGUID;}bool IsAffectedOnSpell(SpellInfo const*)const;};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList effects;bool area=true,player=true;unsigned guid=1;Unit*ToPlayer(){return player?this:nullptr;}Unit const*ToPlayer()const{return player?this:nullptr;}unsigned GetGUID()const{return guid;}bool HasAura(unsigned)const{return false;}Unit const*GetCharmerOrOwner()const{return nullptr;}AuraEffectList const&GetAuraEffectsByType(unsigned)const{return effects;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;float Taken(Unit const*caster,SpellInfo const*spellProto)const;};
struct Manager{std::map<unsigned,SpellInfo>rows;bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,unsigned,unsigned,int,std::map<SpellGroup,int>&){return false;}}manager,*sSpellMgr=&manager;
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}}
namespace Area52WrathPetEffects{bool IsOwnedArea52Pet(Unit const*){return false;}bool BloodshedAffectsSpell(AuraEffect const*,SpellInfo const*){return false;}}
namespace Area52TrickShots{bool Owns(Player*){return false;}bool Focused(Player*,SpellInfo const*){return false;}bool Multi(Player*,SpellInfo const*){return false;}}
namespace Area52HunterEpics{bool BeastPeriodicPermission(AuraEffect const*,SpellInfo const*){return false;}bool SpotPermission(AuraEffect const*,SpellInfo const*){return false;}}
namespace Area52BeastCleave{bool PermissionAffectsSpell(AuraEffect const*,SpellInfo const*){return false;}}
namespace Area52FollowupProcs{bool HealingOnly(bool,unsigned){return false;}}
bool Area52FanaticismMarkAffected(Unit const*,SpellInfo const*){return false;}int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
template<class T,class U>void AddPct(T&value,U amount){value+=value*amount/100;}
@FUNCTIONS@
float Unit::Taken(Unit const*caster,SpellInfo const*spellProto)const{float TakenTotalMod=1;@TAKEN@ return TakenTotalMod;}
Unit owner,victim;
void Check(unsigned id,bool expected){auto const&spell=manager.rows.at(id);float value=victim.Taken(&owner,&spell);if(std::abs(value-(expected?1.2f:1.f))>=.00001f)std::fprintf(stderr,"Haunt spell %u expected %d got %f\n",id,expected,value);assert(std::abs(value-(expected?1.2f:1.f))<.00001f);Unit wrong;wrong.guid=2;assert(victim.Taken(&wrong,&spell)==1);assert(victim.Taken(nullptr,&spell)==1);}
int main(){@SETUP@ for(unsigned id:{@HAUNTS@}){Aura aura{&owner};AuraEffect effect{&manager.rows.at(id),2,1,&aura};victim.effects={&effect};@CASES@ auto seed=manager.rows.at(27285);seed.SchoolMask=4;assert(std::abs(victim.Taken(&owner,&seed)-1.2f)<.00001f);seed.SchoolMask=36;assert(std::abs(victim.Taken(&owner,&seed)-1.2f)<.00001f);AuraEffect foreign=effect;foreign.casterGUID=2;victim.effects={&effect,&foreign};assert(std::abs(victim.Taken(&owner,&seed)-1.2f)<.00001f);Unit other;other.guid=2;assert(std::abs(victim.Taken(&other,&seed)-1.2f)<.00001f);victim.effects.clear();assert(victim.Taken(&owner,&seed)==1);}}

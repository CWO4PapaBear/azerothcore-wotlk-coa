#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <functional>
#include <map>
#include <memory>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using AuraType=int;using SpellGroup=int;
@AURA_ENUMS@
constexpr int SPELL_SCHOOL_NORMAL=0,MAX_SPELL_SCHOOL=7,PLAYER_SPELL_CRIT_PERCENTAGE1=0,CR_CRIT_SPELL=10;
constexpr int EFFECT_0=0,EFFECT_1=1,SPELLMOD_RANGE=5,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4;
constexpr unsigned SPELL_ATTR3_SUPPRESS_CASTER_PROCS=1,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=2,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2;
enum WeaponAttackType{BASE_ATTACK,OFF_ATTACK,RANGED_ATTACK,MAX_ATTACK};
enum BaseModGroup{CRIT_PERCENTAGE,OFFHAND_CRIT_PERCENTAGE,RANGED_CRIT_PERCENTAGE};
#define ABORT() std::abort()
struct flag96 {unsigned a,b,c;flag96(unsigned x=0,unsigned y=0,unsigned z=0):a(x),b(y),c(z){}};
struct Effect {int Effect=0,ApplyAuraName=0,EffectIndex=0,BasePoints=0,MiscValue=0;unsigned TriggerSpell=0;flag96 SpellClassMask;};
struct FixtureDuration {uint32 ID=0;int32_t Duration=0;};
struct FixtureDurationStore {FixtureDuration three{27,3000};FixtureDuration const* LookupEntry(uint32 id){assert(id==27);return &three;}} sSpellDurationStore;
struct SpellInfo {
    uint32 SpellFamilyName=0;
    FixtureDuration const* DurationEntry=nullptr;unsigned Id=0,AttributesEx3=0,AttributesEx4=0;std::array<Effect,3>Effects;float Speed=0.0f;uint32 EquippedItemSubClassMask=0;};
bool Area52WindMetadataEnabled=false;
@METADATA@
struct Player;struct AuraEffect;
struct Unit {bool isPlayer=false;float m_baseSpellCritChance=0;using AuraEffectList=std::vector<AuraEffect const*>;std::map<int,AuraEffectList>effects;
 virtual ~Unit()=default;virtual Player*ToPlayer(){return nullptr;}bool IsPlayer()const{return isPlayer;}
 AuraEffectList const&GetAuraEffectsByType(int type)const{static AuraEffectList empty;auto i=effects.find(type);return i==effects.end()?empty:i->second;}
 int32 GetTotalAuraModifier(AuraType first,AuraType second,std::function<bool(AuraEffect const*)>const&predicate=[](AuraEffect const*){return true;})const;
 int32 GetTotalAuraModifier(AuraType,std::function<bool(AuraEffect const*)>const&)const;
 int32 GetTotalAuraModifierByMiscMask(AuraType,uint32)const;
};
struct AuraApplication {Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect {SpellInfo const*info;unsigned index;int GetAmount()const{return info->Effects[index].BasePoints+1;}int GetMiscValue()const{return info->Effects[index].MiscValue;}
 int GetAuraType()const{return info->Effects[index].ApplyAuraName;}unsigned GetEffIndex()const{return index;}unsigned GetId()const{return info->Id;}SpellInfo const*GetSpellInfo()const{return info;}
 void HandleAuraModWeaponCritPercent(AuraApplication const*,uint8,bool)const;void HandleModSpellCritChanceShool(AuraApplication const*,uint8,bool)const;void HandleAuraModCritPct(AuraApplication const*,uint8,bool)const;
};
struct Manager {bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,unsigned,unsigned,int,std::map<SpellGroup,int>&){return false;}}manager,*sSpellMgr=&manager;
@TOTAL@
@SINGLE@
@MASK@
struct Player:Unit {std::array<float,7>crit{};std::array<float,3>weapon{};Player(){isPlayer=true;}Player*ToPlayer()override{return this;}
 float GetSpellCritFromIntellect()const{return 2;}float GetRatingBonusValue(int)const{return .5f;}void SetFloatValue(unsigned school,float value){crit[school]=value;}
 bool CheckAttackFitToAuraRequirement(WeaponAttackType,AuraEffect const*)const{return true;}void SetBaseModFlatValue(BaseModGroup group,float value){weapon[group]=value;}
 void UpdateSpellCritChance(uint32);void UpdateAllSpellCritChances();void UpdateWeaponDependentCritAuras(WeaponAttackType);void UpdateAllWeaponDependentCritAuras();
};
namespace AscensionFreePick {bool Applies(Player const*){return true;}}
@CRIT@
@ALL@
@WEAPON@
@WEAPONS@
@SCHOOL@
@CRITPCT@
@WEAPON_HANDLER@
void install(Player&p,SpellInfo const&info,std::vector<std::unique_ptr<AuraEffect>>&owned){
 for(unsigned i=0;i<3;++i)if (info.Effects[i].Effect&&info.Effects[i].ApplyAuraName){owned.push_back(std::make_unique<AuraEffect>(AuraEffect{&info,i}));p.effects[info.Effects[i].ApplyAuraName].push_back(owned.back().get());}
}
void dispatch(Player&p,std::vector<std::unique_ptr<AuraEffect>>const&owned,bool apply){
 AuraApplication app{&p};for(auto const&effect:owned){if (effect->GetAuraType()==SPELL_AURA_MOD_WEAPON_CRIT_PERCENT)effect->HandleAuraModWeaponCritPercent(&app,1,apply);if (effect->GetAuraType()==SPELL_AURA_MOD_CRIT_PCT)effect->HandleAuraModCritPct(&app,1,apply);if (effect->GetAuraType()==71)effect->HandleModSpellCritChanceShool(&app,1,apply);}
}
std::map<unsigned,SpellInfo>finalInfo;
void check(SpellInfo info,int kind,int rank){
 for(bool enabled:{false,true}){
  SpellInfo current=info;Area52WindMetadataEnabled=enabled;ConfigureArea52WindTalents(&current);
  if (info.Id==16305)assert(current.Effects[2].TriggerSpell==816305);
  Player p;std::vector<std::unique_ptr<AuraEffect>>owned;install(p,current,owned);dispatch(p,owned,true);p.UpdateAllSpellCritChances();p.UpdateAllWeaponDependentCritAuras();
  float expected=kind==0?2*rank:rank;
  assert(p.crit[0]==0);for(unsigned school=1;school<7;++school)assert(p.crit[school]==2.5f+expected);
  for(float weapon:p.weapon)assert(weapon==((kind==1||kind==3||kind==4)?rank:0));
  dispatch(p,owned,true);for(unsigned school=1;school<7;++school)assert(p.crit[school]==2.5f+expected);
  p.effects.clear();dispatch(p,owned,false);p.UpdateAllWeaponDependentCritAuras();for(float weapon:p.weapon)assert(weapon==0);for(unsigned school=1;school<7;++school)assert(p.crit[school]==2.5f);
  if (enabled)finalInfo[current.Id]=current;
 }
}
int main(){
 @SETUP@
 Player p;std::vector<std::unique_ptr<AuraEffect>>owned;
 for(unsigned id:{411002u,16305u,51479u,12712u,954842u})install(p,finalInfo[id],owned);
 dispatch(p,owned,true);p.UpdateAllSpellCritChances();p.UpdateAllWeaponDependentCritAuras();for(unsigned school=1;school<7;++school)assert(p.crit[school]==24.5f);for(float value:p.weapon)assert(value==13);
}

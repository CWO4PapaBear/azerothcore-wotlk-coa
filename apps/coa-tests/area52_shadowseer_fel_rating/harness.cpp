#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <vector>
using uint8=std::uint8_t;using uint16=std::uint16_t;using uint32=std::uint32_t;using int32=std::int32_t;using Stats=unsigned;
@ENUM@
#define MAX_COMBAT_RATING 25
enum{AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,SPELL_AURA_MOD_RATING_FROM_STAT=220,PLAYER_FIELD_COMBAT_RATING_1=0,SPELL_AURA_MOD_HIT_CHANCE=54,SPELL_AURA_ASCENSION_MOD_HIT_CHANCE_ALL_PCT=333,SPELL_AURA_MOD_SPELL_HIT_CHANCE=55,BASE_ATTACK=0,OFF_ATTACK=1,RANGED_ATTACK=2};
struct Player;using Unit=Player;
struct AuraApplication{Unit*unit;Unit*GetTarget()const{return unit;}};
struct AuraEffect{unsigned id,mask;int amount=5;unsigned stat=4;int GetAmount()const{return amount;}unsigned GetMiscValue()const{return mask;}unsigned GetMiscValueB()const{return stat;}void HandleModRatingFromStat(AuraApplication const*,uint8,bool)const;};
template<class T,class U>float CalculatePct(T value,U percent){return value*percent/100.f;}
struct Player{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList effects;bool player=true;std::array<int,25>m_baseRatingValue{};std::array<unsigned,25>ratings{};float spirit=0,m_modMeleeHitChance=0,m_modRangedHitChance=0,m_modSpellHitChance=0;unsigned calls=0;
 bool IsPlayer()const{return player;}Player*ToPlayer(){return player?this:nullptr;}float GetStat(Stats stat)const{return stat==4?spirit:9999;}auto const&GetAuraEffectsByType(unsigned)const{return effects;}void SetUInt32Value(unsigned i,unsigned amount){ratings.at(i)=amount;}bool CanModifyStats()const{return true;}int GetTotalAuraModifier(unsigned,unsigned)const{return 0;}float GetRatingBonusValue(unsigned cr)const{return ratings.at(cr);}float GetRatingMultiplier(unsigned)const{return 1;}
 void ApplyRatingMod(CombatRating cr,int,bool){++calls;UpdateRating(cr);}void UpdateRating(CombatRating);void UpdateMeleeHitChances();void UpdateRangedHitChances();void UpdateSpellHitChances();void UpdateDefenseBonusesMod(){}void UpdateDodgePercentage(){}void UpdateParryPercentage(){}void UpdateBlockPercentage(){}void UpdateCritPercentage(unsigned){}void UpdateAllSpellCritChances(){}void ApplyRatingHaste(unsigned,float){}void UpdateExpertise(unsigned){}void UpdateArmorPenetration(int){}
 void SourceStatChanged(Stats stat){@STATUPDATE@}
};
@FUNCTIONS@
void Check(unsigned id,unsigned mask){Player p;AuraEffect armor{id,mask};AuraApplication app{&p};p.effects={&armor};
 for(float spirit:{0.f,1.f,19.f,20.f,100.f,1000.f}){p.spirit=spirit;armor.HandleModRatingFromStat(&app,1,true);unsigned expected=unsigned(spirit*5/100);for(unsigned cr:{CR_HIT_MELEE,CR_HIT_RANGED,CR_HIT_SPELL})assert(p.ratings[cr]==((mask&(1u<<cr))?expected:0));assert(p.m_modSpellHitChance==expected);assert(p.m_modMeleeHitChance==(id==28176?expected:0));assert(p.m_modRangedHitChance==(id==28176?expected:0));}
 p.spirit=200;p.SourceStatChanged(4);assert(p.m_modSpellHitChance==10);unsigned calls=p.calls;p.SourceStatChanged(3);assert(p.calls==calls);armor.HandleModRatingFromStat(&app,0,true);assert(p.calls==calls);p.player=false;armor.HandleModRatingFromStat(&app,1,true);assert(p.calls==calls);p.player=true;
 p.effects.clear();armor.HandleModRatingFromStat(&app,1,false);assert(!p.m_modSpellHitChance&&!p.m_modMeleeHitChance&&!p.m_modRangedHitChance);p.m_baseRatingValue[CR_HIT_SPELL]=7;armor.HandleModRatingFromStat(&app,1,false);assert(p.m_modSpellHitChance==7);p.m_baseRatingValue[CR_HIT_SPELL]=-10;armor.HandleModRatingFromStat(&app,1,false);assert(!p.m_modSpellHitChance);
}
int main(){@CASES@}

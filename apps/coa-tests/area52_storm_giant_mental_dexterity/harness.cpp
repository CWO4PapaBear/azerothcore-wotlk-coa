#include <array>
#include <cassert>
#include <cstdint>
#include <vector>
using uint8=std::uint8_t;using uint16=std::uint16_t;using uint32=std::uint32_t;using int32=std::int32_t;
@ENUMS@
constexpr int EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,SPELL_AURA_DUMMY=4,SPELL_AURA_MOD_RATING_FROM_STAT=220;
constexpr int MAX_COMBAT_RATING=25,MAX_STATS=5;
constexpr int SPELL_AURA_PROC_TRIGGER_SPELL=42,SPELL_AURA_PERIODIC_DUMMY=226;
constexpr unsigned AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,PLAYER_FIELD_COMBAT_RATING_1=0;
struct Effect {int ApplyAuraName=0,BasePoints=0,MiscValue=0,MiscValueB=0,Amplitude=0,TriggerSpell=0;};
struct SpellInfo {uint32 Id=0;std::array<Effect,3>Effects;};
@METADATA@
struct Player;
struct Unit {virtual ~Unit()=default;virtual bool IsPlayer()const{return false;}virtual Player*ToPlayer(){return nullptr;}};
struct AuraApplication {Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect {
 Effect effect;
 int GetMiscValue()const{return effect.MiscValue;}int GetMiscValueB()const{return effect.MiscValueB;}
 int GetAmount()const{return effect.BasePoints+1;}
 void HandleModRatingFromStat(AuraApplication const*,uint8,bool)const;
};
using AuraEffectList=std::vector<AuraEffect const*>;
template<class T>float CalculatePct(T value,int amount){return float(value)*amount/100;}
struct Player:Unit {
 std::array<int,MAX_COMBAT_RATING>m_baseRatingValue{},values{};std::array<int,MAX_STATS>stats{};
 AuraEffectList effects;
 bool IsPlayer()const override{return true;}Player*ToPlayer()override{return this;}
 AuraEffectList const&GetAuraEffectsByType(int)const{return effects;}
 int GetStat(Stats s)const{return stats[s];}
 void SetUInt32Value(uint16 cr,uint32 value){values[cr]=value;}
 void UpdateRating(CombatRating);
 void ApplyRatingMod(CombatRating cr,int,bool){UpdateRating(cr);}
};
@RATING@
@HANDLER@
void check(SpellInfo info,int rank){
 ApplyAscensionDummyFixShamanContracts(&info);
 assert(info.Effects[0].ApplyAuraName==220&&info.Effects[0].MiscValueB==STAT_INTELLECT);
 for (int intellect:{0,101,500,5000})for (int agility:{0,199,800}){
  Player p;AuraApplication app{&p};p.stats[STAT_INTELLECT]=intellect;p.stats[STAT_AGILITY]=agility;
  std::array<AuraEffect,3>effects;
  for (int i=0;i<3;++i){effects[i].effect=info.Effects[i];if(effects[i].effect.ApplyAuraName==220)p.effects.push_back(&effects[i]);}
  for(auto effect:p.effects)effect->HandleModRatingFromStat(&app,1,true);
  for(auto cr:{CR_HIT_MELEE,CR_HIT_RANGED,CR_HIT_SPELL})assert(p.values[cr]==int(intellect*5.f*rank/100));
  assert(p.values[CR_CRIT_MELEE]==(rank==3?int(intellect*0.1f):0));
  assert(p.values[CR_CRIT_SPELL]==(rank==3?int(agility*0.1f):0));
  assert(!p.values[CR_CRIT_RANGED]&&!p.values[CR_DODGE]);
  p.effects.clear();for(auto const& effect:effects)if(effect.effect.ApplyAuraName==220)effect.HandleModRatingFromStat(&app,1,false);
  for(auto amount:p.values)assert(!amount);
  p.values[CR_HIT_MELEE]=123;effects[0].HandleModRatingFromStat(&app,0,true);assert(p.values[CR_HIT_MELEE]==123);
  Unit npc;AuraApplication npcApp{&npc};effects[0].HandleModRatingFromStat(&npcApp,1,true);
 }
}
int main(){@SETUP@}

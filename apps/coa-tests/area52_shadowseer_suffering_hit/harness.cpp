#include <cassert>
#include <cstdint>
#include <cmath>
#include <vector>
#include <array>
using uint32=uint32_t;using int32=int32_t;using uint8=uint8_t;using WeaponAttackType=int;
constexpr int RANGED_ATTACK=2,OFF_ATTACK=1,CURRENT_MELEE_SPELL=0,SPELL_ATTR7_NO_ATTACK_MISS=1,EFFECT_1=1,SPELL_AURA_ASCENSION_MOD_OFFHAND_HIT_CHANCE=1,SPELLMOD_RESIST_MISS_CHANCE=1,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,SPELL_AURA_MOD_HIT_CHANCE=54,SPELL_AURA_ASCENSION_MOD_HIT_CHANCE_ALL_PCT=999,CR_HIT_MELEE=0,CR_HIT_RANGED=1;
struct SpellInfo{bool noMiss=false;bool HasAttribute(int)const{return noMiss;}};struct AuraEffect;struct Spell{bool IsNextMeleeSwingSpell(){return false;}};
struct Unit{bool player=false;float m_modMeleeHitChance=0,m_modRangedHitChance=0,other=0;int hitAura=0;std::array<Spell*,1>m_currentSpells{};bool HasAura(unsigned)const{return false;}AuraEffect const*GetAuraEffect(unsigned,unsigned)const{return nullptr;}bool HasOffhandWeaponForAttack()const{return false;}float GetUnitMissChance(int)const{return 5;}bool IsPlayer()const{return player;}Unit const*ToPlayer()const{return player?this:nullptr;}Unit*ToPlayer(){return player?this:nullptr;}bool HasActiveSpell(unsigned)const{return false;}int GetTotalAuraModifier(int)const{return 0;}int GetTotalAuraModifier(int,int)const{return hitAura;}float GetRatingBonusValue(int){return other;}unsigned getLevelForTarget(Unit const*)const{return 80;}Unit*GetSpellModOwner()const{return nullptr;}void ApplySpellMod(unsigned,int,float&){}float MeleeSpellMissChance(Unit const*,int,int32,uint32)const;void UpdateMeleeHitChances();void UpdateRangedHitChances();};using Player=Unit;
bool IsClassicPlusCombat(Unit const*,Unit const*){return false;}namespace ClassicPlusCombat{float CreatureMissChance(float n,int,unsigned){return n;}float IgnoredHitChance(float,int){return 0;}}namespace AscensionFreePick{bool Applies(Unit const*){return true;}}
struct Manager{SpellInfo info;SpellInfo const*GetSpellInfo(unsigned){return &info;}}manager;auto*sSpellMgr=&manager;
struct AuraApplication{Unit*u;Unit*GetTarget()const{return u;}};struct AuraEffect{unsigned id;int amount;int GetAmount()const{return amount;}void HandleModHitChance(AuraApplication const*,uint8,bool)const;};
@NATIVE@
void Run(unsigned id,int amount){for(bool player:{false,true})for(float other:{0.f,2.f}){Unit u,victim;u.player=player;u.other=other;u.m_modMeleeHitChance=u.m_modRangedHitChance=other;AuraApplication a{&u};AuraEffect e{id,amount};e.HandleModHitChance(&a,0,true);assert(u.m_modMeleeHitChance==other);u.hitAura=amount;e.HandleModHitChance(&a,1,true);for(int type:{0,1,2})for(unsigned spell:{0u,1u}){assert(std::abs(u.MeleeSpellMissChance(&victim,type,0,spell)-(15-other))<.001f);}u.hitAura=0;e.HandleModHitChance(&a,1,false);for(int type:{0,1,2})assert(std::abs(u.MeleeSpellMissChance(&victim,type,0,0)-(5-other))<.001f);manager.info.noMiss=true;assert(u.MeleeSpellMissChance(&victim,0,0,1)==0);manager.info.noMiss=false;}}
int main(){@CASES@}

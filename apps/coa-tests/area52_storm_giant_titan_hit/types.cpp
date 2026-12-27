
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using int32=std::int32_t;
enum WeaponAttackType{BASE_ATTACK,OFF_ATTACK,RANGED_ATTACK};
constexpr int SPELL_ATTR7_NO_ATTACK_MISS=1,SPELLMOD_RESIST_MISS_CHANCE=2,CURRENT_MELEE_SPELL=0,EFFECT_1=1,SPELL_AURA_ASCENSION_MOD_OFFHAND_HIT_CHANCE=356;
struct SpellInfo{bool noMiss=false;bool HasAttribute(int)const{return noMiss;}};
struct Manager{SpellInfo info;SpellInfo const* GetSpellInfo(uint32)const{return &info;}} manager;
Manager* sSpellMgr=&manager;
struct AuraEffect{int amount=0;int GetAmount()const{return amount;}};
struct Spell{bool next=false;bool IsNextMeleeSwingSpell()const{return next;}};
struct Player;
struct Unit{
 bool player=false,realm=true,classic=false,owned=false,offhand=true,wall=false,barrier=false;
 float baseMiss=5,m_modMeleeHitChance=0,m_modRangedHitChance=0,spellmod=0;int offhandHit=0;AuraEffect aura;Spell* m_currentSpells[1]={nullptr};
 bool IsPlayer()const{return player;}Player const* ToPlayer()const;Player* GetSpellModOwner()const;
 bool HasAura(uint32 id)const{assert(id==806295);return wall;}
 AuraEffect const* GetAuraEffect(uint32 id,int index)const{assert(id==560032&&index==1);return barrier?&aura:nullptr;}
 float GetUnitMissChance(WeaponAttackType)const{return baseMiss;}
 bool HasOffhandWeaponForAttack()const{return offhand;}
 int GetTotalAuraModifier(int id)const{assert(id==356);return offhandHit;}
 int getLevelForTarget(Unit const*)const{return 80;}
 float MeleeSpellMissChance(Unit const*,WeaponAttackType,int32,uint32)const;
};
struct Player:Unit{Player(){player=true;}bool HasActiveSpell(uint32 id)const{assert(id==46917);return owned;}void ApplySpellMod(uint32,int kind,float& value){assert(kind==2);value+=spellmod;}};
Player const* Unit::ToPlayer()const{return player?static_cast<Player const*>(this):nullptr;}
Player* Unit::GetSpellModOwner()const{return player?const_cast<Player*>(static_cast<Player const*>(this)):nullptr;}
namespace AscensionFreePick{bool Applies(Player const* p){return p&&p->realm;}}
bool IsClassicPlusCombat(Unit const* p,Unit const*){return p->classic;}
namespace ClassicPlusCombat{float CreatureMissChance(float base,int diff,int){return base+diff*.1f;}float IgnoredHitChance(float,int){return 0;}}


#include <algorithm>
#include "AscensionHeroClass.h"
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <map>
#include <set>
#include <utility>
using uint32=unsigned;using uint8=unsigned char;using int8=signed char;using int32=int;using namespace std::chrono_literals;
@ENUMS@
@CONSTANTS@
constexpr unsigned REBORN_CREATURE_OFFSET=1100000;constexpr int BASE_ATTACK_TIME=2000,CONFIG_ALLOWS_RANK_MOD_FOR_PET_HEALTH=0,RATE_XP_PET_NEXT_LEVEL=0,EFFECT_2=2;
#define ASSERT assert
#define LOG_ERROR(...) ((void)0)
@STOCK@
struct CreatureTemplate{unsigned Entry=0,family=0,unit_class=1,rank=0,dmgschool=0,BaseAttackTime=2000,expansion=2;float ModHealth=1,ModMana=1;std::array<int,7>resistance{};};
struct PetLevelInfo{unsigned health=0,mana=0,armor=0;std::array<unsigned,5>stats{};float min_dmg=0,max_dmg=0;};
struct CreatureBaseStats{unsigned BaseHealth[3]{100,100,100},BaseMana=100;};
struct Manager{std::map<unsigned,CreatureTemplate>templates;std::map<std::pair<unsigned,unsigned>,PetLevelInfo>levels;CreatureBaseStats fallback;PetLevelInfo const*GetPetLevelInfo(unsigned entry,unsigned level){auto i=levels.find({entry,level});return i==levels.end()?nullptr:&i->second;}CreatureBaseStats const*GetCreatureBaseStats(unsigned,unsigned){return &fallback;}unsigned GetXPForLevel(unsigned){return 100;}}manager;auto*sObjectMgr=&manager;
struct World{bool rankHealth=false;bool getBoolConfig(int){return rankHealth;}float getRate(int){return 1;}}world;auto*sWorld=&world;
struct SpellInfo{struct Effect{int CalcValue()const{return 0;}}Effects[3];};struct AuraEffect{SpellInfo info;SpellInfo const*GetSpellInfo()const{return &info;}void SetAmount(int){}};struct Aura{AuraEffect effect;AuraEffect*GetEffect(unsigned){return &effect;}};
extern bool Enabled;
struct Unit{unsigned level=1,cls=CLASS_HERO;bool player=true;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}bool IsClass(Classes c,ClassContext context){if (player&&Enabled&&cls==CLASS_HERO)if (auto answer=AscensionHeroClass::Answer(uint8(c),uint8(context),[](uint32){return false;}))return *answer;return cls==unsigned(c);}unsigned getClass()const{return cls;}unsigned getRace(){return 1;}unsigned GetGUID(){return 1;}unsigned GetLevel(){return level;}unsigned GetDisplayId(){return 1;}float GetTotalAttackPowerValue(WeaponAttackType){return 100;}AuraEffect*GetAuraEffect(unsigned,unsigned,unsigned,unsigned){return nullptr;}};using Player=Unit;
bool Enabled=true;@APPLIES@
bool area52Active=true;namespace AscensionFreePick{bool Applies(Player*p){return p&&area52Active&&p->getClass()==CLASS_HERO;}}
struct Guardian;
struct Scripts{void OnPlayerBeforeGuardianInitStatsForLevel(Player*,Guardian*,CreatureTemplate const*,PetType&);void OnInitStatsForLevel(Guardian*,unsigned){}void OnPlayerAfterGuardianInitStatsForLevel(Player*,Guardian*){}}scripts;auto*sScriptMgr=&scripts;
struct Guardian:Unit
{
 Unit*owner=nullptr;unsigned entry=0;bool pet=false,despawned=false,canModify=false,full=false;PetType stored=SUMMON_PET;unsigned m_unitTypeMask=0;unsigned health=0,mana=0;std::array<float,5>createStats{};std::map<std::pair<unsigned,unsigned>,float>modifiers;std::array<unsigned,3>times{};std::array<float,2>weapon{};std::set<unsigned>auras;int updates=0,school=-1;float speed=0;
 Guardian(){player=false;}bool InitStatsForLevel(uint8);CreatureTemplate const*GetCreatureTemplate(){return &manager.templates.at(entry);}void SetLevel(unsigned n){level=n;}void SetCanModifyStats(bool v){canModify=v;}Unit*GetOwner(){return owner;}void DespawnOrUnsummon(std::chrono::seconds){despawned=true;}bool IsPet(){return pet;}Guardian*ToPet(){return this;}PetType getPetType(){return stored;}bool IsHunterPet(){return m_unitTypeMask&UNIT_MASK_HUNTER_PET;}unsigned GetEntry(){return entry;}
 void SetSpeed(UnitMoveType,float v){speed=v;}void SetMeleeDamageSchool(SpellSchools v){school=v;}void SetStatFlatModifier(UnitMods m,UnitModifierFlatType t,float v){modifiers[{m,t}]=v;}void SetAttackTime(WeaponAttackType t,unsigned v){times[t]=v;}void SetFloatValue(unsigned,float){}void SetObjectScale(float){}float GetNativeObjectScale(){return 1;}float _GetHealthMod(unsigned){return 1.25f;}
 void SetCreateHealth(unsigned v){health=v;}void SetCreateMana(unsigned v){mana=v;}unsigned GetCreateHealth(){return health;}unsigned GetCreateMana(){return mana;}void SetCreateStat(Stats i,float v){createStats[i]=v;}void SetBaseWeaponDamage(WeaponAttackType,WeaponDamageRange i,float v){weapon[i]=v;}void SetUInt32Value(unsigned,unsigned){}Aura*AddAura(unsigned id,Guardian*){auras.insert(id);static Aura a;return &a;}void CastSpell(Guardian*,unsigned,bool,void*,void*,unsigned){}void SetDisplayId(unsigned){}void SetReactState(ReactStates){}unsigned GetMaxPower(Powers){return mana;}void SetPower(Powers,unsigned){}bool UpdateAllStats(){++updates;return true;}void SetFullHealth(){full=true;}
};
@HOOK@
@NATIVE@
int main()
{
 @SETUP@
 for (auto const&[key,row]:manager.levels)
 {
  auto [entry,level]=key;Unit owner;owner.level=level;Guardian pet;pet.owner=&owner;pet.entry=entry;pet.pet=entry!=19668;assert(pet.InitStatsForLevel(level));assert(pet.canModify&&pet.level==level&&pet.health==row.health&&pet.mana==row.mana&&pet.full&&pet.updates==1);assert(pet.modifiers.at({UNIT_MOD_ARMOR,BASE_VALUE})==float(row.armor?row.armor:level*50));for (unsigned stat=0;stat<5;++stat)assert(pet.createStats[stat]==row.stats[stat]);assert(pet.times[0]==manager.templates.at(entry).BaseAttackTime&&pet.times[1]==manager.templates.at(entry).BaseAttackTime&&pet.times[2]==2000);assert(pet.school==int(manager.templates.at(entry).dmgschool));
  if (entry==19668){assert(pet.weapon[0]==level*1.5f&&pet.weapon[1]==level*3.5f);assert(pet.auras==std::set<unsigned>({32233,61017,35661,35662,35663,35664}));}else{assert(pet.weapon[0]==row.min_dmg&&pet.weapon[1]==row.max_dmg&&pet.speed==1.15f);}
 }
 Unit owner;Guardian missing;missing.entry=19668;assert(!missing.InitStatsForLevel(80)&&missing.despawned&&!missing.updates);
 Enabled=false;owner.cls=CLASS_WARLOCK;Guardian legacy;legacy.entry=1860;legacy.pet=true;legacy.owner=&owner;assert(legacy.InitStatsForLevel(80));assert(legacy.weapon[0]==manager.levels.at({1860,80}).min_dmg);
 world.rankHealth=true;Enabled=true;owner.cls=CLASS_HERO;Guardian ranked;ranked.entry=1863;ranked.pet=true;ranked.owner=&owner;assert(ranked.InitStatsForLevel(80));assert(ranked.health==unsigned(manager.levels.at({1863,80}).health*1.25f));
 world.rankHealth=false;Enabled=true;owner.cls=CLASS_HERO;area52Active=false;Guardian otherRealm;otherRealm.entry=19668;otherRealm.owner=&owner;assert(otherRealm.InitStatsForLevel(80)&&otherRealm.times[0]==2000);area52Active=true;
 manager.templates[8996]=manager.templates.at(19668);manager.templates[8996].Entry=8996;Guardian unrelated;unrelated.entry=8996;unrelated.owner=&owner;assert(unrelated.InitStatsForLevel(80)&&unrelated.times[0]==2000);
 owner.player=false;Guardian npc; npc.entry=19668;npc.owner=&owner;assert(npc.InitStatsForLevel(80)&&npc.times[0]==1500);

}

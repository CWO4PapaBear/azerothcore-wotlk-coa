#include <array>
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;using int32=std::int32_t;using Powers=int;using SpellCastResult=int;
constexpr int SPELL_CAST_OK=0,SPELL_FAILED_CASTER_AURASTATE=1,SPELL_FAILED_UNKNOWN=2,SPELL_FAILED_NO_POWER=3,CHEAT_POWER=1,POWER_HEALTH=-2,POWER_RUNE=5,MAX_POWERS=7,DUNGEON_DIFFICULTY_NORMAL=0;
#define LOG_ERROR(...) ((void)0)
struct Map{int GetDifficulty()const{return 0;}};struct Creature{bool IsCharmedOwnedByPlayerOrPlayer()const{return false;}int GetMapId()const{return 0;}Map const* GetMap()const{return nullptr;}};
namespace DungeonHealth{bool IsVanillaDungeon(int){return false;}}
struct Player{std::array<uint32,7>power{};bool IsPlayer(){return true;}Player* ToPlayer(){return this;}Creature const* ToCreature(){return nullptr;}bool GetCommandStatus(int){return false;}uint32 GetHealth(){return 100;}uint32 GetPower(Powers p){return power[p];}};
struct SpellInfo{uint32 Id;int PowerType;uint32 RuneCostID=0;};struct Spell{void* m_CastItem=nullptr;Player* m_caster;SpellInfo const* m_spellInfo;int32 m_powerCost;SpellCastResult CheckRuneCost(uint32){return 0;}SpellCastResult CheckPower();};
@CHECK@
int main(){struct Case{uint32 id;int power,percentage;};for(Case c:std::array<Case,3>{{@CASES@}}){Player p;SpellInfo info{c.id,c.power};Spell spell{nullptr,&p,&info,c.percentage*10};for(uint32 energy:{0u,1u,100u}){p.power[3]=energy;p.power[0]=spell.m_powerCost;assert(spell.CheckPower()==SPELL_CAST_OK);p.power[0]=spell.m_powerCost-1;assert(spell.CheckPower()==SPELL_FAILED_NO_POWER);}}}

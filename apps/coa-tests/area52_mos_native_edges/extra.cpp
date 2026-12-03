#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
using uint32=std::uint32_t;using int32=std::int32_t;
struct flag96{std::array<uint32,3>v;flag96(uint32 a=0,uint32 b=0,uint32 c=0):v{a,b,c}{}explicit operator bool()const{return v[0]||v[1]||v[2];}flag96 operator&(flag96 b)const{return {v[0]&b.v[0],v[1]&b.v[1],v[2]&b.v[2]};}};
struct SpellInfo{uint32 SpellFamilyName=8;flag96 SpellFamilyFlags;uint32 AttributesEx3=0;bool IsAffected(uint32,flag96 const&)const;bool IsAffectedBySpellMods()const;};
constexpr uint32 SPELL_ATTR3_IGNORE_CASTER_MODIFIERS=0x20000000;
@AFFECT@
@MODS@
struct Player{bool area=true,cheat=false;Player*ToPlayer(){return this;}bool GetCommandStatus(int){return cheat;}void ApplySpellMod(uint32,int,int32&){} };
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
using Milliseconds=std::chrono::milliseconds;using TimePoint=std::chrono::steady_clock::time_point;
constexpr int UNIT_AURA_TYPE=1,CHEAT_COOLDOWN=1,SPELLMOD_DURATION=1;
struct SpellProcEntry{Milliseconds Cooldown{5000};};
struct Aura{Player*owner;uint32 id=979750;TimePoint m_procCooldown{};int GetType()const{return 1;}Player*GetUnitOwner()const{return owner;}uint32 GetId()const{return id;}bool IsProcOnCooldown(TimePoint)const;void AddProcCooldown(TimePoint);void AddProcCooldown(SpellProcEntry const*,TimePoint);};
@COOLDOWN@
@SET@
@ADD@
struct Recipient{bool creature=false,totem=false,player=false,cc=false,root=false;bool IsCreature(){return creature;}Recipient*ToCreature(){return this;}bool IsTotem(){return totem;}bool IsPlayer(){return player;}bool HasBreakableByDamageCrowdControlAura(){return cc;}bool HasUnitState(int){return root;}};
constexpr unsigned UNIT_STATE_CONTROLLED=1,UNIT_STATE_ROOT=2;
bool excluded(uint32 id,Player*caster,Recipient*target){struct Info{uint32 Id;}info{id};auto*m_spellInfo=&info;@FILTER@
        return false;}
int main(){@MASKTESTS@
Player player;Aura aura{&player};SpellProcEntry proc;TimePoint now{Milliseconds{1000}};assert(!aura.IsProcOnCooldown(now));aura.AddProcCooldown(&proc,now);assert(aura.IsProcOnCooldown(now));assert(aura.IsProcOnCooldown(now+Milliseconds{4999}));assert(!aura.IsProcOnCooldown(now+Milliseconds{5000}));aura.AddProcCooldown(&proc,now+Milliseconds{5000});assert(aura.IsProcOnCooldown(now+Milliseconds{9999}));assert(!aura.IsProcOnCooldown(now+Milliseconds{10000}));Player second;Aura other{&second};assert(!other.IsProcOnCooldown(now));player.cheat=true;assert(!aura.IsProcOnCooldown(now));player.cheat=false;
Recipient target;assert(!excluded(983921,&player,&target));target.creature=true;target.totem=true;assert(excluded(983921,&player,&target));assert(!excluded(999,&player,&target));target.totem=false;target.cc=true;assert(!excluded(983921,&player,&target));target.player=true;target.creature=false;assert(excluded(983921,&player,&target));target.cc=false;target.root=true;assert(excluded(983921,&player,&target));player.area=false;assert(!excluded(983921,&player,&target));
}

from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/SpellEffects.cpp').read_text()
code=r'''
#include <cassert>
#include <cstdint>
#include <chrono>
using namespace std::chrono_literals;
using uint32=std::uint32_t;using SpellEffIndex=int;
enum {SPELL_EFFECT_HANDLE_HIT=1,SPELL_EFFECT_HANDLE_HIT_TARGET=2,SUMMON_PET=1,UNIT_DYNFLAG_NONE=0,UNIT_FLAG_SKINNABLE=1,UNIT_STATE_ALL_STATE=255,UNIT_STATE_POSSESSED=16,PET_SAVE_AS_CURRENT=0,PET_SAVE_NOT_IN_SLOT=3};
constexpr float PET_FOLLOW_DIST=1;
enum class DeathState{Alive};
struct Player;struct Pet;
struct Unit{virtual ~Unit()=default;virtual Player* ToPlayer(){return nullptr;}virtual bool IsPet(){return false;}virtual Pet* ToPet(){return nullptr;}};
struct Charm{bool stay=true,follow=true;void SetIsAtStay(bool v){stay=v;}void SetIsFollowing(bool v){follow=v;}};
struct Pet:Unit{bool alive=false;int hp=0,max=1000,saves=0,removed=0,teleports=0,display=0;Charm charm;bool IsPet()override{return true;}Pet* ToPet()override{return this;}bool IsAlive(){return alive;}float GetCombatReach(){return 1;}float GetFollowAngle(){return 0;}void NearTeleportTo(float,float,float,float){++teleports;}void Relocate(float,float,float,float){}void ReplaceAllDynamicFlags(int){}void RemoveUnitFlag(int){}void setDeathState(DeathState){alive=true;}void ClearUnitState(uint32){}int CountPctFromMaxHealth(int p){return max*p/100;}void SetHealth(int v){hp=v;}int GetNativeDisplayId(){return 77;}void SetDisplayId(int v){display=v;}Charm* GetCharmInfo(){return &charm;}void SavePetToDB(int m){assert(m==PET_SAVE_AS_CURRENT);++saves;}void Remove(int m){assert(m==PET_SAVE_NOT_IN_SLOT);++removed;}};
struct Player:Unit{Pet* pet=nullptr;int summons=0,pct=0;Player* ToPlayer()override{return this;}Pet* GetPet(){return pet;}void SummonPet(int entry,float,float,float,float,int,std::chrono::milliseconds,int p){assert(entry==0);++summons;pct=p;}void GetClosePoint(float& x,float& y,float& z,float,float,float){x=y=z=0;}float GetOrientation(){return 0;}};
struct Spell{int effectHandleMode=1,damage=15,logs=0;Unit* m_caster;Unit* unitTarget=nullptr;void ExecuteLogEffectUnsummonObject(int,Pet*){++logs;}void EffectResurrectPet(SpellEffIndex);void EffectDismissPet(SpellEffIndex);};
@REVIVE@
@DISMISS@
int main(){Player p;Pet pet;Spell s;s.m_caster=&p;s.EffectResurrectPet(0);assert(p.summons==1&&p.pct==15);p.pet=&pet;s.EffectResurrectPet(0);assert(pet.alive&&pet.hp==150&&pet.saves==1&&pet.teleports==1&&pet.display==77&&!pet.charm.stay&&!pet.charm.follow);s.EffectResurrectPet(0);assert(pet.saves==1);pet.alive=false;s.damage=-1;s.EffectResurrectPet(0);assert(!pet.alive&&pet.saves==1);s.damage=15;s.effectHandleMode=2;s.EffectResurrectPet(0);assert(!pet.alive);s.unitTarget=&pet;s.EffectDismissPet(0);assert(pet.removed==1&&s.logs==1);s.unitTarget=&p;s.EffectDismissPet(0);assert(pet.removed==1);s.unitTarget=nullptr;s.EffectDismissPet(0);assert(pet.removed==1);}
'''.replace('@REVIVE@',block(s,'void Spell::EffectResurrectPet(')).replace('@DISMISS@',block(s,'void Spell::EffectDismissPet('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native revive and dismiss effects: saved summon requests 15 percent health, active dead pet revives at 15 percent max health and saves current, repeat alive/negative/wrong mode no-op; dismiss stores unslotted. Load eligibility and dead-target cast rejection are separate gates.')

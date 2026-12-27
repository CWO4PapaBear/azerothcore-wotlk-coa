from pathlib import Path
import subprocess,tempfile,json,os
root=Path(__file__).resolve().parents[3]
def extract(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
functions='\n'.join(extract(s,key) for key in ['bool Aura::IsProcOnCooldown(', 'void Aura::AddProcCooldown(TimePoint cooldownEnd)', 'void Aura::AddProcCooldown(SpellProcEntry const*'])
code=r'''#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
using uint32=std::uint32_t;using int32=std::int32_t;
using Milliseconds=std::chrono::milliseconds;using TimePoint=std::chrono::steady_clock::time_point;
enum{UNIT_AURA_TYPE=1,CHEAT_COOLDOWN=1,SPELLMOD_DURATION=1};
struct Player {bool cheat=false,isPlayer=true;Player* ToPlayer(){return isPlayer?this:nullptr;}bool GetCommandStatus(unsigned){return cheat;}void ApplySpellMod(unsigned,unsigned,int&) {}};
namespace AscensionFreePick {bool Applies(Player const*){return true;}}
struct SpellProcEntry {Milliseconds Cooldown{15000};};
struct Aura {unsigned id=34935;Player owner;TimePoint m_procCooldown{};unsigned GetType()const{return UNIT_AURA_TYPE;}Player* GetUnitOwner()const{return const_cast<Player*>(&owner);}unsigned GetId()const{return id;}bool IsProcOnCooldown(TimePoint)const;void AddProcCooldown(TimePoint);void AddProcCooldown(SpellProcEntry const*,TimePoint);};
@FUNCTIONS@
int main(){for(unsigned id:{827790u}){Aura aura;aura.id=id;SpellProcEntry entry;TimePoint now{Milliseconds(100000)};assert(!aura.IsProcOnCooldown(now));aura.AddProcCooldown(&entry,now);assert(aura.IsProcOnCooldown(now));assert(aura.IsProcOnCooldown(now+Milliseconds(14999)));assert(!aura.IsProcOnCooldown(now+Milliseconds(15000)));assert(!aura.IsProcOnCooldown(now+Milliseconds(15001)));aura.owner.cheat=true;assert(!aura.IsProcOnCooldown(now));aura.owner.cheat=false;aura.AddProcCooldown(now+Milliseconds(12000));assert(aura.IsProcOnCooldown(now+Milliseconds(11999)));assert(!aura.IsProcOnCooldown(now+Milliseconds(12000)));}}
'''.replace('@FUNCTIONS@',functions)

with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native Holy Reach15sec aura proc cooldown boundary/cheat/rearm.')

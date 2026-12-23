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
struct SpellProcEntry {Milliseconds Cooldown{8000};};
struct Aura {unsigned id=34935;Player owner;TimePoint m_procCooldown{};unsigned GetType()const{return UNIT_AURA_TYPE;}Player* GetUnitOwner()const{return const_cast<Player*>(&owner);}unsigned GetId()const{return id;}bool IsProcOnCooldown(TimePoint)const;void AddProcCooldown(TimePoint);void AddProcCooldown(SpellProcEntry const*,TimePoint);};
@FUNCTIONS@
int main(){for(unsigned id:{34935u,34938u,34939u}){Aura aura;aura.id=id;SpellProcEntry entry;TimePoint now{Milliseconds(100000)};assert(!aura.IsProcOnCooldown(now));aura.AddProcCooldown(&entry,now);assert(aura.IsProcOnCooldown(now));assert(aura.IsProcOnCooldown(now+Milliseconds(7999)));assert(!aura.IsProcOnCooldown(now+Milliseconds(8000)));assert(!aura.IsProcOnCooldown(now+Milliseconds(8001)));aura.owner.cheat=true;assert(!aura.IsProcOnCooldown(now));aura.owner.cheat=false;aura.AddProcCooldown(now+Milliseconds(12000));assert(aura.IsProcOnCooldown(now+Milliseconds(11999)));assert(!aura.IsProcOnCooldown(now+Milliseconds(12000)));}}
'''.replace('@FUNCTIONS@',functions)
pos=code.rfind('}');code=code[:pos]+"for(unsigned id:{20101u,20102u,20103u}){Aura aura;aura.id=id;SpellProcEntry entry;entry.Cooldown=Milliseconds(5000);TimePoint now{Milliseconds(100000)};aura.AddProcCooldown(&entry,now);assert(aura.IsProcOnCooldown(now+Milliseconds(4999)));assert(!aura.IsProcOnCooldown(now+Milliseconds(5000)));assert(!aura.IsProcOnCooldown(now+Milliseconds(5001)));}"+code[pos:]
scope=Path(os.environ['SHADOWSEER_SCOPE']);pact=next(line.split('\t') for line in (scope/'sql/proc.tsv').read_text().splitlines() if line.split('\t')[0]=='53646');assert int(pact[14])==20000
pos=code.rfind('}');code=code[:pos]+'{Aura aura;aura.id=53646;aura.owner.isPlayer=false;SpellProcEntry entry;entry.Cooldown=Milliseconds(20000);TimePoint now{Milliseconds(100000)};aura.AddProcCooldown(&entry,now);assert(aura.IsProcOnCooldown(now+Milliseconds(19999)));assert(!aura.IsProcOnCooldown(now+Milliseconds(20000)));assert(!aura.IsProcOnCooldown(now+Milliseconds(20001)));aura.owner.cheat=true;assert(aura.IsProcOnCooldown(now));}'+code[pos:]

pos=code.rfind('}');code=code[:pos]+'{Aura aura;aura.id=817323;SpellProcEntry entry;entry.Cooldown=Milliseconds(15000);TimePoint now{Milliseconds(100000)};aura.AddProcCooldown(&entry,now);assert(aura.IsProcOnCooldown(now));assert(aura.IsProcOnCooldown(now+Milliseconds(14999)));assert(!aura.IsProcOnCooldown(now+Milliseconds(15000)));assert(!aura.IsProcOnCooldown(now+Milliseconds(15001)));aura.AddProcCooldown(&entry,now+Milliseconds(15000));assert(aura.IsProcOnCooldown(now+Milliseconds(29999)));assert(!aura.IsProcOnCooldown(now+Milliseconds(30000)));}'+code[pos:]
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native Aura cooldown setters and admission: all Backlash ranks, 7999/8000/8001ms boundaries, explicit end replacement, GM cooldown exemption. Proc SQL hydration and RNG are separate gates; wall clock deterministic.')

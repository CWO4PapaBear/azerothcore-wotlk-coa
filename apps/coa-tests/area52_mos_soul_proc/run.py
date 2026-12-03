from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/game/Spells/SpellMgr.cpp').read_text();proc=block(s,'if ((spellId == 51459 || spellId == 51462')+'\n'+block(s,'if ((spellId == 30293 || spellId == 30295 || spellId == 30296)')
s=(r/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();functions='\n'.join(block(s,x) for x in ['bool Aura::IsProcOnCooldown(', 'void Aura::AddProcCooldown(TimePoint', 'void Aura::AddProcCooldown(SpellProcEntry'])
code=r'''#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
using uint32=unsigned;using int32=int;using Milliseconds=std::chrono::milliseconds;using TimePoint=std::chrono::steady_clock::time_point;
constexpr unsigned PROC_FLAG_DONE_MELEE_AUTO_ATTACK=4,PROC_FLAG_DONE_RANGED_AUTO_ATTACK=64,SPELLFAMILY_WARLOCK=5,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG=65536,PROC_SPELL_TYPE_DAMAGE=1,PROC_SPELL_PHASE_HIT=2,UNIT_AURA_TYPE=0,CHEAT_COOLDOWN=0,SPELLMOD_DURATION=1;
struct flag96{unsigned x=0,y=0,z=0;flag96()=default;flag96(unsigned a,unsigned b,unsigned c):x(a),y(b),z(c){}};
struct SpellProcEntry{unsigned SpellFamilyName=0,ProcFlags=0,SpellTypeMask=0,SpellPhaseMask=0,HitMask=0,DisableEffectsMask=0;flag96 SpellFamilyMask;float Chance=0;Milliseconds Cooldown{0};};
struct Player{bool area=true,cheat=false;Player*ToPlayer(){return this;}bool GetCommandStatus(unsigned){return cheat;}void ApplySpellMod(unsigned,unsigned,int&) {}};
namespace AscensionFreePick{bool ready=false;bool Enabled(){return ready;}bool Applies(Player*p){return p&&p->area;}}
bool exists=true;bool GetSpellInfo(unsigned){return exists;}SpellProcEntry const*GetProc(unsigned spellId,bool allowPlayerScopedOverrides){@PROC@ return nullptr;}
struct Aura{Player player;unsigned id=30293;TimePoint m_procCooldown{};unsigned GetType()const{return 0;}Player*GetUnitOwner()const{return const_cast<Player*>(&player);}unsigned GetId()const{return id;}bool IsProcOnCooldown(TimePoint)const;void AddProcCooldown(TimePoint);void AddProcCooldown(SpellProcEntry const*,TimePoint);};
@FUNCTIONS@
int main(){for(unsigned id:{30293u,30295u,30296u}){assert(!GetProc(id,true));}AscensionFreePick::ready=true;for(unsigned id:{51459u,51462u,51463u,51464u,51465u}){auto p=GetProc(id,true);assert(p&&p->ProcFlags==68&&p->Chance==100&&p->SpellPhaseMask==2&&p->SpellTypeMask==1);assert(!(p->ProcFlags&16)&&!(p->ProcFlags&256)&&!GetProc(id,false));}for(unsigned id:{30293u,30295u,30296u}){auto p=GetProc(id,true);assert(p&&p->Cooldown.count()==3000);assert(p->Chance==(id==30293?33:id==30295?66:100));assert(p->SpellFamilyName==5&&p->SpellFamilyMask.x==385&&p->SpellFamilyMask.y==8519872);assert(p->ProcFlags==65536&&p->SpellTypeMask==1&&p->SpellPhaseMask==2&&p->DisableEffectsMask==0);assert(!GetProc(id,false));assert(GetProc(id,true)==p);Aura a;a.id=id;TimePoint now{};a.AddProcCooldown(p,now);assert(a.IsProcOnCooldown(now+Milliseconds(2999)));assert(!a.IsProcOnCooldown(now+Milliseconds(3000)));assert(!a.IsProcOnCooldown(now+Milliseconds(3001)));a.player.cheat=true;assert(!a.IsProcOnCooldown(now));}exists=false;assert(!GetProc(30293,true));exists=true;assert(!GetProc(1,true));AscensionFreePick::ready=false;assert(!GetProc(30293,true));}
'''.replace('@PROC@',proc).replace('@FUNCTIONS@',functions)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native SoulLeech actor-scoped proc override all3ranks, unready/ready/repeated/missinginfo/othermode, preservedfilters/chance; native Aura cooldown blocks2999ms andallows3000ms, GMcheat unchanged.')

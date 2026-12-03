from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/scripts/Spells/spell_dk.cpp').read_text();s=s[s.index('class spell_dk_necrosis'):];necrosis=block(s,'bool CheckProc(')+'\n'+block(s,'void HandleProc(')
s=(r/'src/server/coa/AscensionHeroRogue.cpp').read_text();blade=block(s[s.index('class aura_hero_rogue_blade_twisting'):],'bool CheckProc(')
s=(r/'src/server/scripts/Spells/spell_rogue.cpp').read_text();remorse=block(s[s.index('class spell_rog_remorseless_attacks'):],'void AfterKill(')
code=r'''#include <cassert>
#include <array>
using uint32=unsigned;using int32=int;
template<class A,class B>auto CalculatePct(A n,B p){return n*p/100;}
constexpr unsigned SPELL_DK_NECROSIS_DAMAGE=51460,SPELLVALUE_BASE_POINT0=0,GrapplingHookFollowUp=760094,SPELLFAMILY_ROGUE=8,SHIV_FLAG0=0x20000000,SPELL_AURA_MOD_MELEE_HASTE=138;
struct SpellInfo{unsigned Id=5938,SpellFamilyName=8;std::array<unsigned,3>SpellFamilyFlags{0x20000000,0,0};int GetMaxDuration()const{return 36000;}};
struct Aura{int duration=1000,maximum=1000;bool modified=false;void SetDuration(int n,bool mods){duration=n;modified=mods;}void SetMaxDuration(int n){maximum=n;}int GetDuration(){return duration;}};
struct AuraEffect{int amount=4;Aura aura;SpellInfo info;int GetAmount()const{return amount;}Aura*GetBase()const{return const_cast<Aura*>(&aura);}SpellInfo const*GetSpellInfo()const{return &info;}};
struct Unit{int damage=0;Unit*target=nullptr;AuraEffect*snd=nullptr;unsigned GetGUID(){return 1;}AuraEffect const*GetAuraEffect(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned){return snd;}void CastCustomSpell(unsigned id,unsigned,int amount,Unit*victim,bool,void*,AuraEffect const*){assert(id==51460);damage=amount;target=victim;}};
struct DamageInfo{unsigned amount=1000;unsigned GetDamage(){return amount;}};
struct ProcEventInfo{Unit*target;DamageInfo*damage;SpellInfo*spell;Unit*GetActionTarget(){return target;}DamageInfo*GetDamageInfo(){return damage;}SpellInfo const*GetSpellInfo(){return spell;}};
struct Manager{unsigned GetSpellTwinSource(unsigned id){return id;}}manager;auto*sSpellMgr=&manager;
struct Necrosis{Unit owner;Unit*GetTarget(){return &owner;}void PreventDefaultAction(){} @NECROSIS@};
struct Blade{unsigned id=31124;unsigned GetId(){return id;}@BLADE@};
struct Remorse{unsigned id=14144;Unit owner;unsigned GetId(){return id;}Unit*GetTarget(){return &owner;}@REMORSE@};
int main(){Unit victim;DamageInfo damage;SpellInfo spell;ProcEventInfo event{&victim,&damage,&spell};Necrosis n;for(int rank=1;rank<=5;++rank){AuraEffect a;a.amount=rank*4;assert(n.CheckProc(event));n.HandleProc(&a,event);assert(n.owner.damage==40*rank&&n.owner.target==&victim);}damage.amount=0;assert(!n.CheckProc(event));event.damage=nullptr;assert(!n.CheckProc(event));event.damage=&damage;Blade b;for(unsigned id:{31124u,31126u}){b.id=id;assert(b.CheckProc(event));spell.SpellFamilyFlags[0]=0;assert(!b.CheckProc(event));spell.Id=760094;assert(b.CheckProc(event));spell.Id=1;spell.SpellFamilyName=3;assert(!b.CheckProc(event));spell.SpellFamilyName=8;spell.SpellFamilyFlags[0]=0x20000000;}event.spell=nullptr;assert(!b.CheckProc(event));Remorse rem;AuraEffect snd;rem.owner.snd=&snd;rem.AfterKill(nullptr,event);assert(snd.aura.duration==1000);rem.id=14148;rem.AfterKill(nullptr,event);assert(snd.aura.duration==36000&&snd.aura.maximum==36000&&snd.aura.modified);rem.owner.snd=nullptr;rem.AfterKill(nullptr,event);}
'''.replace('@NECROSIS@',necrosis).replace('@BLADE@',blade).replace('@REMORSE@',remorse)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native Necrosis5rank damage+null/zero rejection, BladeTwistingbothrankShiv/Grappleeligibility+unrelatedexclusion, Remorselessmaxrank-onlyownedSliceDicedurationrefreshwithmodifierflag. Proc scheduler/rolledchance and aura-duration engine remain boundaries.')

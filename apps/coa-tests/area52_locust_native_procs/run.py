from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
h=(r/'src/server/scripts/Spells/spell_hunter.cpp').read_text();rog=(r/'src/server/scripts/Spells/spell_rogue.cpp').read_text()
def methods(s,cl,names):
 s=s[s.index('class '+cl):];return '\n'.join(block(s,n) for n in names)
steady=methods(h,'spell_hun_area52_improved_steady_shot',['bool CheckProc(','void HandleProc(']);piercing=methods(h,'spell_hun_piercing_shots',['bool CheckProc(','void HandleProc(']);brew=methods(rog,'spell_rog_deadly_brew',['bool CheckProc(','void HandleProc('])
code=r"""#include <cassert>
#include <map>
#include <set>
using uint32=unsigned;using int32=int;
constexpr unsigned PROC_FLAG_DONE_PERIODIC=1,PROC_FLAG_TAKEN_PERIODIC=2,SPELLVALUE_BASE_POINT2=2,SPELL_HUNTER_PIERCING_SHOTS=63468,SPELL_AURA_PERIODIC_DAMAGE=3,SPELL_ROGUE_DEADLY_BREW_R1=51625,SPELL_ROGUE_DEADLY_BREW_POISON=3409;
#define ASSERT assert
template<class A,class B>auto CalculatePct(A n,B p){return n*p/100;}
struct SpellInfo{unsigned Id=56641;int GetMaxTicks()const{return 8;}};
struct AuraEffect{int amount=8;int GetAmount()const{return amount;}};
struct Unit;using Player=Unit;
struct Unit{bool enabled=true,isplayer=true;unsigned cast=0,cooldown=0;int amount=0;float distance=0;Unit*castTarget=nullptr;std::set<unsigned>replacements;Player*ToPlayer(){return isplayer?this:nullptr;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||replacements.contains(id);}bool IsWithinDistInMap(Unit*t,float n){return t->distance<=n;}bool HasSpellCooldown(unsigned){return cooldown;}void AddSpellCooldown(unsigned id,unsigned,unsigned ms){assert(id==51625);cooldown=ms;}void CastSpell(Unit*t,unsigned id,bool,void*,AuraEffect const*){cast=id;castTarget=t;}void CastCustomSpell(unsigned id,unsigned,int n,Unit*t,bool,void*,AuraEffect const*){cast=id;amount=n;castTarget=t;}void CastDelayedSpellWithPeriodicAmount(Unit*c,unsigned id,unsigned,int n){c->cast=id;c->amount=n;c->castTarget=this;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->enabled;}}
struct Spell{bool stationary=true;bool WasStationaryDuringCast(){return stationary;}};
struct DamageInfo{unsigned amount=1000;unsigned GetDamage(){return amount;}};
struct ProcEventInfo{Unit*actor=nullptr,*target=nullptr;SpellInfo*info=nullptr;DamageInfo*damage=nullptr;Spell*cast=nullptr;unsigned type=0;Unit*GetActor(){return actor;}Unit*GetActionTarget(){return target;}SpellInfo const*GetSpellInfo(){return info;}DamageInfo*GetDamageInfo(){return damage;}Spell*GetProcSpell(){return cast;}unsigned GetTypeMask(){return type;}};
struct Manager{SpellInfo info;SpellInfo const*AssertSpellInfo(unsigned){return &info;}}manager;auto*sSpellMgr=&manager;
struct Base{Unit*owner;unsigned id;bool prevented=false;Unit*GetTarget(){return owner;}unsigned GetId(){return id;}void PreventDefaultAction(){prevented=true;}};
struct Steady:Base{enum{SteadyShot=56641,Capstone=53224,Empowerment=53220};@STEADY@};
struct Piercing:Base{@PIERCING@};struct Brew:Base{@BREW@};
int main(){Unit owner,target,other;SpellInfo info;DamageInfo dmg;Spell cast;ProcEventInfo e{&owner,&target,&info,&dmg,&cast};AuraEffect a;
Steady s{{&owner,53224}};assert(s.CheckProc(e));s.HandleProc(&a,e);assert(owner.cast==53220&&owner.amount==-30);cast.stationary=false;s.HandleProc(&a,e);assert(owner.amount==0);cast.stationary=true;for(unsigned id:{53221u,53222u}){s.id=id;s.HandleProc(&a,e);assert(owner.amount==0);}e.type=1;assert(!s.CheckProc(e));e.type=0;info.Id=123;assert(!s.CheckProc(e));owner.replacements.insert(123);assert(s.CheckProc(e));e.actor=&other;assert(!s.CheckProc(e));e.actor=&owner;dmg.amount=0;assert(!s.CheckProc(e));dmg.amount=1000;e.damage=nullptr;assert(!s.CheckProc(e));e.damage=&dmg;e.info=nullptr;assert(!s.CheckProc(e));e.info=&info;
Piercing p{{&owner,53234}};for(int percent:{8,16,25}){a.amount=percent;assert(p.CheckProc(e));p.HandleProc(&a,e);assert(owner.cast==63468&&owner.castTarget==&target&&owner.amount==1000*percent/100/8);}owner.cast=0;dmg.amount=0;p.HandleProc(&a,e);assert(!owner.cast);dmg.amount=1000;e.target=nullptr;assert(!p.CheckProc(e));e.target=&target;
Brew b{{&owner,51625}};target.distance=20;assert(b.CheckProc(e));b.HandleProc(&a,e);assert(owner.cast==3409&&owner.castTarget==&target&&owner.cooldown==4000);assert(!b.CheckProc(e));owner.cooldown=0;target.distance=20.01f;assert(!b.CheckProc(e));target.distance=0;e.target=nullptr;assert(!b.CheckProc(e));owner.cast=0;b.HandleProc(&a,e);assert(!owner.cast);owner.enabled=false;assert(b.CheckProc(e));}
""".replace('@STEADY@',steady).replace('@PIERCING@',piercing).replace('@BREW@',brew)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native Improved Steady Shot eligibility/stationary armor/ranks/replacement; Piercing allrank delayed periodic amount/zero/null; Deadly Brew20yardboundary4000mscooldown/null/othermode. Proc admission,chance and child effect engine separate.')

from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3];s=(r/'src/server/scripts/Spells/spell_warlock.cpp').read_text()
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
hauntHit=block(s[s.index('class spell_warl_haunt :'):],'void HandleAfterHit(');hauntRemove=block(s[s.index('class spell_warl_haunt_aura'):],'void HandleRemove(')
a=s.index('class spell_warl_soul_leech');a=s.index('        Unit* caster = eventInfo.GetActor();',a);b=s.index('        // Improved Soul Leech',a);soul=s[a:b]
siphon=s[s.index('class spell_warl_siphon_life'):s.index('// -1454')];check=block(siphon,'bool CheckProc(');proc=block(siphon,'void OnProc(')
code=r'''#include <algorithm>
#include <cassert>
#include <cstdint>
using int32=int32_t;using uint32=uint32_t;using uint64=uint64_t;using AuraEffectHandleModes=unsigned;
constexpr unsigned EFFECT_0=0,EFFECT_1=1,SPELLVALUE_BASE_POINT0=0,PROC_FLAG_DONE_PERIODIC=262144,SPELL_WARLOCK_HAUNT_HEAL=48210,SPELL_WARLOCK_HAUNT_HEAL_REBORN=1148210,SPELL_WARLOCK_SOUL_LEECH_HEAL=30294,SPELL_WARLOCK_SIPHON_LIFE_HEAL=63106,SPELL_WARLOCK_GLYPH_OF_SIPHON_LIFE=56216;
template<class A,class B>auto CalculatePct(A n,B p){return n*p/100;}template<class A,class B>void AddPct(A&n,B p){n+=CalculatePct(n,p);}
struct AuraEffect{int amount=100;int GetAmount()const{return amount;}void SetAmount(int n){amount=n;}};
struct Aura{AuraEffect effect;AuraEffect*GetEffect(unsigned){return &effect;}};
struct Unit{bool area=true,alive=true;unsigned maxHealth=10000;int heal=0;unsigned casts=0;AuraEffect*glyph=nullptr;Unit*ToPlayer(){return this;}bool IsAlive(){return alive;}unsigned GetMaxHealth(){return maxHealth;}AuraEffect const*GetAuraEffect(unsigned,unsigned){return glyph;}AuraEffect const*GetAuraEffectOfRankedSpellOrTwin(unsigned,unsigned){return glyph;}void CastCustomSpell(unsigned,unsigned,int amount,Unit*,bool,void*,AuraEffect const*){heal=amount;++casts;}void CastCustomSpell(Unit*to,unsigned,int*amount,void*,void*,bool,void*,AuraEffect const*,unsigned){to->heal=*amount;++casts;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
struct DamageInfo{unsigned damage=1000;unsigned GetDamage(){return damage;}};
struct ProcEventInfo{Unit*actor;DamageInfo*damage;unsigned flags=262144;Unit*GetActor(){return actor;}DamageInfo*GetDamageInfo(){return damage;}unsigned GetTypeMask(){return flags;}};
struct Manager{unsigned GetSpellTwinSource(unsigned n){return n;}}manager;auto*sSpellMgr=&manager;
struct Hit{Aura aura;int damage=1000;Aura*GetHitAura(){return &aura;}int GetHitDamage(){return damage;}@HIT@};
struct Remove{Unit*caster,*target;Unit*GetCaster(){return caster;}Unit*GetTarget(){return target;}unsigned GetId(){return 48181;}unsigned GetCasterGUID(){return 1;}@REMOVE@};
void Soul(ProcEventInfo&eventInfo,AuraEffect const*aurEff){DamageInfo*damageInfo=eventInfo.GetDamageInfo();@SOUL@}
struct Siphon{Unit owner;Unit*GetTarget(){return &owner;}void PreventDefaultAction(){} @CHECK@ @PROC@};
int main(){Unit u,v;DamageInfo d;ProcEventInfo e{&u,&d};AuraEffect a{15};for(unsigned damage:{0u,1000u,10000u,100000u}){d.damage=damage;Soul(e,&a);assert(u.heal==int(damage*15/100));}assert(u.heal>int(u.maxHealth*15/100));Hit h;h.damage=50000;h.HandleAfterHit();assert(h.aura.effect.amount==50000);Remove remove{&u,&v};remove.HandleRemove(&h.aura.effect,0);assert(u.heal==50000&&u.heal>int(u.maxHealth/5));remove.caster=nullptr;remove.HandleRemove(&h.aura.effect,0);Siphon p;d.damage=1000;e.actor=&p.owner;e.damage=&d;assert(p.CheckProc(e));for(int rank:{10,20}){a.amount=rank;p.OnProc(&a,e);assert(p.owner.heal==rank*10);d.damage=100000;p.OnProc(&a,e);assert(p.owner.heal==500);d.damage=1000;}e.actor=&u;assert(!p.CheckProc(e));e.actor=&p.owner;e.flags=65536;assert(!p.CheckProc(e));e.flags=262144;d.damage=0;assert(!p.CheckProc(e));d.damage=1000;p.owner.alive=false;assert(!p.CheckProc(e));}
'''
for k,v in [('HIT',hauntHit),('REMOVE',hauntRemove),('SOUL',soul),('CHECK',check),('PROC',proc)]:code=code.replace('@'+k+'@',v)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS owner-selected uncapped native SoulLeech15%damage and Hauntsnapshotted100%return; native SiphonLife10/20%damage capped5%HP, ownerperiodicpositivealive filters. Proc scheduler/healingbonus engine boundary mocked.')

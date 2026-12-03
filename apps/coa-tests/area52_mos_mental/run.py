from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();trigger=block(s,'static void TriggerArea52MentalQuickness(')
a=s.index('        if (AscensionFreePick::Applies(ToPlayer()) && (HasAura(84864) || HasAura(84865)))');b=s.index('        DoneTotal +=',a);scaling=s[a:b]
code=r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
using uint32=uint32_t;
constexpr unsigned PROC_SPELL_PHASE_HIT=2,AUTO_ATTACK_PROC_FLAG_MASK=5,PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS=16,PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS=256,PROC_FLAG_DONE_PERIODIC=262144,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,EFFECT_0=0;
struct SpellInfo{unsigned DmgClass=2;};struct DamageInfo{unsigned amount=1;unsigned GetDamage()const{return amount;}};
struct AuraEffect{int amount;int GetAmount()const{return amount;}};
struct Unit;namespace AscensionFreePick{bool Applies(Unit const*);}
template<class T>void AddPct(T&n,int p){n+=n*p/100;}
struct Unit{bool area=true;std::set<unsigned>auras;std::map<unsigned,AuraEffect>effects;unsigned casts=0;Unit*ToPlayer(){return this;}bool HasAura(unsigned id)const{return auras.contains(id);}AuraEffect const*GetAuraEffect(unsigned id,unsigned)const{auto i=effects.find(id);return i==effects.end()?nullptr:&i->second;}unsigned GetGUID(){return 1;}void RemoveAurasDueToSpell(unsigned id,unsigned){auras.erase(id);}void CastSpell(Unit*,unsigned id,bool){auras.insert(id);++casts;}float Scale(float contribution){@SCALING@ return contribution;}};
namespace AscensionFreePick{bool Applies(Unit const*u){return u&&u->area;}}
@TRIGGER@
int main(){unsigned ranks[]={30812,30813,30814,830815,830816};for(unsigned n=0;n<5;++n){Unit u;u.auras={84864};u.effects[ranks[n]]={int(15*(n+1))};assert(u.Scale(1000)==1000+150*(n+1));u.auras.clear();assert(u.Scale(1000)==1000);u.auras={84865};u.area=false;assert(u.Scale(1000)==1000);}Unit u;u.auras={84864};for(unsigned n=0;n<5;++n)u.effects[ranks[n]]={int(15*(n+1))};assert(u.Scale(1000)==1750);u.effects.erase(830816);assert(u.Scale(1000)==1600);u.effects.clear();assert(u.Scale(1000)==1000);SpellInfo spell;DamageInfo damage;u.auras={84864,830816};TriggerArea52MentalQuickness(&u,&spell,16,2,&damage);assert(u.auras.contains(830822)&&u.casts==1);spell.DmgClass=3;TriggerArea52MentalQuickness(&u,&spell,256,2,&damage);assert(u.auras.contains(840822)&&!u.auras.contains(830822));TriggerArea52MentalQuickness(&u,&spell,262144,2,&damage);assert(u.casts==3);unsigned before=u.casts;for(unsigned flag:{0u,1u,4u})TriggerArea52MentalQuickness(&u,&spell,flag,2,&damage);assert(u.casts==before);damage.amount=0;TriggerArea52MentalQuickness(&u,&spell,256,2,&damage);damage.amount=1;TriggerArea52MentalQuickness(&u,&spell,256,1,&damage);u.area=false;TriggerArea52MentalQuickness(&u,&spell,256,2,&damage);assert(u.casts==before);u.area=true;u.auras.erase(830816);TriggerArea52MentalQuickness(&u,&spell,256,2,&damage);assert(u.casts==before);}
'''.replace('@TRIGGER@',trigger).replace('@SCALING@',scaling)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native Mental Quickness all5rank contribution, highest rank, prerequisites, removal; actual capstone positive/negative phase/damage/melee/ranged/autoattack/mode filters and mutual exclusion. Aura/cast storage mocked.')

from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];records=json.loads(Path(__file__).with_name('records.json').read_text())
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_warrior.cpp').read_text();s=s[s.index('class spell_warr_rend'):]
ids=[772,6546,6547,6548,11572,11573,11574,25208,46845,47465];cases=''
for rank,id in enumerate(ids,1):
 r=records[str(id)]['fields'];amount=r[80]-(2**32 if r[80]>=2**31 else 0)+r[74];pct=r[82]-(2**32 if r[82]>=2**31 else 0)+r[76];cases+=f'Run({id},{rank},{amount},{pct});'
code=r'''
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
using uint8=uint8_t;using uint32=unsigned;using int32=int;
constexpr unsigned BASE_ATTACK=0,MINDAMAGE=0,MAXDAMAGE=1,MAX_ITEM_PROTO_DAMAGES=2,SPELLMOD_ALL_EFFECTS=0,SPELLMOD_EFFECT1=1,AURA_STATE_HEALTH_ABOVE_75_PERCENT=0,EFFECT_2=2;
struct SpellInfo;
struct Unit{float ap=1400;int speed=2000;bool high=false;Unit*ToPlayer(){return this;}float GetTotalAttackPowerValue(unsigned){return ap;}int GetAttackTime(unsigned){return speed;}float GetWeaponDamageRange(unsigned,unsigned side,unsigned slot){return slot?0.f:(side?200.f:100.f);}float ApplyEffectModifiers(SpellInfo const*,unsigned,float v){return v+5;}void ApplySpellModTrackingDamage(unsigned,unsigned,float&,void*,bool,float*){assert(false);}bool HasAuraState(unsigned,SpellInfo const*,Unit*){return high;}};using Player=Unit;
namespace AscensionFreePick{float AgilityAttackPower(Unit*,bool){return 0;}}
struct Effect{int value=0;int CalcValue(Unit*)const{return value;}};struct SpellInfo{unsigned rank=1;Effect Effects[3];unsigned GetRank()const{return rank;}};
struct AuraEffect{mutable float snapshot=0;unsigned GetEffIndex()const{return 0;}void AddAgilitySnapshotDamage(float n)const{snapshot+=n;}void ScaleAgilitySnapshotDamage(int p)const{snapshot*=1+p/100.f;}};
void AddPct(int&v,int p){v+=v*p/100;}
struct Rend{Unit*caster,*target;SpellInfo info;unsigned id;Unit*GetCaster(){return caster;}Unit*GetUnitOwner(){return target;}SpellInfo const*GetSpellInfo(){return &info;}unsigned GetId(){return id;}@METHOD@};
void Run(unsigned id,unsigned rank,int base,int pct){Unit caster,target;Rend r{&caster,&target,{},id};r.info.rank=rank;r.info.Effects[2].value=pct;AuraEffect effect;bool recalculated=true;int amount=base;r.CalculateAmount(&effect,amount,recalculated);assert(!recalculated&&amount==base+75);target.high=true;amount=base;r.CalculateAmount(&effect,amount,recalculated);int expected=base+75;if(rank>=9)expected+=expected*pct/100;assert(amount==expected);caster.ap=0;caster.speed=3600;target.high=false;amount=base;r.CalculateAmount(&effect,amount,recalculated);assert(amount==base+35);caster.ap=2800;caster.speed=1500;amount=base;r.CalculateAmount(&effect,amount,recalculated);assert(amount==base+95);r.caster=nullptr;amount=base;recalculated=true;r.CalculateAmount(&effect,amount,recalculated);assert(amount==base&&recalculated);assert(effect.snapshot==0);}
int main(){@CASES@}
'''.replace('@METHOD@',block(s,'void CalculateAmount(')).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Rend CalculateAmount all10Cloudranks: AP/weaponminmax/speed, rank9healththreshold, nullcaster and snapshotflag. Effectmodadapter adds5 to prove dispatch; Agility special path separate talent/coefficients gate. Tickdamage, hit/immunity and family proc wiring separate.')

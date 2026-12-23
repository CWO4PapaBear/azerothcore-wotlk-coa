from pathlib import Path
import json,os,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((T/'dependency-records.json').read_text()); grants=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells']
cases=[];seen=set()
for id in grants:
 r=records[str(id)];name=r['name'];f=r['fields']
 if name not in ('Torment','Suffering','Soothing Kiss'):continue
 for i in range(3):
  if f[71+i]!=63:continue
  amount=f[80+i]+1
  if amount>=2**31:amount-=2**32
  assert amount<0 if name=='Soothing Kiss' else amount>0
  seen.add(name);cases.append((id,amount,name,i))
assert seen=={'Torment','Suffering','Soothing Kiss'},seen
native=block((ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectThreat(')
code=r'''#include <cassert>
using SpellEffIndex=unsigned;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1;
struct SpellInfo{};struct Unit;
struct ThreatManager{Unit* caster=nullptr;float amount=0;bool flat=false;unsigned calls=0;void AddThreat(Unit*c,float a,SpellInfo const*,bool f){caster=c;amount=a;flat=f;++calls;}};
struct Unit{bool alive=true,eligible=true,friendly=false;ThreatManager mgr;bool IsAlive(){return alive;}bool CanHaveThreatList(){return eligible;}bool IsFriendlyTo(Unit*){return friendly;}ThreatManager& GetThreatMgr(){return mgr;}};
namespace LocalLevelScaling{float PoolThreatFor(Unit*,Unit*,float amount){return amount;}}
struct Spell{unsigned effectHandleMode=1;Unit*unitTarget=nullptr,*m_caster=nullptr;SpellInfo const*m_spellInfo=nullptr;int damage=0;void EffectThreat(SpellEffIndex);};
'''+native+'\nint main(){\n'
for id,amount,name,i in cases:
 code+='{Unit pet,enemy;Spell s;s.m_caster=&pet;s.unitTarget=&enemy;s.damage='+str(amount)+';s.EffectThreat('+str(i)+');assert(enemy.mgr.calls==1&&enemy.mgr.caster==&pet&&enemy.mgr.amount=='+str(amount)+'&&enemy.mgr.flat);for(unsigned mode=0;mode<6;++mode){enemy.mgr.calls=0;s.effectHandleMode=mode==0?0:1;s.unitTarget=mode==1?nullptr:&enemy;enemy.alive=mode!=2;pet.alive=mode!=3;enemy.eligible=mode!=4;pet.friendly=mode==5;s.EffectThreat(0);assert(enemy.mgr.calls==0);}}\n'
code+='}'
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'fixture.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'fixture.cpp'),'-o',str(p/'fixture')],check=True);subprocess.run([str(p/'fixture')],check=True)
print('PASS whole native EffectThreat callback',cases,'; AddThreat observer and identity level scaling are adapters; threat insertion/clamping, hostility computation and level scaling are not executed.')

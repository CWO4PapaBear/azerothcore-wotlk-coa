from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
r=json.loads((scope/'dependency-records.json').read_text());recharge=r['827791']['fields'];gain=r['827792']['fields'];assert recharge[95]==23 and recharge[98]==1000 and recharge[116]==827792 and gain[71]==137 and gain[80]+gain[74]==2 and gain[110]==0
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={x[0]:x[1] for x in struct.iter_unpack('<4i',raw[20:20+n*z])};assert durations[recharge[40]]==4000
source=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
code=r"""
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using int8=std::int8_t;using Powers=int;using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,MAX_POWERS=7,POWER_MANA=0,UNIT_STATE_ISOLATED=1,SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED=1;
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100;}
struct SpellInfo{unsigned Id=827792;struct Effect{int MiscValue=0;}Effects[3];bool HasAttribute(int)const{return false;}};
struct Unit{bool realm=true,alive=true,isolated=false,receive=true,player=true;unsigned entry=0,max=10000,current=0,create=4000,calls=0,last=0,immune=0;Unit*owner=nullptr;Unit*ToPlayer(){return player?this:nullptr;}bool IsAlive(){return alive;}bool HasUnitState(int){return isolated;}bool IsPlayer(){return player;}bool CanReceivePowerFromSpell(int){return receive;}unsigned GetEntry(){return entry;}Unit*GetOwner(){return owner;}unsigned GetCreateMana(){return create;}unsigned GetMaxPower(int){return max;}unsigned GetPower(int){return current;}void SendSpellDamageImmune(Unit*,unsigned){++immune;}void EnergizeBySpell(Unit*t,unsigned,unsigned amount,int){++calls;last=amount;t->current=std::min(t->max,t->current+amount);}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
struct Spell{int effectHandleMode=1,damage=2;Unit*unitTarget,*m_caster;SpellInfo*m_spellInfo;SpellInfo*GetSpellInfo(){return m_spellInfo;}void EffectEnergizePct(int);};
@BODY@
int main(){Unit caster,target;SpellInfo info;Spell spell{1,2,&target,&caster,&info};
for(unsigned start:{0u,1u,5000u,9999u,10000u}){target.current=start;for(unsigned tick=0;tick<4;++tick){unsigned expected=(10000-target.current)*2/100;spell.EffectEnergizePct(0);assert(caster.last==expected);}assert(target.current<=10000);}
target.current=0;spell.EffectEnergizePct(0);assert(target.current==200);spell.EffectEnergizePct(0);assert(target.current==396);spell.EffectEnergizePct(0);assert(target.current==588);spell.EffectEnergizePct(0);assert(target.current==776);
target.realm=false;target.current=5000;spell.EffectEnergizePct(0);assert(caster.last==200);target.realm=true;info.Id=999;spell.EffectEnergizePct(0);assert(caster.last==200);info.Id=34650;caster.entry=19668;caster.owner=&target;spell.EffectEnergizePct(0);assert(caster.last==80);info.Id=827792;
for(unsigned bad=0;bad<7;++bad){unsigned calls=caster.calls;spell.effectHandleMode=bad==0?0:1;spell.unitTarget=bad==1?nullptr:&target;target.alive=bad!=2;target.isolated=bad==3;target.receive=bad!=4;info.Effects[0].MiscValue=bad==5?-1:bad==6?MAX_POWERS:0;spell.EffectEnergizePct(0);assert(caster.calls==calls);}assert(caster.immune==1);
}
""".replace('@BODY@',block(source,'void Spell::EffectEnergizePct('))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native Holy Reach energize: current missing mana recomputed each tick, four1sec ticks/4sec captured data; integer rounding/full/empty/partial mana, legacy/unrelated/Shadowfiend regression and invalid target/power/immunity modes. EnergizeBySpell capped power/log transport adapted; timer caller and capstone eligibility separate.')

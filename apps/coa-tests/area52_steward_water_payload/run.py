from pathlib import Path
import json,subprocess,tempfile,struct
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
a=s.index('void Spell::EffectEnergize(SpellEffIndex effIndex)'); b=s.index("    // Mad Alchemist's Potion",a)
body=s[a:b]+'}\n'
raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);ids={52128,52130,52132,52133,52135,52137,23575,33737,57961};rows=[]
for r in struct.iter_unpack('<234I',raw[20:20+n*z]):
 if r[0] in ids:rows.append({'spell':r[0],'record':r})
assert len(rows)==9
cases=[]
for x in rows:
 r=x['record'];assert r[71]==30 and r[110]==0
 cases.append(f'Check({x["spell"]},{r[80]+(1 if r[74] else 0)},{r[80]+r[74]},{r[208]});')
code=r'''
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using int32=std::int32_t;using int8=std::int8_t;using Powers=int;using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,MAX_POWERS=7,SPELLFAMILY_POTION=13,SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED=1;
template<class T,class U>auto CalculatePct(T a,U b){return a*b/100;}
struct SpellInfo{int Id=0,SpellFamilyName=0;struct Effect{int MiscValue=0;}Effects[3];bool HasAttribute(int)const{return false;}};
struct Unit{bool alive=true,immune=false,receive=true,player=true;int maximum=5000,calls=0,last=0,immuneLogs=0,power=0;
 bool IsAlive(){return alive;}bool IsImmunedToAuraPeriodicTick(Unit*,SpellInfo const*){return immune;}void SendSpellDamageImmune(Unit*,int){++immuneLogs;}bool IsPlayer(){return player;}bool CanReceivePowerFromSpell(int){return receive;}int GetMaxPower(int){return maximum;}int GetLevel(){return 80;}int GetCreateMana(){return 2000;}void EnergizeBySpell(Unit*victim,int,int amount,int powerType){assert(powerType==0);++calls;last=amount;victim->power=std::min(victim->maximum,victim->power+amount);}};
struct Spell{int effectHandleMode=1,damage=0;Unit*unitTarget=nullptr,*m_caster=nullptr;SpellInfo const*m_spellInfo=nullptr;SpellInfo const*GetSpellInfo(){return m_spellInfo;}void EffectEnergize(int);};
@BODY@
void Check(int id,int low,int high,int family){assert(low>0&&high>=low);SpellInfo info;info.Id=id;info.SpellFamilyName=family;Unit c,t;Spell s;s.m_caster=&c;s.unitTarget=&t;s.m_spellInfo=&info;
 for(int amount:{low,high}){s.damage=amount;s.EffectEnergize(0);assert(c.last==amount);}assert(c.calls==2&&t.power==std::min(t.maximum,low+high));t.power=t.maximum-1;s.damage=low;s.EffectEnergize(0);assert(t.power==t.maximum);c.calls=2;
 s.effectHandleMode=0;s.EffectEnergize(0);s.effectHandleMode=1;s.unitTarget=nullptr;s.EffectEnergize(0);s.unitTarget=&t;t.alive=false;s.EffectEnergize(0);t.alive=true;t.immune=true;s.EffectEnergize(0);assert(c.immuneLogs==1);t.immune=false;t.receive=false;s.EffectEnergize(0);t.receive=true;t.maximum=0;s.EffectEnergize(0);t.maximum=5000;info.Effects[0].MiscValue=-1;s.EffectEnergize(0);info.Effects[0].MiscValue=MAX_POWERS;s.EffectEnergize(0);info.Effects[0].MiscValue=0;s.damage=-1;s.EffectEnergize(0);assert(c.calls==2);
}
int main(){@CASES@}
'''.replace('@BODY@',body).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS native EffectEnergize dispatch for9 WaterShield globe payloads: exact raw amounts, mana power, living/immune/wrongmode/null guards, capped recipient adapter. Shared native mana cap/ModifyPower evidence remains separately qualified.')

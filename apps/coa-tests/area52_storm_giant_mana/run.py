from pathlib import Path
import json,subprocess,tempfile,os
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
a=s.index('void Spell::EffectEnergize(SpellEffIndex effIndex)'); b=s.index("    // Mad Alchemist's Potion",a)
body=s[a:b]+'}\n'
rows=[x for x in json.loads(Path(__file__).with_name('item-use-records.json').read_text()) if x['spell'] in {5405,10052,10057,10058,27103,42987}]
assert len(rows)==6
cases=[]
for x in rows:
 r=x['record'];assert r[71]==30 and r[110]==0
 cases.append(f'Check({x["spell"]},{r[80]+1},{r[80]+r[74]},{r[208]});')
record=json.loads((Path(os.environ['STORM_SCOPE'])/'dependency-records.json').read_text())['63375']['fields']
assert record[71]==30 and record[110]==0 and record[80]+record[74]==20
code=r'''
#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using int32=std::int32_t;using int8=std::int8_t;using Powers=int;using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,MAX_POWERS=7,SPELLFAMILY_POTION=13,SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED=1;
template<class T,class U>auto CalculatePct(T a,U b){return a*b/100;}
struct SpellInfo{int Id=0,SpellFamilyName=0;struct Effect{int MiscValue=0;}Effects[3];bool HasAttribute(int)const{return false;}};
struct Unit{bool alive=true,immune=false,receive=true,player=true;int maximum=5000,baseMana=2000,calls=0,last=0,immuneLogs=0;
 bool IsAlive(){return alive;}bool IsImmunedToAuraPeriodicTick(Unit*,SpellInfo const*){return immune;}void SendSpellDamageImmune(Unit*,int){++immuneLogs;}bool IsPlayer(){return player;}bool CanReceivePowerFromSpell(int){return receive;}int GetMaxPower(int){return maximum;}int GetLevel(){return 80;}int GetCreateMana(){return baseMana;}void EnergizeBySpell(Unit*,int,int amount,int power){assert(power==0);++calls;last=amount;}};
struct Spell{int effectHandleMode=1,damage=0;Unit*unitTarget=nullptr,*m_caster=nullptr;SpellInfo const*m_spellInfo=nullptr;SpellInfo const*GetSpellInfo(){return m_spellInfo;}void EffectEnergize(int);};
@BODY@
void Check(int id,int low,int high,int family){assert(low>0&&high>=low);SpellInfo info;info.Id=id;info.SpellFamilyName=family;Unit c,t;Spell s;s.m_caster=&c;s.unitTarget=&t;s.m_spellInfo=&info;
 for(int amount:{low,high}){s.damage=amount;s.EffectEnergize(0);assert(c.last==amount);}assert(c.calls==2);
 s.effectHandleMode=0;s.EffectEnergize(0);s.effectHandleMode=1;s.unitTarget=nullptr;s.EffectEnergize(0);s.unitTarget=&t;t.alive=false;s.EffectEnergize(0);t.alive=true;t.immune=true;s.EffectEnergize(0);assert(c.immuneLogs==1);t.immune=false;t.receive=false;s.EffectEnergize(0);t.receive=true;t.maximum=0;s.EffectEnergize(0);t.maximum=5000;info.Effects[0].MiscValue=-1;s.EffectEnergize(0);info.Effects[0].MiscValue=MAX_POWERS;s.EffectEnergize(0);info.Effects[0].MiscValue=0;s.damage=-1;s.EffectEnergize(0);assert(c.calls==2);
}

void Stormstrike()
{
    for (int baseMana:{0,1,5,99,100,1000,2000,10000})
        for (int maximum:{100,5000,20000})
        {
            Unit caster,target;target.maximum=maximum;target.baseMana=baseMana;
            SpellInfo info;info.Id=63375;info.SpellFamilyName=11;
            Spell spell;spell.m_caster=&caster;spell.unitTarget=&target;spell.m_spellInfo=&info;
            spell.damage=20;spell.EffectEnergize(0);
            assert(caster.calls==1 && caster.last==baseMana*20/100);
            spell.damage=20;spell.effectHandleMode=0;spell.EffectEnergize(0);spell.effectHandleMode=1;
            spell.unitTarget=nullptr;spell.EffectEnergize(0);spell.unitTarget=&target;
            target.alive=false;spell.EffectEnergize(0);target.alive=true;
            target.immune=true;spell.EffectEnergize(0);assert(caster.immuneLogs==1);target.immune=false;
            target.receive=false;spell.EffectEnergize(0);target.receive=true;
            target.maximum=0;spell.EffectEnergize(0);
            assert(caster.calls==1);
        }
}
int main(){@CASES@ Stormstrike();}

'''.replace('@BODY@',body).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS Improved Stormstrike20%base-mana native consumer across eight base mana and three maximum mana values with target/mode/power/immunity controls; six Mana Gem native EffectEnergize paths: actual low/high raw amount bounds, target/life/immunity/power/mode rejection and unchanged restoration dispatch. Unrelated Mad Alchemist potion tail excluded. Effect amount randomization and Unit power cap/log are separate; EnergizeBySpell is a recording adapter.')

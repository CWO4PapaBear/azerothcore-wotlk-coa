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

def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
records=json.loads((Path(os.environ['STORM_SCOPE'])/'dependency-records.json').read_text())
rage=records['30823']['fields'];trigger=records['30824']['fields'];blood=records['2687']['fields'];assert rage[95]==42 and rage[80]+rage[74]==15 and rage[116]==30824 and trigger[71]==30 and trigger[110]==0 and blood[71]==30 and blood[110]==1 and blood[80]+blood[74]==200
shaman=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text();start=shaman.index('class spell_sha_shamanistic_rage');end=shaman.index('// -324 - Lightning Shield',start);native=shaman[start:end]
code=code.replace('#include <initializer_list>','#include <initializer_list>\n#include <array>')
code=code.replace('struct Unit{','struct Unit{float attackPower=0;int custom=0;float GetTotalAttackPowerValue(int){return attackPower;}void CastCustomSpell(int id,int,int amount,Unit* target,bool,void*,struct AuraEffect const*){assert(id==30824&&target==this);custom=amount;}')
code=code.replace('assert(power==0);','assert(power==0||power==1);')
prefix=r"""
constexpr int BASE_ATTACK=0,SPELL_SHAMAN_SHAMANISTIC_RAGE_PROC=30824,SPELLVALUE_BASE_POINT0=0,EFFECT_0=0,SPELL_AURA_PROC_TRIGGER_SPELL=42;
#define PrepareAuraScript(...) public:
#define AuraEffectProcFn(...) 0
struct Hook{void operator+=(int){}};
struct AuraEffect{int amount=15;int GetAmount()const{return amount;}};struct ProcEventInfo{};
struct AuraScript{virtual ~AuraScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit* target=nullptr;bool missing=false,prevented=false;Hook OnEffectProc;Unit* GetTarget(){return target;}void PreventDefaultAction(){prevented=true;}bool ValidateSpellInfo(std::initializer_list<int> ids){assert(ids.size()==1&&*ids.begin()==30824);return !missing;}};
"""
pos=code.index('void Check(');code=code[:pos]+prefix+native+code[pos:]
tests=r"""
for(float attack:{0.f,1.f,6.f,7.f,99.f,100.f,999.f,1000.f,10000.f}){
 Unit player;player.attackPower=attack;spell_sha_shamanistic_rage aura;aura.target=&player;AuraEffect effect;ProcEventInfo event;assert(aura.Validate(nullptr));aura.missing=true;assert(!aura.Validate(nullptr));aura.HandleProc(&effect,event);int expected=int(attack)*15/100;assert(aura.prevented&&player.custom==expected);
 SpellInfo info;info.Id=30824;info.SpellFamilyName=11;Spell spell;spell.unitTarget=&player;spell.m_caster=&player;spell.m_spellInfo=&info;spell.damage=player.custom;spell.EffectEnergize(0);assert(player.last==expected&&player.calls==1);
}
{Unit player;SpellInfo info;info.Id=2687;info.SpellFamilyName=4;info.Effects[0].MiscValue=1;Spell spell;spell.unitTarget=&player;spell.m_caster=&player;spell.m_spellInfo=&info;spell.damage=200;spell.EffectEnergize(0);assert(player.last==200&&player.calls==1);player.receive=false;spell.EffectEnergize(0);assert(player.calls==1);}
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS Improved Stormstrike20%base-mana native consumer across eight base mana and three maximum mana values with target/mode/power/immunity controls; six Mana Gem native EffectEnergize paths: actual low/high raw amount bounds, target/life/immunity/power/mode rejection and unchanged restoration dispatch. Unrelated Mad Alchemist potion tail excluded. Effect amount randomization and Unit power cap/log are separate; EnergizeBySpell is a recording adapter.')

print('PASS full native Shamanistic Rage aura proc/AP integer truncation15%and triggered mana EffectEnergize dispatch, helper coldvalidation and Bloodrage initial200internalrage(20displayrage). Actual resource storage/capping and aura proc transport/PPM scheduling remain separate; Bloodrage periodic generation is not covered here.')

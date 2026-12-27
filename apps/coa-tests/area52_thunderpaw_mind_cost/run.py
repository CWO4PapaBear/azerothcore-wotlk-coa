
from pathlib import Path
import json
import os
import re
import struct
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
shared=(root/'src/server/shared/SharedDefines.h').read_text();aura_def=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();spell_def=(root/'src/server/game/Spells/SpellDefines.h').read_text()
def constant(name):
    matches=[re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',text) for text in [shared,aura_def,spell_def]]
    return int(next(match[1] for match in matches if match),0)
record=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text())
selected={spell for item in queue if item['kind']=='ability' for spell in item['all_ranks']}
selected.update(spell for first,spell,rank in ranks if first in [92806,92815,92826,997476])
assert len(selected)==250
raw=(scope/'dbc/SpellCastTimes.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',raw);assert (fields,size)==(4,16)
times={row[0]:row[1] for row in struct.iter_unpack('<Iiii',raw[20:20+count*size])}
cases=[];admission=[]
for spell in sorted(selected):
    r=record[str(spell)]['fields'];power=r[41] if r[41]<2147483648 else r[41]-4294967296
    assert power in [-2,0,1,3,5] and not(r[5]&constant('SPELL_ATTR1_USE_ALL_MANA')) and not(r[8]&constant('SPELL_ATTR4_WEAPON_SPEED_COST_SCALING'))
    channel=bool(r[5]&(constant('SPELL_ATTR1_IS_CHANNELED')|constant('SPELL_ATTR1_IS_SELF_CHANNELED')))
    cost=r[42]+r[204]*(10 if power==-2 else 20 if power==0 else 50)
    cases.append(f'Run({spell},{r[42]},{r[204]},{str(channel).lower()},{power},{times.get(r[28],0)},{r[208]},{r[5]}u,{r[7]}u,{r[8]}u);')
    admission.append('{'+str(spell)+','+str(power)+','+str(cost)+'}')
source=(root/'apps/coa-tests/area52_mos_power_cost/run.py').read_text();start=source.index("code=r'''")+len("code=r'''");code=source[start:source.index("'''.replace",start)]
names=['CLASS_TINKER','CLASS_PYROMANCER','CLASS_CULTIST','CLASS_SUN_CLERIC','CLASS_PROPHET','SPELL_ATTR1_USE_ALL_MANA','SPELL_ATTR4_WEAPON_SPEED_COST_SCALING','SPELL_ATTR3_REQUIRES_OFF_HAND_WEAPON','SPELL_ATTR0_SCALES_WITH_CREATURE_LEVEL','SPELLMOD_COST','SPELL_AURA_ASCENSION_MOD_INSTANT_MANA_COST_PCT','SPELL_AURA_ASCENSION_MOD_POWER_COST_PCT']
for name in names:code=re.sub(r'\b'+name+r'=\d+',name+'='+str(constant(name)),code)
code=code.replace('int GetFirstSchoolInMask(int){return 0;}','constexpr int MAX_SPELL_SCHOOL=7,SPELL_SCHOOL_NORMAL=0;\n'+function(shared,'inline SpellSchools GetFirstSchoolInMask('))
code=code.replace('struct Spell{};','struct SpellInfo;struct Spell{SpellInfo const* info=nullptr;SpellInfo const* GetSpellInfo()const{return info;}};namespace Area52TrickShots {bool UsesLockAndLoad(Spell const*){return false;}}')
code=code.replace('int getClass()const{return 99;}','int getClass()const{return 10;}')
code=code.replace('int GetCreateHealth()const{return 1000;}','int GetCreateHealth()const{return 1000;}int GetMaxHealth()const{return 10000;}')
code=code.replace('bool UsesMaxManaForCost=false,channel=false;','bool UsesMaxHealthForCost=false,UsesMaxManaForCost=false,channel=false;')
code=code.replace('bool Applies(Player const*){return false;}','bool Applies(Player const*){return true;}')
start=code.index('void Run(');end=code.index('int main()',start)
run=r'''
void Run(uint32 id,int flat,int percent,bool channel,int power,int castTime,uint32 family,uint32 attr1,uint32 attr3,uint32 attr4)
{
    Player p;SpellInfo info;Timing timing{castTime};info.Id=id;info.PowerType=power;info.ManaCost=flat;info.ManaCostPercentage=percent;info.channel=channel;info.CastTimeEntry=&timing;info.SpellFamilyName=family;info.AttributesEx=attr1;info.AttributesEx3=attr3;info.AttributesEx4=attr4;
    int expected=flat+percent*(power==POWER_HEALTH?10:power==POWER_MANA?20:50);
    assert(info.CalcPowerCost(&p,64,nullptr)==expected);
    p.flat=10;assert(info.CalcPowerCost(&p,64,nullptr)==expected+10);
    p.pct=-.5f;assert(info.CalcPowerCost(&p,64,nullptr)==int((expected+10)*.5f));
    p.flat=0;p.pct=0;p.instant=50;
    assert(info.CalcPowerCost(&p,64,nullptr)==((power==POWER_MANA&&!channel&&castTime==0)?int(expected*.5f):expected));
    p.instant=0;p.pct=-2;assert(info.CalcPowerCost(&p,64,nullptr)==0);
}
'''
code=code[:start]+run+code[end:]
code=code.replace('namespace Area52Thunderpaw{float NonManaCostCorrection(Unit const*,SpellInfo const*){return 0;}}','')
aura_source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();handler=function(aura_source,'void AuraEffect::HandleModPowerCostPCT(')
owned=(root/'src/server/coa/Area52Thunderpaw.inc').read_text();helper=function(owned,'float NonManaCostCorrection(') if 'float NonManaCostCorrection(' in owned else ''
code=code.replace('struct Spell{};', 'struct Spell{};')
code=code.replace('struct AuraEffect{', 'struct AuraApplication;struct AuraEffect{int amount=0,misc=126,id=31584;int GetId()const{return id;}int GetAuraType()const{return 72;}void HandleModPowerCostPCT(AuraApplication const*,uint8,bool)const;')
code=code.replace('int GetAmount()const{return 0;}', 'int GetAmount()const{return amount;}').replace('int GetMiscValue()const{return 0;}', 'int GetMiscValue()const{return misc;}')
code=code.replace('struct Unit{','struct Unit{bool area=true;float schoolPct[7]{};AuraEffect const*mastery=nullptr;AuraEffect const*GetAuraEffectOfRankedSpellOrTwin(unsigned id,unsigned slot)const{assert(id==31584&&slot==2);return mastery;}void ApplyModSignedFloatValue(unsigned field,float amount,bool apply){schoolPct[field-UNIT_FIELD_POWER_COST_MULTIPLIER]+=apply?amount:-amount;}')
code=code.replace('float GetFloatValue(int)const{return pct;}', 'float GetFloatValue(int field)const{return pct+schoolPct[field-UNIT_FIELD_POWER_COST_MULTIPLIER];}')
code=code.replace('struct SpellInfo{','struct SpellInfo{unsigned SchoolMask=0;unsigned GetSchoolMask()const{return SchoolMask;}')
code=code.replace('bool Applies(Player const*){return true;}', 'bool Applies(Player const*p){return p&&p->area;}')
code=code.replace('@FUNCTION@','constexpr unsigned AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,EFFECT_2=2,SPELL_AURA_MOD_POWER_COST_SCHOOL_PCT=72;struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};'+handler+'namespace Area52Thunderpaw{'+helper+'}'+ '@FUNCTION@')
extra_cases=[]
for id in [31584,31585,31586]:
 r=record[str(id)]['fields'];amount=r[82]-(4294967296 if r[82]>=2147483648 else 0)+r[76];assert r[97]==72 and r[112]==126
 extra_cases.append("{for(int power:{-2,0,1,3,6})for(unsigned school:{1u,2u,4u,8u,16u,32u,64u})for(bool area:{false,true}){Player actor;actor.area=area;AuraEffect mastery;mastery.id=@ID@;mastery.amount=@AMOUNT@;actor.mastery=&mastery;AuraApplication app{&actor};mastery.HandleModPowerCostPCT(&app,1,true);SpellInfo info;info.Id=900100;info.PowerType=power;info.ManaCost=100;info.SchoolMask=school;int result=info.CalcPowerCost(&actor,school,nullptr);int expected=(school!=1&&(power==0||!area))?int(100*(1+@AMOUNT@/100.f)):100;assert(result==expected);mastery.HandleModPowerCostPCT(&app,1,false);actor.mastery=nullptr;assert(info.CalcPowerCost(&actor,school,nullptr)==100);}}".replace('@ID@',str(id)).replace('@AMOUNT@',str(amount)))
cases+=extra_cases
code=code.replace('@FUNCTION@',function((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'int32 SpellInfo::CalcPowerCost(')).replace('@CASES@','\n'.join(cases))

with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual MindMastery three-rank aura72 handler through native CalcPowerCost; all7schools, mana versus health/rage/energy/runic power, removal and otherrealm controls; existing250ability cost assertions retained. Unit fields/ownership/config storage are adapters; no client-rendered cost claim.')

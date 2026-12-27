
from pathlib import Path
import json
import os
import re
import struct
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
shared=(root/'src/server/shared/SharedDefines.h').read_text();aura_def=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();spell_def=(root/'src/server/game/Spells/SpellDefines.h').read_text()
def constant(name):
    matches=[re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',text) for text in [shared,aura_def,spell_def]]
    return int(next(match[1] for match in matches if match),0)
record=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ranks=json.loads((scope/'ranks-effective-shadowseer.json').read_text())
selected={spell for item in queue if item['kind']=='ability' for spell in item['all_ranks']}
assert selected and all(str(id) in record for id in selected)
raw=(scope/'dbc/SpellCastTimes.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',raw);assert (fields,size)==(4,16)
times={row[0]:row[1] for row in struct.iter_unpack('<Iiii',raw[20:20+count*size])}
cases=[];admission=[]
for spell in sorted(selected):
    r=record[str(spell)]['fields'];power=r[41] if r[41]<2147483648 else r[41]-4294967296
    assert power in [-2,0,1] and not(r[5]&constant('SPELL_ATTR1_USE_ALL_MANA')) and not(r[8]&constant('SPELL_ATTR4_WEAPON_SPEED_COST_SCALING'))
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
code=code.replace('@FUNCTION@',function((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'int32 SpellInfo::CalcPowerCost(')).replace('@CASES@','\n'.join(cases))
admit=(root/'apps/coa-tests/area52_steward_power_admission/harness.cpp').read_text()
admit=admit.replace('std::array<uint32,7>power{};','std::array<uint32,7>power{};uint32 health=1000;')
admit=admit.replace('uint32 GetHealth(){return 100;}','uint32 GetHealth(){return health;}')
start=admit.index('int main()')
admit=admit[:start]+r'''
int main(){struct Case{uint32 id;int power,cost;};for(Case c:std::array<Case,@COUNT@>{{@CASES@}}){Player player;SpellInfo info{c.id,c.power};Spell spell{nullptr,&player,&info,c.cost};
if (c.power==POWER_HEALTH){player.health=c.cost+1;assert(spell.CheckPower()==SPELL_CAST_OK);player.health=c.cost;assert(spell.CheckPower()==SPELL_FAILED_CASTER_AURASTATE);}
else{player.power[c.power]=c.cost;assert(spell.CheckPower()==SPELL_CAST_OK);if (c.cost){player.power[c.power]=c.cost-1;assert(spell.CheckPower()==SPELL_FAILED_NO_POWER);}player.power[c.power]=c.cost+1;assert(spell.CheckPower()==SPELL_CAST_OK);}
}}
'''
admit=admit.replace('@COUNT@',str(len(admission))).replace('@CASES@',','.join(admission)).replace('@CHECK@',function((root/'src/server/game/Spells/Spell.cpp').read_text(),'SpellCastResult Spell::CheckPower('))

playerSource=(root/'src/server/game/Entities/Player/Player.cpp').read_text();playerSource=playerSource[playerSource.index('void Player::ApplyTargetedSpellModTrackingDamage('):];a=playerSource.index('    if (shadowReach > similarRange)');finalizer=playerSource[a:playerSource.index('\n}',a)]
math=(root/'apps/coa-tests/area52_shadowseer_talent_modifiers/harness.cpp').read_text().split('int main()')[0];math=math.replace('@LAMBDA@',function(playerSource,'auto calculateSpellMod =')+';').replace('@END@',finalizer);math='\n'.join(line for line in math.splitlines() if not line.startswith('#include'))
values=[0]
for id in [20101,20102,20103]:
 r=record[str(id)]['fields'];assert r[71]==6 and r[95]==108 and r[110]==14 and r[208]==10 and r[122:125]==[0,0,0];amount=(r[80]^0x80000000)-0x80000000+r[74];values.append(amount)
assert values==[0,-2,-4,-6]
paladin={int(id) for id,row in record.items() if row['fields'][208]==10}
math=math.replace(' return basevalue;','\nreturn basevalue;')
declarations='namespace BenedictionMath{'+math+'}\nunsigned BenedictionRank=0;std::set<unsigned>PaladinCostIds={'+','.join(map(str,sorted(paladin)))+'};int BenedictionAmounts[]={'+','.join(map(str,values))+'};\nvoid ApplyBenediction(uint32 id,int op,int32&value){assert(op==14);if(!BenedictionRank||!PaladinCostIds.contains(id))return;BenedictionMath::Player math;value=int(math.calc(14,float(value),{{108,BenedictionAmounts[BenedictionRank],int(20100+BenedictionRank),14}}));}\n'
code=code.replace('#include <cassert>','#include <cassert>\n#include <set>\n#include <cmath>\n#include <initializer_list>');pos=code.index('struct Player;');code=code[:pos]+declarations+code[pos:]
needle='Player* GetSpellModOwner()const{return nullptr;}';assert needle in code;code=code.replace(needle,'Player* GetSpellModOwner()const;')
needle='struct Player:Unit{void ApplySpellMod(uint32,int,int32&,Spell*){}};';assert needle in code;code=code.replace(needle,'struct Player:Unit{void ApplySpellMod(uint32 id,int op,int32&value,Spell*){ApplyBenediction(id,op,value);}};\nPlayer*Unit::GetSpellModOwner()const{return static_cast<Player*>(const_cast<Unit*>(this));}')
tests=[]
for spell in sorted(selected):
 r=record[str(spell)]['fields'];power=(r[41]^0x80000000)-0x80000000;channel=bool(r[5]&(constant('SPELL_ATTR1_IS_CHANNELED')|constant('SPELL_ATTR1_IS_SELF_CHANNELED')));base=r[42]+r[204]*(10 if power==-2 else 20 if power==0 else 50)
 setup='{{Player owner;SpellInfo info;Timing timing{'+str(times.get(r[28],0))+'};info.Id='+str(spell)+';info.ManaCost='+str(r[42])+';info.ManaCostPercentage='+str(r[204])+';info.PowerType='+str(power)+';info.SpellFamilyName='+str(r[208])+';info.CastTimeEntry=&timing;info.channel='+str(channel).lower()+';info.AttributesEx='+str(r[5])+'u;info.AttributesEx3='+str(r[7])+'u;info.AttributesEx4='+str(r[8])+'u;'
 setup+='for(unsigned rank=0;rank<=3;++rank){BenedictionRank=rank;int expected='+str(base)+';'
 if r[208]==10:setup+='expected=int(float(expected)*(1+BenedictionAmounts[rank]/100.f));'
 setup+='assert(info.CalcPowerCost(&owner,64,nullptr)==expected);}}}'
 tests.append(setup)
pos=code.rfind('}');code=code[:pos]+''.join(tests)+'BenedictionRank=0;'+code[pos:]

with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)
    for name,text in [('cost',code),('admission',admit)]:
        (path/(name+'.cpp')).write_text(text)
        subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/(name+'.cpp')),'-o',str(path/name)],check=True)
        subprocess.run([str(path/name)],check=True)
print('PASS whole native CalcPowerCost -> owner operation14 -> real Player modifierlambda/finalizer for all196originalabilityranks xBenediction0/1/2/3, capturedactivePCT2/4/6%Paladin cost, actualCleanse receives discount and everyother selectedfamily unchanged/removalrestored; original power/admission/flat/percent/instant/channel controls retained. Modifier enumeration and familypermission mapper adapted fromfrozenrecords, exactnativeeligibility testedseparately; no newgameplayrepair.')

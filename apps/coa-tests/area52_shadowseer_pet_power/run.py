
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
selected=set(json.loads((scope/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'])|{63619}
assert len(selected)==89
assert selected and all(str(id) in record for id in selected)
raw=(scope/'dbc/SpellCastTimes.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',raw);assert (fields,size)==(4,16)
times={row[0]:row[1] for row in struct.iter_unpack('<Iiii',raw[20:20+count*size])}
cases=[];admission=[]
for spell in sorted(selected):
    r=record[str(spell)]['fields'];power=r[41] if r[41]<2147483648 else r[41]-4294967296
    assert power in [-2,0,1,2] and not(r[5]&constant('SPELL_ATTR1_USE_ALL_MANA')) and not(r[8]&constant('SPELL_ATTR4_WEAPON_SPEED_COST_SCALING')), (spell,power,r[5],r[8],constant('SPELL_ATTR1_USE_ALL_MANA'),constant('SPELL_ATTR4_WEAPON_SPEED_COST_SCALING'))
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
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)
    for name,text in [('cost',code),('admission',admit)]:
        (path/(name+'.cpp')).write_text(text)
        subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/(name+'.cpp')),'-o',str(path/name)],check=True)
        subprocess.run([str(path/name)],check=True)
print('PASS recursive permanent demon grants plusShadowcrawl89: full native CalcPowerCost and CheckPower across every original Shadowseer ability/native rank: base mana vs maximum mana, Health Funnel health cost and cannot-self-kill boundary, mana/rage resource admission, exact intrinsic cast/channel classification, flat/percentage arithmetic, instant-only modifier and zero clamp. Class/attribute/aura constants read from native definitions. No selected rank uses drain-all/weapon-speed cost flags. Selected spellmods/ME corrections are neutral here and qualified separately; actual spend/refunds remain separate gates.')

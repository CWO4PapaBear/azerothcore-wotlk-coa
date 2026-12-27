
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
records=json.loads((scope/'dependency-records.json').read_text())
ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text())
raw=(scope/'dbc/SpellRange.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',raw)
assert (fields,size)==(40,160)
ranges={struct.unpack_from('<I',raw,20+i*size)[0]:struct.unpack_from('<4f',raw,24+i*size) for i in range(count)}
row=records['954831']['fields'];assert row[95:97]==[56,107] and row[111]==5 and row[81]+row[75]==28
targets=[spell for first,spell,rank in ranks if first in [17364,978823]]+[403,133]
assert len(targets)==18 and all(ranges[records[str(spell)]['fields'][46]][2]==5 for spell in targets[:-2])
setup=[]
for enabled in [False,True]:
    setup.append('{SpellInfo talent;talent.Id=954831;talent.SpellFamilyName=11;')
    for i in range(3):
        signed=lambda value:value if value<2147483648 else value-4294967296
        setup.append(f'talent.Effects[{i}]={{{i},{row[71+i]},{row[95+i]},{signed(row[80+i])},{signed(row[74+i])},{row[110+i]},flag96({row[122+i*3]},{row[123+i*3]},{row[124+i*3]})}};')
    setup.append('Area52WindMetadataEnabled='+str(enabled).lower()+';ConfigureArea52WindTalents(&talent);')
    for target in targets:
        r=records[str(target)]['fields'];base=ranges[r[46]];extra=(25 if enabled else 28) if target not in [403,133] else 0
        setup.append('{SpellInfo target;target.Id='+str(target)+';target.SpellFamilyName='+str(r[208])+';target.SpellFamilyFlags=flag96('+','.join(map(str,r[209:212]))+');FixtureRange range{{'+str(base[2])+'f,'+str(base[3])+'f}};target.RangeEntry=&range;Player actor;actor.activeTalent=&talent;actor.activeTarget=&target;Unit caster;caster.owner=&actor;')
        setup.append(f'assert(target.GetMaxRange(false,&caster,nullptr)=={base[2]+extra}f);assert(target.GetMaxRange(true,&caster,nullptr)=={base[3]+extra}f);assert(target.GetMaxRange(false,nullptr,nullptr)=={base[2]}f);target.RangeEntry=nullptr;assert(target.GetMaxRange(false,&caster,nullptr)==0);'+'}')
    setup.append('}')
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();player=player[player.index('void Player::ApplyTargetedSpellModTrackingDamage('):]
aggregation=function(player,'auto calculateSpellMod =')+';';start=player.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)');final=player[start:player.index('\n}',start)]
spellinfo=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();shared=(root/'src/server/shared/SharedDefines.h').read_text()
parts={'ENUMS':function((root/'src/server/game/Spells/SpellDefines.h').read_text(),'enum SpellModOp')+';'+function(shared,'enum Classes')+';'+function(shared,'enum SpellDmgClass')+';', 'METADATA':function((root/'src/server/coa/Area52WindTalents.inc').read_text(),'void ConfigureArea52WindTalents('),'AFFECTED':function(spellinfo,'bool SpellInfo::IsAffected('),'AGGREGATION':aggregation,'FINAL':final,'EFFECT_ROUTE':function((root/'src/server/game/Entities/Unit/Unit.cpp').read_text(),'float Unit::ApplyEffectModifiers('),'MAX_RANGE':function(spellinfo,'float SpellInfo::GetMaxRange('),'CASES':'\n'.join(setup)}
code=Path(__file__).with_name('range.cpp').read_text()
for key,value in parts.items():code=code.replace('@'+key+'@',value)
cooldown=Path(__file__).with_name('cooldown.cpp').read_text()
cooldown=cooldown.replace('@NATIVE@',(root/'src/server/coa/Area52AirAscendance.inc').read_text()).replace('@HOOKS@',function((root/'src/server/game/Scripting/ScriptDefines/AllSpellScript.h').read_text(),'enum AllSpellHook')+';')
cooldown=cooldown.replace('@ROOTS@','\n'.join(f'roots[{spell}]={first};' for first,spell,rank in ranks))
eligible=[spell for first,spell,rank in ranks if first in [403,421,8042,8050,8056]]
assert len(eligible)>20
cooldown=cooldown.replace('@CASTS@',','.join(str(spell)+'u' for spell in eligible))
wire=(root/'src/server/coa/AscensionHeroShaman.cpp').read_text();assert wire.count('new area52_air_ascendance();')==1 and '#include "Area52AirAscendance.inc"' in wire
spell=(root/'src/server/game/Spells/Spell.cpp').read_text();assert 'OnSpellBeforeEffects(this, m_caster, m_spellInfo)' in spell
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)
    for name,text in [('range',code),('cooldown',cooldown)]:
        (path/(name+'.cpp')).write_text(text)
        subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/(name+'.cpp')),'-o',str(path/name)],check=True)
        subprocess.run([str(path/name)],check=True)
print('PASS native Air Ascendance range consumer: all8Stormstrike and8LightningBlade ranks nominal30yd, disabled-realm33yd retained, other spells/null controls. Native validated-before-effects callback resets owned Stormstrike/replacement cooldowns for all Shock/LB/CL ranks, repeated callback, missing/foreign aura, triggered/unrelated/NPC/realm/world controls. Spellmod/group/ownership and cooldown storage services are adapters; extra Nature damage remains owner-decision pending.')

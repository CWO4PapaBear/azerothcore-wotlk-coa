from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();defs=(root/'src/server/shared/SharedDefines.h').read_text();uh=(root/'src/server/game/Entities/Unit/Unit.h').read_text();ad=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();creature=(root/'src/server/game/Entities/Creature/CreatureData.h').read_text()
enums='\n'.join(block(defs,'enum '+name)+';' for name in ['DiminishingReturnsType','DiminishingGroup']);enums+=block(uh,'enum DiminishingLevels')+';'
keys=['DiminishingGroup GetDiminishingReturnsGroupForSpell(','DiminishingReturnsType GetDiminishingReturnsGroupType(','bool IsDiminishingReturnsGroupDurationLimited(','int32 GetDiminishingReturnsLimitDuration('];native='\n'.join(block(mgr,key) for key in keys)+'\n'+block(unit,'float Unit::ApplyDiminishingToDuration(')
names=set(re.findall(r'\b(?:SPELL_AURA|SPELLFAMILY|MECHANIC|CREATURE_FLAG_EXTRA)_[A-Z0-9_]+\b',native));constants=[]
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs+ad+creature);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());data=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',data);durations={r[0]:r[1] for r in struct.iter_unpack('<'+str(f)+'I',data[20:20+n*z])};cases=[]
for id in next(row for row in q if row['key']=='ability:2765')['all_ranks']:
 r=records[str(id)]['fields'];assert r[208]==5 and r[210]&512 and r[86]==6 and all(r[95+i] in [0,22,87] for i in range(3));duration=durations[r[40]];assert duration>120000
 cases.append('Run('+','.join(map(str,[id,r[208],*r[209:212],duration]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@CONSTANTS@',''.join(constants)).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all5native CurseElements ranks: whole GetDiminishingReturnsGroupForSpell/GroupType/IsDurationLimited/LimitDuration and UnitApplyDiminishingToDuration, actualfamily/flags/base durations. Area52player20s/legacy120s, eachDRlevel no repeatedhalving forLIMITONLY,19.999/20/20.001s, normalNPCfull, playerownedpets and casterowner caps, NPCsource/noGroup/permanent/unrelatedTongues/Exhaustion controls; cachedEnable/positivity/mechanic/owner/type services adapted, caller source-traced nativeDoSpellHit uses these exactfunctions.')

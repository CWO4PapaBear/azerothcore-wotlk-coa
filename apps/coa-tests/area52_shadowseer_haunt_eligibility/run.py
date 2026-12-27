from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());roots={id:first for first,id,rank in json.loads((scope/'ranks-effective-shadowseer.json').read_text())};setup=[];cases=[]
for id,row in records.items():
 r=row['fields'];setup.append('{auto&s=manager.rows['+id+'];s.Id='+id+';s.SpellFamilyName='+str(r[208])+';s.SchoolMask='+str(r[225])+';s.SpellFamilyFlags={'+','.join(map(str,r[209:212]))+'};')
 for i in range(3):setup.append('s.Effects['+str(i)+'].SpellClassMask={'+','.join(map(str,r[122+3*i:125+3*i]))+'};s.Effects['+str(i)+'].MiscValue='+str(r[110+i])+';s.Effects['+str(i)+'].ApplyAuraName='+str(r[95+i])+';')
 setup.append('}')
selected={id for row in queue if row['kind']=='ability' for id in row['all_ranks']}
selected.update(int(id) for id in records if roots.get(int(id),int(id)) in [27285,47960,58381,49821])
for id in sorted(selected):
 r=records[str(id)]['fields'];damaging=any(e in [2,9,17,31,58,121] for e in r[71:74]) or any(a in [3,53,89] for a in r[95:98])
 if not damaging:continue
 expected=roots.get(id,id) in [172,689,1120,27243,27285,47960]
 cases.append('Check('+str(id)+','+str(expected).lower()+');')
haunts=next(x for x in queue if x['key']=='ability:3680')['all_ranks']
for id in haunts:
 r=records[str(id)]['fields'];assert r[73]==6 and r[97]==271 and r[82]+r[76]==20 and r[112]==0
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();section=unit[unit.index('    // From caster spells',unit.index('uint32 Unit::SpellDamageBonusTaken(')):];taken=block(section,'    if (caster)')
native='\n'.join([block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsAffected('),block((root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'bool AuraEffect::IsAffectedOnSpell('),block(unit,'float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function')])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FUNCTIONS@',native).replace('@TAKEN@',taken).replace('@SETUP@',''.join(setup)).replace('@CASES@',''.join(cases)).replace('@HAUNTS@',','.join(str(x)+'u' for x in haunts))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all4native Haunt ranks20%: whole native IsAffectedOnSpell/SpellInfo family masks and GetTotalAuraMultiplier plus exact caster-vulnerability block, allselecteddamagingranks and recursiveMF/MS/Shadowflame/Seed payloads. OwnWarlockShadowDOTspells including DrainSoul and all3Seedexplosions included; directBolt/burn/fury/PriestShadow and wrongcaster/null absent; nativeMisc0 uses family/spell masks rather than an additional school gate, convertedSeed/mixedschool keep eligibility; twoforeign/own debuffs separate. Haunt has no captured stackgroup; unrelatedhunter/pet/followup services neutral, outside damage pipeline separately qualified. Retain existing Seed explosion bonus and disclose it.')

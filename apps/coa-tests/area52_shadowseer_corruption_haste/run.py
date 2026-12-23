from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();header=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());rows={r['key']:r for r in queue};setup=[];tests=[]
for id in [17810,17811,17812]:
 r=records[str(id)]['fields'];assert r[80]+1==3*(id-17809) and r[81]+1==id-17809
 assert (r[73]==6 and r[97]==316 and r[128:131]==[2,0,0]) == (id==17812)
for row in queue:
 if row['kind']!='ability':continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields'];setup.append('{auto& s=spells['+str(id)+'];s.Id='+str(id)+';s.SpellFamilyName='+str(r[208])+';s.SpellFamilyFlags={'+','.join(str(x)+'u' for x in r[209:212])+'};s.Effects[0].Amplitude=3000;}')
  tests.append('assert(caster.HasAuraTypeWithAffectMask(SPELL_AURA_PERIODIC_HASTE,&spells.at('+str(id)+'))=='+str(row['key']=='ability:2676').lower()+');')
functions='\n'.join([block(info,'bool SpellInfo::IsAffected('),block(unit,'bool Unit::HasAuraTypeWithAffectMask('),block(unit,'bool Unit::HasDurationShorteningPeriodicHaste('),block(unit,'float Unit::GetPeriodicHasteMultiplier('),block(effects,'void AuraEffect::CalculatePeriodic(')])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUM@',block(header,'enum AuraType')+';').replace('@FUNCTIONS@',functions).replace('@SETUP@',''.join(setup)).replace('@TARGETS@',''.join(tests)).replace('@CORRUPTION@',','.join(str(x)+'u' for x in rows['ability:2676']['all_ranks']))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS ImprovedCorruption all3native rank amounts3/6/9%damage and1/2/3ppSeedcrit, rank3only periodic-haste aura316 Corruption mask. Whole native CalculatePeriodic, Unit haste admission/duration predicate/multiplier: allselected ability rank targets, everyCorruption rank, zero/20/50/100%haste, initial/reapply/load/removal/nullcaster. Mask effect adapter delegates actual native SpellInfo::IsAffected; external period scripts neutral, generic refresh and payload gates separate.')

from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
priest=(root/'src/server/scripts/Spells/spell_priest.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();spellinfo=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
native='\n'.join([block(spellinfo,'bool SpellInfo::IsAffected('),block(unit,'int32 Unit::HealBySpell('),block(priest,'void HealFromVampiricEmbrace('),block(priest,'class spell_pri_vampiric_embrace :')+';',block(priest,'class spell_pri_vampiric_embrace_target :')+';'])
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());assert not any(277003 in row['all_ranks'] for row in q);setup=[];cases=[];r=records['15286']['fields'];assert r[80]+r[74]==10
for id in sorted({id for row in q if row['kind']=='ability' for id in row['all_ranks']}):
 r=records[str(id)]['fields'];setup.append('{auto&s=manager.rows['+str(id)+'];s.Id='+str(id)+';s.SpellFamilyName='+str(r[208])+';s.SpellFamilyFlags=flag96('+','.join(map(str,r[209:212]))+');s.school='+str(r[225])+';}')
 if any(e==2 for e in r[71:74]) or any(a in [3,53] for a in r[95:98]):
  expected=id in {int(key) for key,rec in records.items() if rec['name'] in ['Mind Blast','Shadow Word: Death','Shadow Word: Pain','Vampiric Touch']}
  cases.append('Check('+str(id)+','+str(expected).lower()+');')
assert 'RegisterSpellScript(spell_pri_vampiric_embrace);' in priest and 'RegisterSpellScript(spell_pri_vampiric_embrace_target);' in priest
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@SETUP@',''.join(setup)).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native VampiricEmbrace AuraScript/targetSpellScript/HealFromVampiricEmbrace/SpellInfoIsAffected/UnitHealBySpell. Allselecteddamagingranks: positiveown single-target PriestShadow MB/SWD/SWP/VT admitted; WarlockShadow, MSAOEflag, nonschool, foreign/null/zero rejected; unselected bleedgrant84471/Vampirism277003 disabled.10%self/2%party snapshot, wide damage arithmetic and independent5%ownerHP ceiling, finalcap after local/scaled/scripted healing modifiers, absorb/overheal/log/effectiveheal; legacy uncapped and unrelatedspell cap isolation; casterremoved from partylist, hook/Validate/missinghelper guards. Damage/event/nearbyworld/health/packet services adapted; unselectedVampirism branch compiled but not exercised; helper outgoing scaling/partyadmission separate.')

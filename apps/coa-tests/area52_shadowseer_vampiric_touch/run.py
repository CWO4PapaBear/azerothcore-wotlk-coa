from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_priest.cpp').read_text();native=block(s,'class spell_pri_vampiric_touch : public AuraScript')+';'
assert 'RegisterSpellScript(spell_pri_vampiric_touch);' in s
assert '-34914\tspell_pri_vampiric_touch' in (scope/'sql/scripts.tsv').read_text()
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ranks=next(x['all_ranks'] for x in queue if x['key']=='ability:3552');cases=[]
for id in ranks:
 r=records[str(id)]['fields'];assert r[72]==6 and r[96]==3 and r[99]==3000
 cases.append('Run('+str(id)+','+str(r[81]+r[75])+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CLASS@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS complete native VampiricTouch AuraScript all5 ranks, actual binding/Register/Validate/missinghelper; own positive MindBlast admitted, foreign/null/wrongtarget/family/mask/zero/nodamage rejected on Area52, existing othermode unchanged. Full native dispel callback gives8x the effect1 CalcValue result, correct caster/afflicted target/sourceAura/helper and nullcaster/owner/effect controls; CalcValue and spell transport adapted, periodic payload/replenishment target-selection/scaling separate gates. No qualification claim from this fixture alone.')

from pathlib import Path
import json,os,re,struct,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();mgr=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text();native='\n'.join(block(unit,m) for m in ['uint32 Unit::SpellHealingBonusDone(', 'float Unit::CalculateLevelPenalty('])
native+='\n'+block((ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text(),'float SpellEffectInfo::CalcValueMultiplier(')
tick=block(effects,'void AuraEffect::HandlePeriodicHealAurasTick(');snapshot=effects[effects.index('            case SPELL_AURA_PERIODIC_HEAL:',effects.index('int32 AuraEffect::CalculateAmount(')):];snapshot=snapshot[:snapshot.index('                break;')+len('                break;')]
defs=(ROOT/'src/server/shared/SharedDefines.h').read_text()+(ROOT/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(ROOT/'src/server/game/Spells/SpellDefines.h').read_text()+(ROOT/'src/server/game/Spells/SpellMgr.h').read_text();names=set(re.findall(r'\b(?:SPELL_AURA|SPELLFAMILY|SPELLMOD|SPELL_ATTR[0-9]+|SPELL_EFFECT|SPELL_DAMAGE_CLASS|SPELL_SCHOOL_MASK|CLASS|PROC_EX|PROC_FLAG)_[A-Z0-9_]+\b',native+tick+snapshot));constants=[block(defs,'enum SpellSchools')+';',block(defs,'enum SpellSchoolMask')+';']
for name in sorted(n for n in names if not n.startswith('SPELL_SCHOOL_MASK_')):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());ranks=next(x for x in q if x['kind']=='ability' and x['id']==2715)['all_ranks'];cases=[]
for id in ranks:
 r=records[str(id)]['fields'];assert r[71]==6 and r[95]==53
 gain=struct.unpack('<f',struct.pack('<I',r[101]))[0];assert gain==1
 coeff=struct.unpack('<f',struct.pack('<I',r[229]))[0];amount=r[80]+(1 if r[74] else 0)
 cases.append('{'+f'SpellInfo info;info.Id={id};info.SpellFamilyName={r[208]};info.DmgClass={r[213]};info.SpellLevel={r[39]};info.BaseLevel={r[38]};info.MaxLevel={r[37]};info.ManaPerSecond={r[44]};info.SchoolMask={r[225]};info.Effects[0].Effect=6;info.Effects[0].ApplyAuraName=53;info.Effects[0].BonusMultiplier={coeff}f;info.Effects[0].ValueMultiplier={gain}f;Run(info,{amount});'+'}')
bonuses=[]
for line in (scope/'sql/bonus.tsv').read_text().splitlines():
 v=line.split('\t');bonuses.append('manager.bonus['+v[0]+']={'+','.join(str(float(x))+'f' for x in v[1:5])+'};')
roots=['manager.roots['+str(id)+']='+str(root)+';' for root,id,rank in json.loads((scope/'ranks-effective-shadowseer.json').read_text())]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native).replace('@TICK@',tick).replace('@SNAPSHOT@',snapshot).replace('@BONUSES@','\n'.join(bonuses+roots)).replace('@CASES@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all9DrainLife ranks whole SpellHealingBonusDone and CalcValueMultiplier:actual100percent resolved-damage heal ratio, no duplicate flat healingpower/SP contribution, legitimate outgoing healingpercent applies once, level/SP/amount controls. Damage snapshot/tick andincomingarmor healing separate native suites; spellmod/stat/percentage enumerations adapted.')

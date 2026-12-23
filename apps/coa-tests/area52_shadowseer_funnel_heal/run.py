from pathlib import Path
import json,os,re,struct,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();mgr=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text();native='\n'.join(block(unit,m) for m in ['uint32 Unit::SpellHealingBonusDone(', 'float Unit::CalculateLevelPenalty('])
tick=block(effects,'void AuraEffect::HandlePeriodicHealAurasTick(');snapshot=effects[effects.index('            case SPELL_AURA_PERIODIC_HEAL:',effects.index('int32 AuraEffect::CalculateAmount(')):];snapshot=snapshot[:snapshot.index('                break;')+len('                break;')]
defs=(ROOT/'src/server/shared/SharedDefines.h').read_text()+(ROOT/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(ROOT/'src/server/game/Spells/SpellDefines.h').read_text()+(ROOT/'src/server/game/Spells/SpellMgr.h').read_text();names=set(re.findall(r'\b(?:SPELL_AURA|SPELLFAMILY|SPELLMOD|SPELL_ATTR[0-9]+|SPELL_EFFECT|SPELL_DAMAGE_CLASS|SPELL_SCHOOL_MASK|CLASS|PROC_EX|PROC_FLAG)_[A-Z0-9_]+\b',native+tick+snapshot));constants=[block(defs,'enum SpellSchools')+';',block(defs,'enum SpellSchoolMask')+';']
for name in sorted(n for n in names if not n.startswith('SPELL_SCHOOL_MASK_')):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());ranks=next(x for x in q if x['kind']=='ability' and x['id']==2726)['all_ranks'];cases=[]
for id in ranks:
 r=records[str(id)]['fields'];assert r[6]&0x800 and r[71]==6 and r[95]==8
 coeff=struct.unpack('<f',struct.pack('<I',r[229]))[0];amount=r[80]+(1 if r[74] else 0)
 cases.append('{'+f'SpellInfo info;info.Id={id};info.SpellFamilyName={r[208]};info.DmgClass={r[213]};info.SpellLevel={r[39]};info.BaseLevel={r[38]};info.MaxLevel={r[37]};info.ManaPerSecond={r[44]};info.SchoolMask={r[225]};info.Effects[0].Effect=6;info.Effects[0].ApplyAuraName=8;info.Effects[0].BonusMultiplier={coeff}f;Run(info,{amount});'+'}')
bonuses=[]
for line in (scope/'sql/bonus.tsv').read_text().splitlines():
 v=line.split('\t');bonuses.append('manager.bonus['+v[0]+']={'+','.join(str(float(x))+'f' for x in v[1:5])+'};')
roots=['manager.roots['+str(id)+']='+str(root)+';' for root,id,rank in json.loads((scope/'ranks-effective-shadowseer.json').read_text())]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native).replace('@TICK@',tick).replace('@SNAPSHOT@',snapshot).replace('@BONUSES@','\n'.join(bonuses+roots)).replace('@CASES@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Health Funnel native outgoing snapshot line, whole SpellHealingBonusDone and whole periodic-heal tick on all9 ranks: SP coefficients/level penalty, effective heal/overheal/absorb/log/threat, actual self-health drain including low effective heal/full pet health, immunity/dead caster/dead target, unit snapshot/no duplicate SP and dynamic snapshot controls. Aura/stat/target mitigation/log packet/DealHeal/DealDamage services adapted; generic upkeep test is NOT evidence of Funnel health drain.')

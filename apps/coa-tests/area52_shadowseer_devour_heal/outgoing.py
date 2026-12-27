from pathlib import Path
import json,os,re,struct,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();mgr=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text();native=block((ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectHeal(')+'\n'+'\n'.join(block(unit,m) for m in ['uint32 Unit::SpellHealingBonusDone(', 'float Unit::CalculateLevelPenalty('])
tick=block(effects,'void AuraEffect::HandlePeriodicHealAurasTick(');snapshot=effects[effects.index('            case SPELL_AURA_PERIODIC_HEAL:',effects.index('int32 AuraEffect::CalculateAmount(')):];snapshot=snapshot[:snapshot.index('                break;')+len('                break;')]
defs=(ROOT/'src/server/game/Spells/Spell.h').read_text()+(ROOT/'src/server/shared/SharedDefines.h').read_text()+(ROOT/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(ROOT/'src/server/game/Spells/SpellDefines.h').read_text()+(ROOT/'src/server/game/Spells/SpellMgr.h').read_text();names={'AURA_STATE_SWIFTMEND'}|set(re.findall(r'\b(?:SPELL_AURA|SPELLFAMILY|SPELLMOD|SPELL_ATTR[0-9]+|SPELL_EFFECT|SPELL_DAMAGE_CLASS|SPELL_SCHOOL_MASK|CLASS|PROC_EX|PROC_FLAG)_[A-Z0-9_]+\b',native+tick+snapshot));constants=[block(defs,'enum SpellSchools')+';',block(defs,'enum SpellSchoolMask')+';']
constants.append(block((ROOT/'src/server/game/Spells/Spell.h').read_text(),'enum SpellEffectHandleMode')+';')
for name in sorted(n for n in names if not n.startswith('SPELL_SCHOOL_MASK_') and n!='SPELL_EFFECT_HANDLE_LAUNCH_TARGET'):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());ranks=[19658];cases=[]
f=records['19658']['fields'];assert f[71]==10 and f[208]==0 and f[225]==32
coeff=struct.unpack('<f',struct.pack('<I',f[229]))[0];assert abs(coeff-.3)<.000001
heals=[]
for id in json.loads((scope/'pet-recursive-dependencies.json').read_text())['pet_granted_spells']:
 row=records[str(id)]
 if row['name']!='Devour Magic':continue
 r=row['fields'];heals.append((r[81]^0x80000000)-0x80000000+r[75])
assert len(heals)==7
for heal in heals:
 cases.append('{SpellInfo info;info.Id=19658;info.SpellFamilyName=0;info.DmgClass='+str(f[213])+';info.SpellLevel='+str(f[39])+';info.BaseLevel='+str(f[38])+';info.MaxLevel='+str(f[37])+';info.SchoolMask=32;info.Effects[0].Effect=10;info.Effects[0].ApplyAuraName=0;info.Effects[0].BonusMultiplier='+str(coeff)+'f;Run(info,'+str(heal)+');}')

bonuses=[]
for line in (scope/'sql/bonus.tsv').read_text().splitlines():
 v=line.split('\t');bonuses.append('manager.bonus['+v[0]+']={'+','.join(str(float(x))+'f' for x in v[1:5])+'};')
roots=['manager.roots['+str(id)+']='+str(root)+';' for root,id,rank in json.loads((scope/'ranks-effective-shadowseer.json').read_text())]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native).replace('@TICK@',tick).replace('@SNAPSHOT@',snapshot).replace('@BONUSES@','\n'.join(bonuses+roots)).replace('@CASES@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS7DevourMagic actualcustomheal amounts throughwhole native19658EffectHeal andSpellHealingBonusDone/CalculateLevelPenalty withactual30percentSPcoefficient, SP/level/outgoingpercent/incomingpercent andself/owner targetcontrols; invalidphase/deadtarget/missingoriginalcaster/negativepayload rejection. Incomingmodifier math and resolvedhealth/log transport compositional separategates; unselectedSwiftmend/trinket/corruptedhealing branches neutral.')

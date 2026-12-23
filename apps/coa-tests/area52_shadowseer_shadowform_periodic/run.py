from pathlib import Path
import json,re,subprocess,tempfile
r=Path(__file__).resolve().parents[3];h=Path(__file__).parent
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
e=(r/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();u=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=(r/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();s=(r/'src/server/game/Spells/SpellInfo.cpp').read_text()
native='\n'.join([extract(s,'bool SpellInfo::IsAffected('),extract(e,'bool AuraEffect::IsAffectedOnSpell('),extract(u,'bool Unit::HasAuraTypeWithAffectMask('),extract(u,'bool Unit::HasDurationShorteningPeriodicHaste('),extract(u,'float Unit::GetPeriodicHasteMultiplier('),extract(e,'void AuraEffect::CalculatePeriodic('),extract(e,'float AuraEffect::CalcPeriodicCritChance('),extract(a,'void Aura::RefreshDuration(')])
constants=sorted(set(re.findall(r'\b(?:SPELL_[A-Z0-9_]+|SPELLMOD_[A-Z0-9_]+|SPELLFAMILY_ROGUE|BASE_ATTACK|OFF_ATTACK|RANGED_ATTACK|INVTYPE_2HWEAPON|UNIT_MOD_CAST_SPEED|EFFECT_0|EFFECT_1|EFFECT_2|UNIT_AURA_TYPE|MAX_SPELL_EFFECTS|IN_MILLISECONDS|ASCENSION_SPELL_WEAVER_FORM_PERIODIC_HASTE)\b',native)))
values={'SPELL_AURA_PERIODIC_DAMAGE':3,'SPELL_AURA_PERIODIC_LEECH':53,'SPELL_AURA_PERIODIC_HEAL':8,'SPELL_AURA_PERIODIC_HASTE':316,'SPELL_AURA_ABILITY_PERIODIC_CRIT':286,'SPELLFAMILY_ROGUE':8,'MAX_SPELL_EFFECTS':3,'IN_MILLISECONDS':1000,'ASCENSION_SPELL_WEAVER_FORM_PERIODIC_HASTE':804981,'EFFECT_2':2}
definitions=(r/'src/server/shared/SharedDefines.h').read_text()+(r/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(r/'src/server/game/Spells/SpellDefines.h').read_text()
values.update(EFFECT_0=0,EFFECT_1=1,UNIT_AURA_TYPE=0)
for name in constants:
 match=re.search(r'\b'+name+r'\s*(?:=\s*)?(0x[0-9a-fA-F]+|[0-9]+)',definitions)
 if match:values[name]=int(match[1],0)
const='\n'.join('constexpr int '+x+'='+str(values.get(x,10000+i))+';' for i,x in enumerate(constants))

rows=json.loads((h/'records.json').read_text());init=[]
import os,struct
scope=Path(os.environ['SHADOWSEER_SCOPE']);current=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());shadow_ids=[id for row in queue if row['kind']=='ability' and row['id'] in [2703,3552] for id in row['all_ranks']]
for id in shadow_ids:rows[str(id)]={'record':current[str(id)]['fields']}
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',raw[20:20+n*z])}
shadow_cases=','.join('{'+str(id)+','+str(durations[current[str(id)]['fields'][40]])+'}' for id in shadow_ids)
for k,v in rows.items():
 z=v['record'];init.append('{auto&s=spells['+k+'];s.Id='+k+';s.SpellFamilyName='+str(z[208])+';s.SpellFamilyFlags={'+','.join(map(str,z[209:212]))+'};')
 for i in range(3):init.append('s.Effects['+str(i)+']={'+','.join(map(str,[z[71+i],z[95+i],z[98+i]]))+',{'+','.join(map(str,z[122+3*i:125+3*i]))+'}};')
 init.append('}')
code=(h/'harness.cpp').read_text().replace('@CONSTANTS@',const).replace('@NATIVE@',native).replace('@INIT@',''.join(init)).replace('@SHADOWRANKS@',shadow_cases)
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'test.cpp';f.write_text(code);subprocess.run(['c++','-std=c++20',str(f),'-o',str(f.with_suffix(''))],check=True);subprocess.run([str(f.with_suffix(''))],check=True)
assert 'SetCritChance(CalcPeriodicCritChance(' in e
assert 'aurEff->CalculatePeriodicData();' in extract(a,'void Aura::RefreshTimers(')
print('PASS native periodic timing/duration and critical eligibility: talent ranks, records, Jadefire inheritance, removal/relearn, refresh/load, wrongfamily and target critical suppression. Active DoTs retain native snapshots until refresh.')

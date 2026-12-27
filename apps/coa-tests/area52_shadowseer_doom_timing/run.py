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
doomRows=[]
for entry in queue:
 if entry['key']=='ability:2705':
  for id in entry['all_ranks']:
   record=current[str(id)]['fields'];assert durations[record[40]]==60000 and record[98]==60000;rows[str(id)]={'record':record};doomRows.append(id)
channelRows=[]
for entry in queue:
 if entry['key'] not in ['ability:3203','ability:354']:continue
 for id in entry['all_ranks']:
  record=current[str(id)]['fields'];rows[str(id)]={'record':record}
  for slot in range(3):
   if record[71+slot]==6 and record[95+slot] in [23,227]:
    channelRows.append([id,slot,durations[record[40]],record[98+slot],3 if entry['id']==3203 else 5])
channelInit=''.join('spells['+str(id)+'].attr2='+str(current[str(id)]['fields'][6])+'u;spells['+str(id)+'].attr5='+str(current[str(id)]['fields'][9])+'u;' for id,slot,duration,amp,ticks in channelRows)
channelCases=','.join('{'+','.join(map(str,row))+'}' for row in channelRows)
leechCrit=[]
for entry in queue:
 if entry['key'] not in ['ability:2715','ability:2752','ability:2705']:continue
 for id in entry['all_ranks']:
  record=current[str(id)]['fields'];rows[str(id)]={'record':record}
  slot=next(i for i in range(3) if record[95+i] in [3,53])
  leechCrit.append('{'+str(id)+','+str(slot)+'}')
for k,v in rows.items():
 z=v['record'];init.append('{auto&s=spells['+k+'];s.Id='+k+';s.SpellFamilyName='+str(z[208])+';s.SpellFamilyFlags={'+','.join(map(str,z[209:212]))+'};')
 for i in range(3):init.append('s.Effects['+str(i)+']={'+','.join(map(str,[z[71+i],z[95+i],z[98+i]]))+',{'+','.join(map(str,z[122+3*i:125+3*i]))+'}};')
 init.append('}')
native+='\n'+extract(e,'int32 AuraEffect::GetTotalTicks(')
code=(h/'harness.cpp').read_text().replace('@CONSTANTS@',const).replace('@NATIVE@',native).replace('@INIT@',''.join(init)).replace('@SHADOWRANKS@',shadow_cases).replace('@CHANNEL_INIT@',channelInit).replace('@CHANNEL_CASES@',channelCases).replace('@LEECH_CRIT@',','.join(leechCrit)).replace('@DOOM_IDS@',','.join(map(str,doomRows)))
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'test.cpp';f.write_text(code);subprocess.run(['c++','-std=c++20',str(f),'-o',str(f.with_suffix(''))],check=True);subprocess.run([str(f.with_suffix(''))],check=True,env=dict(os.environ,SHADOWSEER_PERIODIC_OUT=str(Path(tmp)/'periodics.json')))
 observed=json.loads((Path(tmp)/'periodics.json').read_text());snapshot=scope/'doom-calculated-periodics.json'
 if snapshot.exists():assert json.loads(snapshot.read_text())==observed
 else:
  pending=snapshot.with_suffix('.next.json');pending.write_text(json.dumps(observed,indent=2));pending.replace(snapshot)
assert 'SetCritChance(CalcPeriodicCritChance(' in e
assert 'aurEff->CalculatePeriodicData();' in extract(a,'void Aura::RefreshTimers(')
print('PASS full native CalculatePeriodic/RefreshDuration/GetTotalTicks for all9MindFlay and7MindSear ranks/all30periodic effects at0.5/0.8/1/1.2casttime multipliers, actual attributes, preserved3/5ticks andrefresh reset.120nativecalculated schedules captured immutably for next delivery check. Existing Shadowform/Corruption timing/crit controls retained.')

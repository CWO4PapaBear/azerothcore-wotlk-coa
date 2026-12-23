from pathlib import Path
import json,struct,os,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();aura=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();hunter=(ROOT/'src/server/scripts/Spells/spell_hunter.cpp').read_text();defs=(ROOT/'src/server/shared/SharedDefines.h').read_text()
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());funnel=next(x for x in queue if x['id']==2726 and x['kind']=='ability');rows=[]
for id in funnel['all_ranks']:
 r=records[str(id)]['fields'];assert r[41]==4294967294 and r[44]>0 and r[6]&0x800;rows.append('{'+','.join(map(str,[id,r[42],r[44],r[45]]))+'}')
raw=Path('/data/dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={x[0]:x[1] for x in struct.iter_unpack('<4I',raw[20:20+n*z])};timers=''
for key,r in records.items():
 id=int(key);duration=durations.get(r['fields'][40],0)
 if duration<=0 or duration>=2147483648:continue
 timers+='{Info info;info.Id='+str(id)+';info.ManaPerSecond=0;Aura aura{&info};aura.m_timeCla=0;aura.m_duration='+str(duration)+';aura.maximum='+str(duration)+';aura.Update('+str(duration-1)+',nullptr);assert(aura.m_duration==1);aura.Update(1,nullptr);assert(aura.m_duration==0);aura.Update(1,nullptr);assert(aura.m_duration==0);}'

base=durations[records['760185']['fields'][40]]
for hits in range(11):
 duration=base+hits*500
 timers+='{Info info;info.Id=760185;info.ManaPerSecond=0;Aura aura{&info};aura.m_timeCla=0;aura.m_duration='+str(duration)+';aura.maximum='+str(base)+';aura.Update('+str(duration-1)+',nullptr);assert(aura.m_duration==1);aura.Update(1,nullptr);assert(aura.m_duration==0);aura.Update(1,nullptr);assert(aura.m_duration==0);}'

code=Path(__file__).with_name('harness.cpp').read_text().replace('@POWERS@',block(defs,'enum Powers')+';').replace('@TAKEPOWER@',block(spell,'void Spell::TakePower(')).replace('@CHANNEL@',block(aura,'void Aura::Update(')).replace('@STACK@',block(aura,'bool Aura::ModStackAmount(')).replace('@STUN@',block(unit,'void Unit::SetStunned(')).replace('@APPLYSTUN@',block(effects,'void AuraEffect::HandleAuraModStun(')).replace('@PETLOS@',block(block(hunter,'class spell_hun_check_pet_los :'),'SpellCastResult CheckCast(')).replace('@CASES@',','.join(rows)).replace('@ALLTIMERS@',timers)

timerCases=[]
for row in queue:
 if row['key']=='ability:2713':
  for id in row['all_ranks']:
   assert records[str(id)]['fields'][40]==21
   timerCases.append('{Info info;info.Id='+str(id)+';info.ManaPerSecond=0;Aura aura{&info};aura.m_timeCla=0;aura.m_duration=-1;aura.maximum=-1;aura.Update(1,nullptr);aura.Update(3600000,nullptr);assert(aura.m_duration==-1&&aura.maximum==-1);}')
 if row['key']=='ability:2765':
  for id in row['all_ranks']:
   timerCases.append('{Info info;info.Id='+str(id)+';info.ManaPerSecond=0;Aura aura{&info};aura.m_timeCla=0;aura.m_duration=20000;aura.maximum=20000;aura.Update(19999,nullptr);assert(aura.m_duration==1);aura.Update(1,nullptr);assert(aura.m_duration==0);aura.Update(1,nullptr);assert(aura.m_duration==0);}')
pos=code.index('{',code.index('int main('))+1;code=code[:pos]+''.join(timerCases)+code[pos:]

with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native AuraUpdate exact LesserPact48090thirty-minute,GreaterPact48093thirty-second,Darkness965738ten-second timers; boundary before/at/after expiry. Existing channel/upkeep/stack/LOS/stun controls retained; aura removal dispatch separate lifecycle evidence.')

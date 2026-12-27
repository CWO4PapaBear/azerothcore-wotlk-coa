from pathlib import Path
import os,struct,json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(ROOT/'src/server/coa/AscensionSummonedEffects.cpp').read_text();ai=block(s,'struct npc_ascension_summoned_effect :');methods='\n'.join(block(ai,m).replace(' override','') for m in ['bool Fights(', 'void AttackStart(', 'void EnterEvadeMode(', 'Unit* Owner(', 'void IsSummonedBy(', 'void Place(', 'void UpdateAI(']);summon=block(block(s,'class spell_ascension_summoned_effect_summon :'),'void Summon(')
temp=(ROOT/'src/server/game/Entities/Creature/TemporarySummon.cpp').read_text();init=block(temp,'void TempSummon::InitStats(');init=init[:init.index('    if (!m_Properties)')]+'}\n'
duration=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',duration);dur={r[0]:r[1] for r in struct.iter_unpack('<'+str(f)+'i',duration[20:20+n*z])};record=json.loads((scope/'dependency-records.json').read_text())['92560']['fields'];assert record[71]==28 and record[110]==80624 and record[113]==61
props=(scope/'dbc/SummonProperties.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',props);pr={r[0]:r for r in struct.iter_unpack('<'+str(f)+'I',props[20:20+n*z])};assert pr[61][4]==0
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ROW@',block(s,'Summon const* RowOf(')).replace('@AI@',methods).replace('@SUMMON@',summon).replace('@TEMP_ENUM@',block((ROOT/'src/server/game/Entities/Object/Object.h').read_text(),'enum TempSummonType')+';').replace('@TEMPINIT@',init).replace('@TEMPUPDATE@',block(temp,'void TempSummon::Update(')).replace('@DURATION@',str(dur[record[40]]))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-I'+str(ROOT/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Void Zone descriptor, RowOf, whole summon script, whole native AI init/place/update/attack guards, native TempSummon initial timer/type prefix and whole expiry update: passive stationary owned faction/level, exact duration/modifier/destination/created-spell, no damage or attack AI, wrong source/missing owner/destination rejection, owner logout/map cleanup and timed/dead expiry. Map/registry/grid and unrelated AI behaviors are adapters; actual creature/model/binding rows qualified separately in isolated SQL.')

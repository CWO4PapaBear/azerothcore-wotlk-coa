from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
raw=(scope/'staged/server/Spell.dbc').read_bytes();_,n,f,z,size=struct.unpack_from('<4s4I',raw);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
rootids=next(r['all_ranks'] for r in json.loads((scope/'queue.json').read_text()) if r['root']==20243);replacement=list(range(997476,997481));setup=[]
queue=json.loads((scope/'queue.json').read_text())
lei={6343:list(range(92806,92815)),324:list(range(92815,92826)),17364:[92826]+list(range(93689,93696))}
chains=[rootids,replacement]
for original,replaced in lei.items():chains.extend([next(r['all_ranks'] for r in queue if r['root']==original),replaced])
for chain in chains:
 for rank,id in enumerate(chain,1):setup.append('manager.rows['+str(id)+']={'+','.join(map(str,[id,rows[id][39],rank,chain[0],chain[rank] if rank<len(chain) else 0]))+'};')
r=rows[997121];assert r[95]==337 and r[74]==0 and r[110]==20243 and r[113]==0 and r[80]==997476
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ACTIVE@',block((root/'src/server/game/Entities/Player/Player.cpp').read_text(),'bool Player::HasActiveSpell(')).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Player::HasActiveSpell with9actual normal and5Pound ranklevels across1..80: override requires known original, eligible replacementlevel/rank and exact no-dice metadata; lostenchant/original, wrongbranch/original, stale malformed rawrecord, repeatcalls and independent ownership controls. Client override selection/actionbar packets remain separate gates.')

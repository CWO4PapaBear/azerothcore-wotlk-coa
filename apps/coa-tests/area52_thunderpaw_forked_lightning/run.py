from pathlib import Path
import subprocess,tempfile,json,os
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Spell.cpp').read_text();native=block(s,'void Spell::SearchChainTargets(')
coa=(root/'src/server/coa/Area52Thunderpaw.inc').read_text()
forks=''
for key in ['bool ForkedLightning(', 'bool SelectForkedTargets(', 'float ForkedMultiplier(']:
 if key in coa:forks+=block(coa,key)+'\n'
damage=block(s[s.index('void Spell::DoAllEffectOnLaunchTarget('):], '            if (m_applyMultiplierMask & (1 << i))')
import struct
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ranks=next(r['all_ranks'] for r in queue if r['root']==421)
steps=','.join(str(struct.unpack('<f',struct.pack('<I',records[str(id)]['fields'][216]))[0])+'f' for id in ranks)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@FORKS@',forks).replace('@DAMAGE@',damage).replace('@RANK_STEPS@',steps)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-function',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native chain search plus production Forked selection/eligibility/multiplier: independent uniform2/3/4 input outcomes, twojump7/13/21 dense counts, mixed branches, global unique targets, parentdistance/LOS and normal rank/modifier jumpdistance, sparse/empty pools, realm/ownership/exclusion gates, rankdamage falloff by depth and linear nonfork controls. World spatial query, uniform RNG helper and damage aggregate adapters; visual acceptance separate.')

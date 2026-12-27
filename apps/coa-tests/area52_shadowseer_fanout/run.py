from pathlib import Path
import subprocess,tempfile,json,os,struct
ROOT=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();scope=Path(os.environ['SHADOWSEER_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text());setup=[]
raw=(scope/'dbc/SpellRadius.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);radii={r[0]:struct.unpack('<f',struct.pack('<I',r[1]))[0] for r in struct.iter_unpack('<'+str(f)+'I',raw[20:20+n*z])}
for id in [414495,414499]:
 r=records[str(id)]['fields'];assert r[212]==5
 setup.append('manager.info['+str(id)+'].Id='+str(id)+';manager.info['+str(id)+'].MaxAffectedTargets='+str(r[212])+';')
 for i in range(3):
  radius=radii.get(r[92+i],0.0);assert r[71+i]!=170 or abs(radius-8)<.001
  setup.append('manager.info['+str(id)+'].Effects['+str(i)+']={'+','.join(map(str,[r[71+i],r[110+i],r[113+i],r[116+i]]))+','+str(radius)+'f};')
spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();header=(ROOT/'src/server/game/Spells/Spell.h').read_text()
assert 'm_triggeredByAuraSpell.Init(triggeredByAura);' in spell
assert 'return m_triggeredByAuraSpell.spellInfo;' in header
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',block(s,'void Spell::EffectAscensionSpellFanout(')).replace('@SETUP@','\n'.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS entire native Dusk fanout: actual helper payload descriptors and 5-target caps, highest owned rank, independent target resolution, dead-anchor flag, hostile/alive/range/both-LOS filters, duplicate/effect-slot guards, malformed/unknown rank exclusions and original-caster ownership. Grid traversal/random choice/actor casts are deterministic adapters; individual payload damage is separate.')

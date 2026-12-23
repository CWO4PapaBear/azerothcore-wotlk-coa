from pathlib import Path
import subprocess,tempfile,json,os,re
ROOT=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(ROOT/'src/server/scripts/Spells/spell_warlock.cpp').read_text()
classes={
 'Healthstone':('spell_warl_create_healthstone',['SpellCastResult CheckCast(', 'void HandleScriptEffect(']),
 'Ward':('spell_warl_shadow_ward',['void CalculateAmount(']),
 'Shadowflame':('spell_warl_shadowflame',['void HandleSchoolDMG(']),
 'Soulshatter':('spell_warl_soulshatter',['void HandleDummy(']),
 'Funnel':('spell_warl_health_funnel',['void ApplyEffect(', 'void RemoveEffect(']),
 'Circle':('spell_warl_demonic_circle_summon',['void HandleRemove(', 'void HandleDummyTick(']),
 'Teleport':('spell_warl_demonic_circle_teleport',['void HandleTeleport('])}
code=Path(__file__).with_name('harness.cpp').read_text()
parts=[]
for name,(native,methods) in classes.items():
 c=block(s,'class '+native+' :');parts.append('struct '+name+': Context { '+('static uint32 const iTypes[8][3];' if name=='Healthstone' else '')+'\n'+'\n'.join(block(c,m) for m in methods)+'\n};')
table=s[s.index('uint32 const spell_warl_create_healthstone::spell_warl_create_healthstone::iTypes'):];table=table[:table.index('};')+2].replace('spell_warl_create_healthstone::spell_warl_create_healthstone::','Healthstone::')
code=code.replace('@HANDLERS@','\n'.join(parts)+'\n'+table)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual native utility handlers: 8 healthstone ranks x3 talent states and cast rejection, Ward scaling/snapshot, both Shadowflame DOT mappings, Soulshatter threat admission, Funnel rank apply/removal, Circle range/expiry/reapply/missing-object and owned teleport/snare cleanup. Actor, inventory, aura, threat and movement services are explicit adapters; no gameplay or persistence qualification is implied.')

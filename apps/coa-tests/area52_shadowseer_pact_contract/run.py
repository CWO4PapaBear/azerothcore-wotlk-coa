from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_warlock.cpp').read_text();callbacks='\n'.join(block(s,key).replace(' override','') for key in ['bool Validate(SpellInfo const*','bool CheckProc(ProcEventInfo& eventInfo)','void HandleProc(AuraEffect const* /*aurEff*/, ProcEventInfo& eventInfo)'])
start=s.index('class spell_warl_demonic_pact');s=s[start:];callbacks='\n'.join(block(s,key).replace(' override','') for key in ['bool Validate(SpellInfo const*','bool CheckProc(ProcEventInfo& eventInfo)','void HandleProc(AuraEffect const* /*aurEff*/, ProcEventInfo& eventInfo)'])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CALLBACKS@',callbacks)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact DemonicPact CheckProc/HandleProc: Area52 own current summoned demon positive critical only, rank3/foreign/ordinarypet/damage0/null/noncritical negatives; lesser original5%SP+1 snapshot retained, owner-centeredraid dispatch and additional Greater48093 dispatched once; otherrealm handler preserved. Native proc gate, actual recipient enumeration, aura modifiers and lifecycle separately qualified; spell/event/world services adapted.')

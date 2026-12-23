from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=s.index('void AuraEffect::HandlePeriodicEnergizeAuraTick(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',s[a:b])
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native periodic energize delivery:0current receives amount, maximum clamp/actualgain-based0.5threat,0negative clamp, dead/noMana/blockedpower/immunity/permanentfull/noCaster/threatfree/temporary controls. Exact1sec Replenishment schedule/value and class/raid eligibility qualified separately; ModifyPower/threat/log transport adapted.')

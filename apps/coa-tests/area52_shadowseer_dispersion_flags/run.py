from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();native='\n'.join(block(s,'void AuraEffect::'+name+'(') for name in ['HandleAuraModSilence','HandleAuraModPacify','HandleAuraModPacifyAndSilence'])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native pacify/silence/combined handlers: apply both flags, interrupt only silence-prevented current spells; removal retains independent pacify/silence/combined sources and special realm/class controls; real/client mode boundaries. Flag field and current spell services adapted; actual cast/attack admission remains separate.')

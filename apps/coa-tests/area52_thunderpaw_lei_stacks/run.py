from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(source,key):
 a=source.index(key);b=source.index('{',a)+1;depth=1
 while depth:depth+=(source[b]=='{')-(source[b]=='}');b+=1
 return source[a:b]
native=block((root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text(),'bool Aura::ModStackAmount(')
records=json.loads((scope/'dependency-records.json').read_text());assert records['92832']['fields'][49]==6
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Aura::ModStackAmount six-stack saturation, decrement/removal and native refresh decision for Volatile Discharge; repeat at cap refreshes without growing. CalcMaxAuraStacks, timer and spellmodifier refresh callbacks adapted; no claim of full cast/consumption lifecycle.')

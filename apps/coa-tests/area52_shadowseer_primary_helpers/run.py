from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();method=block(source,'void AuraEffect::HandleAuraLinked(');records=json.loads((scope/'dependency-records.json').read_text());r=records['84866']['fields'];assert r[71:74]==[6,6,6] and r[95:98]==[284,284,4] and r[116:118]==[820040,954689]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@METHOD@',method)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native aura284linked handler for actual84866->820040/954689: self and caster-source cases, real apply/remove, sourceGUID preservation, foreignhelper retained, reapply stack synchronization/no duplicate, missingcaster/helper/mode controls and optionalcustomamount branch. Difficultylookup/NeedsCaster/aura insertion/world fields adapted; actualprimaryselftarget makesbothsource paths sameowner. FlathelperIntellect/Spirit levels and primarySP/weapon consumers separatelyqualified.')

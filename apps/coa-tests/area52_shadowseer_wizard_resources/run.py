from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();shared=(root/'src/server/shared/SharedDefines.h').read_text();code=Path(__file__).with_name('harness.cpp').read_text().replace('@POWERS@',block(shared,'enum Powers')+';').replace('@MODIFY@',block(source,'int32 Unit::ModifyPower(')).replace('@ENERGIZE@',block(source,'void Unit::EnergizeBySpell('))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native EnergizeBySpell→ModifyPower cap and actual Worldforged Scaled4/8/12%base-mana requests, full/nearfull/empty/zero-base at several base/max values, native no-energize hook and exact loggedrequested amount; lower/upper ModifyPower clamps and zero no-op. Threat/network/AI services adapted; stat acquisition/base-mana getter tested separately in actual proc.')

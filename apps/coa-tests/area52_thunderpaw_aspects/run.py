from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(source,key):
 a=source.index(key);b=source.index('{',a)+1;depth=1
 while depth:depth+=(source[b]=='{')-(source[b]=='}');b+=1
 return source[a:b]
records=json.loads((scope/'dependency-records.json').read_text());assert records['13163']['fields'][95]==49 and records['13163']['fields'][80]+records['13163']['fields'][74]==2
assert records['13161']['fields'][95:97]==[120,166] and records['13161']['fields'][81]+records['13161']['fields'][75]==5
assert records['61669']['fields'][95:98]==[120,166,167] and records['61669']['fields'][81]+records['61669']['fields'][75]==5
binding=json.loads((scope/'aspect-beast.cloud-before.json').read_text());assert binding['scripts']==['13161'+chr(9)+'spell_hun_aspect_of_the_beast','61669'+chr(9)+'spell_hun_aspect_of_the_beast']
aura=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();stats=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text()
native=block(aura,'void AuraEffect::HandleAuraModDodgePercent(')+block(aura,'void AuraEffect::HandleAuraUntrackable(')+block(stats,'void Player::UpdateDodgePercentage(')
script=block((root/'src/server/scripts/Spells/spell_hunter.cpp').read_text(),'class spell_hun_aspect_of_the_beast')+';'
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@SCRIPT@',script)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual AspectOfBeast full aura script inclRegister, owner-pet apply/remove, orphan helper expiry, noPet/NPC/null and dependency controls; actual untrackable flag apply/remove preserves independent source; Monkey2percentagepoint native dodge finalformula apply/remove/mode/NPC and cap. Current Cloud owner/helper script bindings captured. Pet spell-target dispatch, ownership, base agility/rating/class mapping and client flag serialization adapted; native APpercent consumer separately checked.')

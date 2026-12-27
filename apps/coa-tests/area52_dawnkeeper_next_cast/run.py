from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();grace=block((root/'src/server/coa/AscensionMysticKnightEpics.cpp').read_text(),'class aura_area52_lights_grace :');r=json.loads((scope/'dependency-records.json').read_text())
for id,pct in [(63731,-5),(63735,-10),(63734,-15)]:
 f=r[str(id)]['fields'];assert f[36]==1 and f[49]==3 and f[95:97]==[108,108] and f[110:112]==[10,14] and f[80]+1-2**32==pct and f[81]+1-2**32==pct
corrections=(root/'src/server/game/Spells/SpellInfoCorrections.cpp').read_text();a=corrections.index('        31834,');a=corrections.index('[](SpellInfo* spellInfo)',a);charge=block(corrections[a:],'[](SpellInfo* spellInfo)')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@PLAYER@','\n'.join(block(player,k) for k in ['void Player::ApplyModToSpell(','void Player::RemoveSpellMods(','void Player::RestoreSpellMods('])).replace('@GRACE@',block(grace,'void Handle(')).replace('@CHARGES@','\n'.join(block(auras,k) for k in ['void Aura::PrepareProcToTrigger(','void Aura::ConsumeProcCharges('])).replace('@CORRECTION@',charge)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS actual Grace renewed-buff handler and Player spell-mod registration/restoration/consumption: native correction gives1charge; old applied charge retired before new synchronous grant; fresh/unapplied/failedcast/legacy controls preserve unrelated modifiers. Actual Aura Prepare/ConsumeProcCharges consumes Serendipity1charge/allstacks on qualifying use, resource exemption preserves it. Native amount/target admission and parent proc event gates separate; aura registration/storage/DropCharge final removal adapted.')

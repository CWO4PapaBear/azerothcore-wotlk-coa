from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
auras=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
dk=(root/'src/server/scripts/Spells/spell_dk.cpp').read_text();dk=dk[dk.index('class spell_dk_death_coil'):]
hunter=(root/'src/server/scripts/Spells/spell_hunter.cpp').read_text();hunter=hunter[hunter.index('class spell_hun_disengage'):]
code=Path(__file__).with_name('harness.cpp').read_text()
for tag,text,signature in [('DISTRACT',effects,'void Spell::EffectDistract('),('TRACK',auras,'void AuraEffect::HandleAuraTrackStealthed('),('MARK',auras,'void AuraEffect::HandleAuraModStalked('),('COIL_CAST',dk,'SpellCastResult CheckCast()'),('COIL_HIT',dk,'void HandleDummy('),('DISENGAGE',hunter,'SpellCastResult CheckCast()')]:
 code=code.replace('@'+tag+'@',block(text,signature))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Distract combat/control guards and duration, TrackHidden/Mark apply/remove and overlap, DeathCoil friendly-undead/enemy facing routing and amounts, Disengage admission. Motion/visibility network/child damage engine are adapter limits.')

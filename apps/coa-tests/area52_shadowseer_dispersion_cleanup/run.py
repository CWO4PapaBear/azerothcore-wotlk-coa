from pathlib import Path
import struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();script=(root/'src/server/coa/AscensionBlindingDispersion.cpp').read_text();native=block(unit,'void Unit::RemoveAurasWithMechanic(')
assert 'AfterEffectRemove += AuraEffectRemoveFn(aura_area52_blinding_dispersion::Removed,' in script and 'EFFECT_0, SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN, AURA_EFFECT_HANDLE_REAL)' in script
raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);ids={r[0] for r in struct.iter_unpack('<234I',raw[20:20+n*z])};assert {954634,954635}<=ids
callbacks='\n'.join(block(script,key).replace(' override','') for key in ['bool Load()','bool Validate(','void Removed('])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CALLBACKS@',callbacks)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native RemoveAurasWithMechanic traversal: root/snare/mixed deletion, iterator safety, excluded own63230, unrelated/stun retained, empty/repeat controls. Exact BlindingDispersion Load/Validate/Removed callbacks: unselected enchant never emits Nova under any removal reason; dead/outworld/realm/NPC rejection. Positive unselected-enchant branch is control only, not enchant qualification. Hooks source-checked; aura container erase, script context, spell store and CastSpell dispatch adapted.')

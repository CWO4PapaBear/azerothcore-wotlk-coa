from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_paladin.cpp').read_text();active=block(s,'class spell_pal_aura_mastery :');immune=block(s,'class spell_pal_aura_mastery_immune :')
records=json.loads((scope/'dependency-records.json').read_text());r=records['831821']['fields'];assert r[71:74]==[6,6,6] and r[95:98]==[232,232,232] and r[110:113]==[2,5,14] and all(((v-2**32 if v>=2**31 else v)+1)==-50 for v in r[80:83])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ACTIVE@','\n'.join(block(active,k) for k in ['void HandleEffectApply(','void HandleEffectRemove('])).replace('@IMMUNE@',block(immune,'bool CheckAreaTarget(')).replace('@DURATION@',block((root/'src/server/game/Entities/Unit/Unit.cpp').read_text(),'int32 Unit::ModSpellDuration('))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole AuraMastery apply/remove and immune-area predicate, native ModSpellDuration: ownPaladinAura vs foreign/noAura,6000/1000/1ms helper synchronization, cleanup preservesforeign grants,50% Disorient/Fear/Knockout/Polymorph,positive/permanent/no-target-mod/unrelated controls,stronger70%nonstack and legacy. Native aura data/radius/immunity and full lifetime engine remain separate gates; map/aura stores adapted.')

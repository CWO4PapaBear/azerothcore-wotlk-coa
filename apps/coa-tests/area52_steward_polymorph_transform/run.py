from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,start):
 a=s.index(start);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();native=extract(source,'void AuraEffect::HandleAuraTransform(')

 cosmetic=extract(native,'if (GetMiscValue() == 0)');native=native.replace(cosmetic,'if (GetMiscValue() == 0) { assert(false); }')
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@TRANSFORM@',native)
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();code=code.replace('@SINGLE@',extract(aura,'bool Aura::IsSingleTargetWith('))
 unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();part=extract(unit,'void Unit::_AddAura(');part=part[part.index('    aura->SetIsSingleTarget('):];code=code.replace('@REGISTER@','void Unit::Register(Aura* aura,Unit* caster){'+part)
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'poly.cpp';exe=Path(d)/'poly';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS native nonzero-template Polymorph transform/apply/remove for4ranks, glyph model, dismount/regen and foreign-transform preservation; actual single-target registration loop and IsSingleTargetWith replace same-caster rank/variant while preserving other casters/unrelated effects. Cosmetic zero-template switch and world object model delivery adapted.')
if __name__=='__main__':main()

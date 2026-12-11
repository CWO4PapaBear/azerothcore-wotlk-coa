from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 native=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text();a=native.index('int32 SpellEffectInfo::CalcValue(');b=native.index('        // amount multiplication based on caster',a);calc=native[a:b]+'    }\n    return int32(value);\n}'
 effects=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text()
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@CALC@',calc).replace('@MANA@',extract(effects,'void Spell::EffectAscensionRestoreBaseManaPct(')).replace('@RANK@',extract(effects,'void ModifyAscensionRankCooldown(')).replace('@CHAIN@',extract(effects,'void ModifyAscensionCooldown('))
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
 print('PASS exact native player CalcValue prefix level clamp/truncation/effect-index 1 for CobraVenom,0 for Expunge, alllevels1-80; Toxic Surge m1 BaseLevel20/SpellLevel20/MaxLevel0/PPL2.0; explicit-base override; native25%baseMana versusmaxMana, nonmana/dead/immune; native cooldown4sclamp and true reset over10s/rankchain. Creature-only remainder excluded; periodic damage/SP/ranged weapon engines are separate shared paths.')
if __name__=='__main__':main()

from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();function=extract(source,'float Unit::GetSpellAttackPowerCoefficientFlatBonus(')
 expression=source[source.index('            float const apCoeff = baseApCoeff'):].split('\n',1)[0]
 data=json.loads(Path(__file__).with_name('records.json').read_text());tests=[]
 for id,x in data.items():
  r=x['record'];assert r[208]==5 and ((r[209]&1)or(r[210]&32768)),id
  tests.append('p.effects={{979723,20032,15}};assert(close(p.coefficient(&(mgr.spells[%s]=SpellInfo{%s,%d,%d,%d,%d}),0),0.15f));'%(id,id,r[208],r[209],r[210],r[211]))
 code=Path(__file__).with_name('stab.cpp').read_text().replace('@FUNCTION@',function).replace('@EXPRESSION@',expression).replace('@RANKS@',''.join(tests))
 begin=source.index('    if (bonus)',source.index('uint32 Unit::SpellDamageBonusDone(Unit* victim, SpellInfo const* spellProto, uint32 pdamage, DamageEffectType damagetype, uint8 effIndex, float TotalMod, uint32 stack, float* agilityDamage)'))
 block=source[begin:source.index('    // Default calculation',begin)]
 periodic=block[block.index('if (damagetype == DOT)'):block.index('        else')];assert 'GetSpellAttackPowerCoefficientFlatBonus' not in periodic
 assert 'float const apCoeff = baseApCoeff + GetSpellAttackPowerCoefficientFlatBonus(spellProto);' in block
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS actual native AP-flat function + direct coefficient expression: approved15/30/45points, zero andnonzero baselines preserved, all13ShadowBolt+3Seedexplosion ranks, authorizedorigins/absent/wrongfamily/othermode fallback, owner andremoval. Periodic branch excludes flathelper bysource trace; amountstacking qualified separately. No baseline APcoefficient changed.')
if __name__=='__main__':main()

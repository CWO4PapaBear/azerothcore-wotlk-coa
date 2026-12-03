from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def compile_run(code):
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
def main():
 records=json.loads(Path(__file__).with_name('records.json').read_text())
 source=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text();source=source[source.index('void Player::ApplyTargetedSpellModTrackingDamage('):]
 a=source.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)');end=source[a:source.index('\n}',a)]
 tests=[]
 for id,slot,amount,aura,op,base,maximum in [(918094,0,2,107,18,8,3),(918427,0,2,107,7,10,3),(931124,0,500,107,1,4000,3),(931124,1,3,108,0,100,3),(931234,0,2,108,0,100,1),(931234,1,1,108,22,100,1)]:
  r=records[str(id)]['record'];assert r[71+slot]==6 and r[95+slot]==aura and r[110+slot]==op and r[80+slot]+1==amount and r[49]==maximum
  if id==931234 and slot==1:amount=2
  for count in range(maximum+1):
   value=amount*count;expected=base+value if aura==107 else base*(1+value/100)
   tests.append(f'assert(close(player.calc({op},{base},{{{{{aura},{value},{id},{op}}}}}),{expected}));')
  tests.append(f'assert(close(player.calc({op},{base},{{}}),{base}));')
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@LAMBDA@',extract(source,'auto calculateSpellMod =')+';').replace('@END@',end+'\n    ').replace('@TESTS@',''.join(tests));compile_run(code)
 native=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=native.index('    if (((GetId() == 956339');b=native.index('    return amount;',a)
 cases=[]
 for id in [918094,918427,931124,931234,979723]:
  r=records[str(id)]['record']
  for slot in range(3):
   if r[71+slot]!=6:continue
   amount=r[80+slot]+1;mask=r[122+3*slot:125+3*slot]
   if id==931234:mask=[0xffffffff,0xffffffff,0xffffffff]
   if id==931234 and slot==1:amount=2
   cases.append('{%du,%du,%du,%du,%d,{%du,%du,%du}}'%((id,slot,112 if id==979723 else r[95+slot],20032 if id==979723 else r[110+slot],amount)+tuple(mask)))
 code=(ROOT/'apps/coa-tests/area52_steward_native_modifiers/harness.cpp').read_text().replace('MAX_SPELLMOD=50','MAX_SPELLMOD=32').replace('CALCULATE',extract(native,'void AuraEffect::CalculateSpellMod()')).replace('SCALING',native[a:b]).replace('@REGEN@',extract((ROOT/'src/server/game/Entities/Unit/StatSystem.cpp').read_text(),'void Player::UpdateEnergyRegen()')).replace('CASECOUNT',str(len(cases))).replace('CASES',','.join(cases));compile_run(code)
 print('PASS production modifier creation, native stack amount calculation, mask propagation and damage/duration/chance arithmetic: Nightfall +2/4/6%, Aggression +2/4/6%crit, BladeTwisting +3/6/9%damage +500/1000/1500ms, FindWeakness corrected2%direct+periodic onecopy. Zero/removal restore baseline. Native client modifier registration/caster mask and rank applicability remain separate; Stab approved override-class-script amount scales15/30/45; native AP effect qualified separately.')
if __name__=='__main__':main()

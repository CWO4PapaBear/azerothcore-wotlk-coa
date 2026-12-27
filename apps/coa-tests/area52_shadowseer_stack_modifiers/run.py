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
 for id,slot,amount,aura,op,base,maximum in [(55172,0,2,108,22,100,1),(55176,0,2,108,22,100,1),(55180,0,2,108,22,100,1),(55189,0,2,108,22,100,1),(55191,0,2,108,22,100,1),(55195,0,2,108,22,100,1),(830288,0,-10000,107,11,60000,1),(830289,0,-20000,107,11,60000,1),(830290,0,-30000,107,11,60000,1),(17810,0,3,108,22,100,1),(17811,0,6,108,22,100,1),(17812,0,9,108,22,100,1),(17810,1,1,107,7,10,1),(17811,1,2,107,7,10,1),(17812,1,3,107,7,10,1),(34936,0,-100,108,10,2000,1),(34936,1,-50,108,14,100,1),(47245,1,3000,107,1,15000,1),(47246,1,6000,107,1,15000,1),(71162,0,9,108,0,100,1),(71162,1,15,107,7,10,1),(71162,2,-15,108,10,2000,1),(71165,0,18,108,0,100,1),(71165,1,30,107,7,10,1),(71165,2,-30,108,10,2000,1),(410605,0,20,108,36,100,1),(410605,1,20,108,38,100,1),(17941,0,-100,108,10,2000,1),(17941,1,-25,108,14,100,1),(965910,1,2,108,0,100,3),(917778,0,3,108,0,100,3),(917778,1,3,108,22,100,3),(977715,2,4,108,38,100,10),(414497,0,3,108,0,100,5),(414494,1,2000,107,10,0,1),(32519,0,200,107,1,2000,1),(32520,0,400,107,1,2000,1),(32521,0,600,107,1,2000,1),(32519,1,15,108,0,100,1),(32520,1,30,108,0,100,1),(32521,1,45,108,0,100,1)]:
  r=records[str(id)]['record'];assert r[71+slot]==6 and r[95+slot]==aura and r[110+slot]==op and ((r[80+slot]^0x80000000)-0x80000000)+1==amount and max(1,r[49])==maximum
  if id==931234 and slot==1:amount=2
  for count in range(maximum+1):
   value=amount*count;expected=base+value if aura==107 else base*(1+value/100)
   tests.append(f'assert(close(player.calc({op},{base},{{{{{aura},{value},{id},{op}}}}}),{expected}));')
  tests.append(f'assert(close(player.calc({op},{base},{{}}),{base}));')
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@LAMBDA@',extract(source,'auto calculateSpellMod =')+';').replace('@END@',end+'\n    ').replace('@TESTS@',''.join(tests));compile_run(code)
 native=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=native.index('    if (((GetId() == 956339');b=native.index('    return amount;',a)
 cases=[]
 for id in [781504,781300,55172,55176,55180,55189,55191,55195,830288,830289,830290,17810,17811,17812,34936,47245,47246,71162,71165,410605,85059,17941,965910,917778,966092,977715,414497,414494,32519,32520,32521]:
  r=records[str(id)]['record']
  for slot in range(3):
   if r[71+slot]!=6:continue
   amount=(r[80+slot]^0x80000000)-0x80000000+1;mask=r[122+3*slot:125+3*slot]
   if id==931234:mask=[0xffffffff,0xffffffff,0xffffffff]
   if id==931234 and slot==1:amount=2
   cases.append('{%du,%du,%du,%du,%d,{%du,%du,%du},%du}'%((id,slot,r[95+slot],r[110+slot],amount)+tuple(mask)+(max(1,r[49]),)))
 code=(ROOT/'apps/coa-tests/area52_steward_native_modifiers/harness.cpp').read_text().replace('MAX_SPELLMOD=50','MAX_SPELLMOD=47').replace('int amount;flag96 mask;','int amount;flag96 mask;uint32 maximum;').replace('n<=3','n<=c.maximum').replace('CALCULATE',extract(native,'void AuraEffect::CalculateSpellMod()')).replace('SCALING',native[a:b]).replace('@REGEN@',extract((ROOT/'src/server/game/Entities/Unit/StatSystem.cpp').read_text(),'void Player::UpdateEnergyRegen()')).replace('CASECOUNT',str(len(cases))).replace('CASES',','.join(cases));compile_run(code)
 print('PASS native stack/flat/PvE modifier creation and arithmetic: Pure1..10x4%, Dusk1..5x3% and+2000ms from instant, FuryVoid all3ranks duration+200/400/600ms and damage15/30/45%; native47modifier layout. Also rare modifier creation, stack amount calculation, masks, arithmetic and zero/removal: Improved Shadow Bolt2/4/6%; Cataclysm3/6/9%direct and periodic. Dark Embrace conditional damage is checked separately. Client packet/caster admission and full damage pipeline remain separate gates.')
if __name__=='__main__':main()

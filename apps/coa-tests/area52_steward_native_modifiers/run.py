from pathlib import Path
import struct,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:
  depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 effects=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
 native=extract(effects,'void AuraEffect::CalculateSpellMod()')
 a=effects.index('    if (((GetId() == 956339');b=effects.index('    return amount;',a)
 scaling=effects[a:b]
 regen=extract((ROOT/'src/server/game/Entities/Unit/StatSystem.cpp').read_text(),'void Player::UpdateEnergyRegen()')
 b=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);rows={}
 wanted={916821,916896,931122,944404,965365,81390,986166}
 for i in range(n):
  r=struct.unpack_from('<234I',b,20+i*z)
  if r[0] in wanted:rows[r[0]]=r
 assert (f,z)==(234,936)
 assert set(rows)==wanted, "missing native modifier dependency"
 cases=[]
 for id,r in rows.items():
  for i in range(3):
   if r[71+i]!=6:continue
   assert r[74+i]==1, (id,i,"unexpected die-side amount layout")
   bp=struct.unpack('<i',struct.pack('<I',r[80+i]))[0]
   mask=r[122+3*i:125+3*i]
   cases.append('{%du,%du,%du,%du,%d,{%du,%du,%du}}' % ((id,i,r[95+i],r[110+i],bp+1)+mask))
 code=Path(__file__).with_name('harness.cpp').read_text().replace('CALCULATE',native).replace('SCALING',scaling).replace('@REGEN@',regen).replace('CASES',','.join(cases)).replace('CASECOUNT',str(len(cases)))
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'native.cpp';exe=Path(d)/'native';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS current DBC native modifier amount, operation/mask propagation and energy regen arithmetic; event application remains separate')
if __name__=='__main__':main()

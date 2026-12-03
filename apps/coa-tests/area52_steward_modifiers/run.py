from pathlib import Path
import subprocess,tempfile,struct
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 s=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text();s=s[s.index('void Player::ApplyTargetedSpellModTrackingDamage('):]
 a=s.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)');end=s[a:s.index('\n}',a)]
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@LAMBDA@',extract(s,'auto calculateSpellMod =')+';').replace('@END@',end)
 b=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);assert(f,z)==(234,936);rows={r[0]:r for r in struct.iter_unpack('<234I',b[20:20+n*z])}
 cases=[]
 def add(ids,slot,aura,op,amounts,base):
  for id,amount in zip(ids,amounts):
   r=rows[id];raw=r[80+slot];raw=raw if raw<2**31 else raw-2**32
   assert r[71+slot]==6 and r[95+slot]==aura and r[110+slot]==op and raw+1==amount,(id,slot)
   expected=base+amount if aura==107 else base*(1+amount/100)
   cases.append(f'assert(close(player.calc({op},{base},{{{{{aura},{amount},{id},{op}}}}}),{expected}));')
   cases.append(f'assert(close(player.calc({op},{base},{{}}),{base}));')
 add((16821,16822,816823),0,107,7,(4,7,10),10)
 for slot,op in ((1,0),(2,22)):add((16821,16822,816823),slot,108,op,(5,10,15),100)
 add((31579,31582,31583),0,108,24,(10,20,30),1)
 add((31579,31582,31583),2,108,24,(5,10,15),1)
 for slot,op in ((0,0),(1,22)):add((16896,16897,16899),slot,108,op,(4,7,10),100)
 add((16896,16897,16899),2,108,0,(7,14,20),100)
 for slot,op in ((0,0),(1,22)):add((57865,857865,857866),slot,108,op,(2,4,6),100)
 add((984417,984418,984419),0,108,0,(7,14,20),100)
 add((984417,984418,984419),1,107,11,(-1000,-2000,-3000),15000)
 add((35363,35364),0,107,7,(3,6),10)
 add((35363,35364),1,107,11,(-5000,-10000),30000)
 add((33603,33604,33605),0,108,24,(7,14,20),1)
 add((33603,33604,33605),2,108,14,(-10,-20,-30),100)
 add((11255,12598,811255),0,107,11,(-4000,-7000,-10000),24000)
 add((16184,16209),0,107,11,(-600000,-1200000),3600000)
 add((16184,16209),1,107,8,(20,40),20)
 add((12501,),2,108,21,(-100,),1500)
 code=code.replace('@TESTS@',''.join(cases))
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS all-rank native targeted modifier calculation and DBC magnitude/op contracts for ten Steward talent families plus ArcaneMind GCD; empty modifier restoration. Targetmask dispatch, full stats, live aura removal and capstones remain separate gates.')
if __name__=='__main__':main()

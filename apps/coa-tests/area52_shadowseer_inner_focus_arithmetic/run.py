import pathlib,re,subprocess,sys,tempfile
r=pathlib.Path(__file__).resolve().parents[3];temporary=tempfile.TemporaryDirectory();o=pathlib.Path(temporary.name)
s=(r/'src/server/game/Entities/Player/Player.cpp').read_text()
a=s.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)\n        basevalue =',s.index('void Player::ApplyTargetedSpellModTrackingDamage'))
native=s[a:s.index('\n}',a)]
flat=re.search(r'            totalflat \+= flatValue;',s).group().strip()
pct=re.search(r'                totalmul \+= CalculatePct\(1.0f, mod->value\);',s).group().strip()
c='''#include <cassert>
#include <iostream>
enum{SPELLMOD_CASTING_TIME,SPELLMOD_DURATION,COST,CRIT};
struct Mod{int value;};float CalculatePct(float a,float b){return a*b/100;}
float run(int op,float basevalue,bool isflat,int amount){float totalmul=1;int totalflat=0;int flatValue=amount;Mod m{amount};auto mod=&m;
if(isflat){'''+flat+'}else{'+pct+'}\n'+native+'\nreturn basevalue;}\nint main(){int n=0;\n'
for sid,mask in [(2060,4096),(8092,8192),(17,1),(6788,536870912),(999,2)]:
 for op,base,fl,v,m in [('COST',1000,False,-100,12289),('CRIT',0,True,25,4096),('SPELLMOD_DURATION',15000,True,-10000,536870912),('SPELLMOD_CASTING_TIME',3000,False,-50,12288)]:
  eligible=bool(mask&m);expected=(base+v if fl else base*(1+v/100)) if eligible else base
  expr=f'run({op},{base},{str(fl).lower()},{v})' if eligible else str(base)
  c+=f'assert({expr}=={expected});++n; // spell {sid}, mask {mask}, affected {m}\n'
c+='std::cout<<"PASS "<<n<<" native arithmetic consumer cases\\n";}';(o/'native.cpp').write_text(c)
subprocess.run(['g++','-std=c++17',str(o/'native.cpp'),'-o',str(o/'native')],check=True);subprocess.run([str(o/'native')],check=True)

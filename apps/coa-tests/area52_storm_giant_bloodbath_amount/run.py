
from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();start=unit.index('    SpellBonusEntry consecratedGroundBonus{};');end=unit.index('    if (bonus)',start);a=unit.index('    if (apCoeff > 0)',end)
ap=unit[end:a]+block(unit,'    if (apCoeff > 0)')
sp=unit[unit.index('        float contribution = DoneAdvertisedBenefit * coeff * factorMod;',a):unit.index('        DoneTotal += int32(contribution);',a)+len('        DoneTotal += int32(contribution);')]
code=(root/'apps/coa-tests/area52_consecrated_coefficients/harness.cpp').read_text().split('int main(){',1)[0]
code=code.replace('@OVERRIDE@','float apCoeff=0.0f;').replace('@DOT@',ap).replace('@SP@',sp)
code=code.replace('return 3+DoneTotal;', 'return base+DoneTotal;').replace('float ap=2000,sp=1000;', 'int base=50;float ap=2000,sp=1000;')
code=code.replace('int GetAmount()const{return 0;}', 'int ticks=5;int GetAmount()const{return 0;}int GetTotalTicks()const{return ticks;}')
code+=block((root/'src/server/coa/AscensionWildcardBloodbath.cpp').read_text(),'void SpreadDamage(')
records=json.loads((scope/'dependency-records.json').read_text());bleed=records['954815']['fields'];slow=records['954816']['fields']
assert bleed[71]==6 and bleed[95]==3 and bleed[98]==1000 and bleed[80]+bleed[74]==50
assert slow[71]==6 and slow[95]==33 and slow[80]-2**32+slow[74]==-30
data=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',data);dur={r[0]:r for r in struct.iter_unpack('<'+str(f)+'I',data[20:20+n*z])}
assert dur[bleed[40]][1]==5000 and dur[slow[40]][1]==3000
row=next(line.split('\t') for line in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines() if line.startswith('954815\t'))
assert list(map(float,row[1:5]))==[0,0,0,.026]
code+=r"""
int main(){
 SpellBonusEntry bonus;bonus.ap_dot_bonus=@AP@;SpellInfo info;info.Id=954815;
 for(bool realm:{false,true})for(float ap:{0.f,1.f,38.f,39.f,100.f,999.f,1000.f,5000.f,10000.f})for(float sp:{0.f,1000.f,10000.f}){
  Unit caster;caster.area=realm;caster.ap=ap;caster.sp=sp;
  int expectedTotal=50+int(.026f*ap),total=caster.Damage(&info,DOT,0,&bonus);
  assert(total==expectedTotal);
  AuraEffect effect;bool recalc=true;SpreadDamage(&effect,total,recalc);assert(total==expectedTotal/5&&!recalc);
  assert(total*5<=expectedTotal&&total*5>expectedTotal-5);
 }
 Unit caster;caster.ap=1000;caster.sp=10000;int direct=caster.Damage(&info,0,0,&bonus);assert(direct==50);
 caster.ap=0;assert(caster.Damage(&info,DOT,0,&bonus)==50);
 caster.ap=1000;assert(caster.Damage(&info,DOT,0,nullptr)==50);
}
""".replace('@AP@',row[4]+'f')
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS native Unit AP coefficient selection/contribution and Bloodbath SpreadDamage connected: mounted50base+2.6%AP total/5ticks, integer boundaries, noSP/directAPleak, bothrealms; native data5sec1secticks/30%slow3sec. Native final resistance/crit/damage log/refresh and general Aura dispatch remain separate; coefficient/battleground stat modifiers neutral in this fixture.')

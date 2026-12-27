from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text())
s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=s.index('void AuraEffect::HandleAuraModAttackPowerPercent(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
cases=[];identities=[]
for id,r in records.items():
 row=r['fields']
 for slot in range(3):
  if row[95+slot]!=166:continue
  amount=row[80+slot]-(4294967296 if row[80+slot]>=2147483648 else 0)+row[74+slot]
  cases.append(f'Run({amount});');identities.append((id,r['name'],slot,amount))
assert any(id=='24900' for id,_,_,_ in identities)
cases+=['Run(2);','Run(4);','Run(6);']
code=r"""#include <cassert>
#include <cmath>
#include <vector>
using uint8=unsigned char;constexpr int AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,UNIT_MOD_ATTACK_POWER=0,TOTAL_PCT=1,SPELL_AURA_MOD_ATTACK_POWER_PCT=166;
struct Unit{std::vector<int>amounts;float multiplier=1;float GetTotalAuraMultiplier(int type){assert(type==166);float m=1;for(int a:amounts)m*=1+a/100.f;return m;}void SetStatPctModifier(int stat,int kind,float value){assert(stat==0&&kind==1);multiplier=value;}};
struct AuraApplication{Unit*u;Unit*GetTarget()const{return u;}};struct AuraEffect{void HandleAuraModAttackPowerPercent(AuraApplication const*,uint8,bool)const;};
@NATIVE@
void Run(int amount){Unit u;AuraApplication app{&u};AuraEffect a;u.amounts={amount};a.HandleAuraModAttackPowerPercent(&app,0,true);assert(u.multiplier==1);a.HandleAuraModAttackPowerPercent(&app,1,true);assert(std::abs(u.multiplier-(1+amount/100.f))<.00001f);a.HandleAuraModAttackPowerPercent(&app,2,true);assert(std::abs(u.multiplier-(1+amount/100.f))<.00001f);u.amounts={amount,10};a.HandleAuraModAttackPowerPercent(&app,1,true);assert(std::abs(u.multiplier-(1+amount/100.f)*1.1f)<.00001f);u.amounts={10};a.HandleAuraModAttackPowerPercent(&app,1,false);assert(std::abs(u.multiplier-1.1f)<.00001f);u.amounts.clear();a.HandleAuraModAttackPowerPercent(&app,1,false);assert(u.multiplier==1);}
int main(){@CASES@}
""".replace('@NATIVE@',s[a:b]).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native attack-power-percent consumer for actual closure records:',identities,'and repairedHeart2/4/6; apply/remove/recalculation/no-double-apply/retained-other modifier. Aggregation and final AP formula adapters; form authorization separate.')

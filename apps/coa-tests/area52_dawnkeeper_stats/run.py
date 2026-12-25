from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
def block(m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
import os
records=json.loads((Path(os.environ['DAWNKEEPER_SCOPE'])/'dependency-records.json').read_text());cases=[]
for id,row in records.items():
 r=row['fields']
 for slot in range(3):
  if r[71+slot]!=6 or r[95+slot] not in [29,137]:continue
  amount=(r[80+slot] if r[80+slot]<2**31 else r[80+slot]-2**32)+r[74+slot];misc=r[110+slot] if r[110+slot]<2**31 else r[110+slot]-2**32
  assert -1<=misc<=4
  cases.append(('Flat' if r[95+slot]==29 else 'Percent')+'('+id+','+str(amount)+','+str(misc)+');')
cases=''.join(cases)
code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using UnitMods=int;using Stats=int;
constexpr int AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,MAX_STATS=5,STAT_STRENGTH=0,STAT_STAMINA=2,UNIT_MOD_STAT_START=0,TOTAL_VALUE=0,TOTAL_PCT=1,SPELL_AURA_MOD_STAT=29,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,SPELL_ATTR0_IS_ABILITY=1;
#define LOG_ERROR(...) ((void)0)
struct Info{bool HasAttribute(int)const{return false;}};
struct AuraEffect;struct Unit{float flat[5]={100,100,100,100,100},pct[5]={1,1,1,1,1};int strongest=0,updates=0;std::vector<AuraEffect*> auras;
 bool IsPlayer(){return true;}bool IsPet(){return false;}float GetHealthPct(){return 50;}bool IsAlive(){return true;}uint32 GetMaxHealth(){return 100;}void SetHealth(uint32){}
 int32 GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,int,bool,int){return strongest;}
 void HandleStatFlatModifier(int i,int,float amount,bool apply){flat[i]+=apply?amount:-amount;}void UpdateStatBuffMod(int){++updates;}
 float GetPctModifierValue(int i,int){return pct[i];}void SetStatPctModifier(int i,int,float v){pct[i]=v;}
 template<class F>float GetTotalAuraMultiplier(int,F filter);
};
struct AuraApplication{Unit* unit;Unit* GetTarget()const{return unit;}};
struct AuraEffect{uint32 id;int amount,misc;Info const* m_spellInfo;uint32 GetId()const{return id;}int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetEffIndex()const{return 0;}
 void HandleAuraModStat(AuraApplication const*,uint8,bool)const;void HandleModTotalPercentStat(AuraApplication const*,uint8,bool)const;};
template<class F>float Unit::GetTotalAuraMultiplier(int,F filter){float v=1;for(auto* a:auras)if(filter(a))v*=1+a->amount/100.f;return v;}
@FUNCTIONS@
void Flat(uint32 id,int amount,int misc){Info info;AuraEffect a{id,amount,misc,&info};Unit u;AuraApplication app{&u};a.HandleAuraModStat(&app,0,true);for(auto n:u.flat)assert(n==100);a.HandleAuraModStat(&app,1,true);for(int i=0;i<5;++i)assert(u.flat[i]==100+((misc==-1||misc==i)?amount:0));a.HandleAuraModStat(&app,1,false);for(auto n:u.flat)assert(n==100);u.strongest=amount;a.HandleAuraModStat(&app,1,true);for(auto n:u.flat)assert(n==100);}

void Percent(uint32 id,int amount,int misc){Info info;AuraEffect a{id,amount,misc,&info};Unit u;AuraApplication app{&u};u.auras={&a};a.HandleModTotalPercentStat(&app,1,true);for(int i=0;i<5;++i)assert(std::abs(u.pct[i]-((misc==-1||misc==i)?(1+amount/100.f):1))<0.0001f);int updates=u.updates;a.HandleModTotalPercentStat(&app,1,true);assert(u.updates==updates);u.auras.clear();a.HandleModTotalPercentStat(&app,1,false);for(auto v:u.pct)assert(v==1);AuraEffect other{1,10,-1,&info};u.auras={&other};a.HandleModTotalPercentStat(&app,1,false);for(int i=0;i<5;++i)assert(std::abs(u.pct[i]-((misc==-1||misc==i)?1.1f:1.f))<0.0001f);}
int main(){@CASES@}
'''.replace('@FUNCTIONS@',block('void AuraEffect::HandleAuraModStat(')+'\n'+block('void AuraEffect::HandleModTotalPercentStat(')).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native flatstat/totalpercentstat handlers on every active captured29/137effect: all selected stat talent ranks and buff/helper ranks, actual amount/statselector, apply/remove/repeated/mode and retained-independent-buff controls. Actual aggregation/stat derivation endpoints adapted; no claim of unexecuted final stat recomputation.')

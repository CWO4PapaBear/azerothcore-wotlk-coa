from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text())
source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
def block(key):
 a=source.index(key);b=source.index('{',a)+1;n=1
 while n:n+=(source[b]=='{')-(source[b]=='}');b+=1
 return source[a:b]
cases=[];ids=[]
for row in queue:
 if row['root'] not in [1126,687]:continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields'];ids.append(id)
  for slot in range(3):
   if r[95+slot] not in [22,143]:continue
   amount=r[80+slot]-(4294967296 if r[80+slot]>=2147483648 else 0)+r[74+slot]
   cases.append(f'Run({r[95+slot]},{amount},{r[110+slot]});')
assert len(ids)==23
code=r"""#include <cassert>
#include <cmath>
#include <initializer_list>
using uint8=unsigned char;using int8=signed char;using int32=int;using UnitMods=int;using SpellSchools=int;
constexpr int AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,SPELL_SCHOOL_MASK_NORMAL=1,SPELL_SCHOOL_NORMAL=0,MAX_SPELL_SCHOOL=7,UNIT_MOD_RESISTANCE_START=0,TOTAL_VALUE=0;
struct Unit{float values[7]={100,100,100,100,100,100,100};int strongest=0,updates=0;bool player=true,pet=false;template<class T>int GetHighestExclusiveSameEffectSpellGroupValue(T*,int,bool,int){return strongest;}void HandleStatFlatModifier(int school,int,float amount,bool apply){values[school]+=apply?amount:-amount;}bool IsPlayer()const{return player;}bool IsPet()const{return pet;}void UpdateResistanceBuffModsMod(int){++updates;}};
struct AuraApplication{Unit*unit;Unit*GetTarget()const{return unit;}};
struct AuraEffect{int type,amount,misc;int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetAuraType()const{return type;}void HandleAuraModResistance(AuraApplication const*,uint8,bool)const;void HandleModBaseResistance(AuraApplication const*,uint8,bool)const;};
@NATIVE@
void Run(int type,int amount,int mask){for(int context:{0,1,2}){Unit u;u.player=context==0;u.pet=context==1;AuraApplication app{&u};AuraEffect a{type,amount,mask};auto apply=[&](int mode,bool value){if(type==22)a.HandleAuraModResistance(&app,mode,value);else a.HandleModBaseResistance(&app,mode,value);};apply(0,true);for(float v:u.values)assert(v==100);apply(1,true);for(int school=0;school<7;++school)assert(u.values[school]==100+((mask&(1<<school))?amount:0));apply(1,false);for(float v:u.values)assert(v==100);if(type==22&&mask==1){u.strongest=amount;apply(1,true);for(float v:u.values)assert(v==100);u.strongest=amount/2;apply(1,true);assert(u.values[0]==100+amount-amount/2);apply(1,false);assert(u.values[0]==100);}}}
int main(){@CASES@}
""".replace('@NATIVE@',block('void AuraEffect::HandleAuraModResistance(')+'\n'+block('void AuraEffect::HandleModBaseResistance(')).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native armor/magic-resistance consumers for23 Mark/GiftWild andDemonSkin/Armor ranks: exact spell-school masks, baseamounts, apply/remove, strongestarmor suppression/remainingdelta and player/pet/creature controls. Native aggregation and final armor mitigation are separate gates; armor-data amounts supplied after CalcValue.')

from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];records=json.loads(Path(__file__).with_name('records.json').read_text())
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();cases='';count=0
for row in records.values():
 r=row['fields']
 for j in range(3):
  aura=r[95+j]
  if aura not in [22,49,99,344]:continue
  amount=r[80+j]-(2**32 if r[80+j]>=2**31 else 0)+r[74+j];misc=r[110+j]-(2**32 if r[110+j]>=2**31 else 0);cases+=f'Run({r[0]},{j},{aura},{amount},{misc});';count+=1
code=r'''
#include <cassert>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <initializer_list>
using uint32=unsigned;using int32=int;using int8=int8_t;using uint8=uint8_t;using UnitMods=int;enum SpellSchools{SPELL_SCHOOL_NORMAL=0,SPELL_SCHOOL_HOLY,SPELL_SCHOOL_FIRE,SPELL_SCHOOL_NATURE,SPELL_SCHOOL_FROST,SPELL_SCHOOL_SHADOW,SPELL_SCHOOL_ARCANE,MAX_SPELL_SCHOOL};
constexpr unsigned AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,UNIT_MOD_ATTACK_POWER=7,UNIT_MOD_ATTACK_POWER_RANGED=8,TOTAL_VALUE=0,CLASSMASK_WAND_USERS=8,SPELL_SCHOOL_MASK_NORMAL=1,UNIT_MOD_RESISTANCE_START=0;
struct AuraEffect;
struct Unit{bool player=true,pet=false;unsigned classmask=0,dodges=0,updates=0;int group=0;float values[9]={};bool IsPlayer(){return player;}bool IsPet(){return pet;}Unit*ToPlayer(){return player?this:nullptr;}unsigned getClassMask(){return classmask;}void HandleStatFlatModifier(int index,int,float amount,bool apply){values[index]+=apply?amount:-amount;}void UpdateResistanceBuffModsMod(int){++updates;}void UpdateDodgePercentage(){++dodges;}int GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,unsigned,bool,unsigned){return group;}};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect{unsigned id=0,index=0,type=0;int amount=0,misc=0;int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}unsigned GetAuraType()const{return type;}void HandleAuraModResistance(AuraApplication const*,uint8,bool)const;void HandleAuraModDodgePercent(AuraApplication const*,uint8,bool)const;void HandleAuraModAttackPower(AuraApplication const*,uint8,bool)const;void HandleAscensionModAttackPowerFlat(AuraApplication const*,uint8,bool)const;void HandleAuraModRangedAttackPower(AuraApplication const*,uint8,bool)const;};
@METHODS@
void Run(unsigned id,unsigned index,unsigned type,int amount,int misc){Unit u;AuraEffect a{id,index,type,amount,misc};AuraApplication app{&u};if(type==22){a.HandleAuraModResistance(&app,0,true);for(auto n:u.values)assert(n==0);a.HandleAuraModResistance(&app,1,true);for(unsigned j=0;j<7;++j)assert(u.values[j]==((misc&(1<<j))?amount:0));a.HandleAuraModResistance(&app,1,false);for(auto n:u.values)assert(n==0);if(misc==1&&amount>0){u.group=amount;a.HandleAuraModResistance(&app,1,true);assert(u.values[0]==0);u.group=amount/2;a.HandleAuraModResistance(&app,1,true);assert(u.values[0]==amount-u.group);a.HandleAuraModResistance(&app,1,false);assert(u.values[0]==0);}}else if(type==49){a.HandleAuraModDodgePercent(&app,0,true);assert(!u.dodges);a.HandleAuraModDodgePercent(&app,1,true);a.HandleAuraModDodgePercent(&app,1,false);assert(u.dodges==2);u.player=false;a.HandleAuraModDodgePercent(&app,1,true);assert(u.dodges==2);}else if(type==344){a.HandleAscensionModAttackPowerFlat(&app,0,true);assert(!u.values[7]&&!u.values[8]);a.HandleAscensionModAttackPowerFlat(&app,1,true);assert(u.values[7]==amount&&u.values[8]==amount);a.HandleAscensionModAttackPowerFlat(&app,1,false);assert(!u.values[7]&&!u.values[8]);u.classmask=8;a.HandleAscensionModAttackPowerFlat(&app,1,true);assert(u.values[7]==amount&&!u.values[8]);}else{a.HandleAuraModAttackPower(&app,1,true);assert(u.values[7]==amount&&!u.values[8]);a.HandleAuraModAttackPower(&app,1,false);assert(!u.values[7]);}}
int main(){@CASES@}
'''.replace('@METHODS@','\n'.join(block(s,'void AuraEffect::'+name+'(')for name in ['HandleAuraModResistance','HandleAuraModDodgePercent','HandleAuraModAttackPower','HandleAscensionModAttackPowerFlat','HandleAuraModRangedAttackPower'])).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual armor22/dodge49/meleeAP99/AscensionAP344 nativehandlers '+str(count)+'Cloudslots: allDemoralizingRoarranks affectbothmelee+rangedAP, armorstatselector+strongergroupdelta, apply/remove/mode/wandclass/NPCdodgeboundaries. Groupdiscovery/finalstats/dodgeformula are explicitadapters; effectdispatcher/nativeenum bindings sourcecheckedseparately.')

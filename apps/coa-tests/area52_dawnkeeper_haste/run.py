from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text()
 handlers='\n'.join(extract(aura,s) for s in ('void AuraEffect::HandleModCombatSpeedPct(', 'void AuraEffect::HandleModCastingSpeed(', 'void AuraEffect::HandleModMeleeRangedSpeedPct(', 'void AuraEffect::HandleModMeleeSpeedPct(', 'void AuraEffect::HandleAuraModRangedHaste('))
 timing='\n'.join(extract(unit,s) for s in ('void Unit::ApplyCastTimePercentMod(', 'void Unit::ApplyAttackTimePercentMod('))
 import json,os
 records=json.loads((Path(os.environ['DAWNKEEPER_SCOPE'])/'dependency-records.json').read_text())
 cases=[]
 for id in [14913,15012,215012,34908,34909,34910]:
  r=records[str(id)]['fields'];assert r[72]==6 and r[96]==65;cases.append('Test('+str(id)+','+str(r[81]+r[75])+');')
 metadata=extract((ROOT/'src/server/coa/AscensionDummyFixPriest.cpp').read_text(),'void ApplyAscensionDummyFixPriestContracts(')
 code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <map>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using WeaponAttackType=unsigned;
constexpr unsigned AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,BASE_ATTACK=0,OFF_ATTACK=1,RANGED_ATTACK=2,UNIT_FIELD_BASEATTACKTIME=10,UNIT_MOD_CAST_SPEED=20,SPELL_AURA_MELEE_SLOW=193,SPELL_AURA_MOD_CASTING_SPEED_NOT_STACK=65,EFFECT_1=1,SPELL_AURA_MOD_MELEE_HASTE=138;
unsigned AsUnderlyingType(unsigned a){return a;}void ApplyPercentModFloatVar(float& v,float pct,bool apply){if(apply)v*=1+pct/100;else v/=1+pct/100;}
struct AuraEffect;struct Unit{int exclusive=0;bool instant=false;std::map<unsigned,float>fields{{10,2000},{11,2000},{12,2000},{20,1}};float m_modAttackSpeedPct[3]={1,1,1};unsigned m_attackTimer[3]={1000,1000,1000};float GetFloatValue(unsigned f){return fields[f];}void SetFloatValue(unsigned f,float v){fields[f]=v;}float GetAttackTime(unsigned){return 2000;}int GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,unsigned){return exclusive;}void SetInstantCast(bool v){instant=v;}void ApplyCastTimePercentMod(float,bool);void ApplyAttackTimePercentMod(WeaponAttackType,float,bool);};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect{int amount=20;unsigned type=65;int GetAmount()const{return amount;}unsigned GetAuraType()const{return type;}void HandleModCombatSpeedPct(AuraApplication const*,uint8,bool)const;void HandleModCastingSpeed(AuraApplication const*,uint8,bool)const;void HandleModMeleeRangedSpeedPct(AuraApplication const*,uint8,bool)const;void HandleModMeleeSpeedPct(AuraApplication const*,uint8,bool)const;void HandleAuraModRangedHaste(AuraApplication const*,uint8,bool)const;};
@TIMING@
@HANDLERS@
bool close(float a,float b){return std::abs(a-b)<.001;}
namespace Area52MysticRealm{bool profile=true;bool UsesFreePickEngine(){return profile;}}
struct SpellInfo{unsigned Id=0;struct Effect{unsigned Effect=0,ApplyAuraName=0;bool IsAura(unsigned a)const{return Effect==6&&ApplyAuraName==a;}};Effect Effects[3]{};};
@METADATA@
void Test(unsigned id,int amount){SpellInfo info;info.Id=id;info.Effects[1]={6,65};Area52MysticRealm::profile=false;ApplyAscensionDummyFixPriestContracts(&info);assert(info.Effects[1].ApplyAuraName==65);Area52MysticRealm::profile=true;ApplyAscensionDummyFixPriestContracts(&info);assert(info.Effects[1].ApplyAuraName==193);ApplyAscensionDummyFixPriestContracts(&info);assert(info.Effects[1].ApplyAuraName==193);Unit u;AuraApplication app{&u};AuraEffect haste{amount,193};haste.HandleModCombatSpeedPct(&app,1,true);assert(close(u.fields[20],1.f/(1+amount/100.f)));for(unsigned a=0;a<3;++a)assert(close(u.fields[10+a],2000.f/(1+amount/100.f)));haste.HandleModCombatSpeedPct(&app,1,false);assert(close(u.fields[20],1));for(unsigned a=0;a<3;++a)assert(close(u.fields[10+a],2000));u.exclusive=10;haste.HandleModCombatSpeedPct(&app,1,true);assert(close(u.fields[20],1)&&close(u.fields[10],2000));u.exclusive=0;haste.HandleModCombatSpeedPct(&app,0,true);assert(close(u.fields[20],1));}
int main(){@CASES@SpellInfo wrong;wrong.Id=999;wrong.Effects[1]={6,65};ApplyAscensionDummyFixPriestContracts(&wrong);assert(wrong.Effects[1].ApplyAuraName==65);ApplyAscensionDummyFixPriestContracts(nullptr);}
'''.replace('@TIMING@',timing).replace('@HANDLERS@',handlers).replace('@METADATA@',metadata).replace('@CASES@',''.join(cases))
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS exact early Priest metadata and whole native combined-haste handler/timing functions for all6HealingFocus/Enlightenment ranks: actual1/2/3% cast/main/off/ranged, apply/remove/noop mode/strongerexclusive controls; profile-off/unrelated/null/repeated metadata. Stat/aura/packet stores adapted; final character stats/rank lifecycle separately qualified.')
if __name__=='__main__':main()

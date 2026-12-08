from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text()
 handlers='\n'.join(extract(aura,s) for s in ('void AuraEffect::HandleModCastingSpeed(', 'void AuraEffect::HandleModMeleeRangedSpeedPct(', 'void AuraEffect::HandleModMeleeSpeedPct(', 'void AuraEffect::HandleAuraModRangedHaste('))
 timing='\n'.join(extract(unit,s) for s in ('void Unit::ApplyCastTimePercentMod(', 'void Unit::ApplyAttackTimePercentMod('))
 data=json.loads((Path(__file__).parent/'borrowed-haste-records.json').read_text());amounts=[]
 for id in range(59887,59892):
  r=data[str(id)]['record'];assert r[71]==6 and r[95]==65 and r[74]==1;amounts.append(r[80]+1)
 assert amounts==[4,8,12,16,20]
 helpers=json.loads((Path(__file__).parent/'resource-helper-records.json').read_text())['records']
 for i,id in enumerate([966120,966121,966122]):
  r=helpers[str(id)]['record'];assert r[95:98]==[65,138,140] and r[49]==3 and r[80:83]==[i]*3 and helpers[str(id)]['duration'][1]==10000
 assert helpers['844405']['record'][95]==31 and helpers['844405']['record'][80]+1==30 and helpers['844405']['duration'][1]==3000
 code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <map>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using WeaponAttackType=unsigned;
constexpr unsigned AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,BASE_ATTACK=0,OFF_ATTACK=1,RANGED_ATTACK=2,UNIT_FIELD_BASEATTACKTIME=10,UNIT_MOD_CAST_SPEED=20,SPELL_AURA_MOD_MELEE_HASTE=138;
unsigned AsUnderlyingType(unsigned a){return a;}void ApplyPercentModFloatVar(float& v,float pct,bool apply){if(apply)v*=1+pct/100;else v/=1+pct/100;}
struct AuraEffect;struct Unit{int exclusive=0;bool instant=false;std::map<unsigned,float>fields{{10,2000},{11,2000},{12,2000},{20,1}};float m_modAttackSpeedPct[3]={1,1,1};unsigned m_attackTimer[3]={1000,1000,1000};float GetFloatValue(unsigned f){return fields[f];}void SetFloatValue(unsigned f,float v){fields[f]=v;}float GetAttackTime(unsigned){return 2000;}int GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,unsigned){return exclusive;}void SetInstantCast(bool v){instant=v;}void ApplyCastTimePercentMod(float,bool);void ApplyAttackTimePercentMod(WeaponAttackType,float,bool);};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect{int amount=20;unsigned type=65;int GetAmount()const{return amount;}unsigned GetAuraType()const{return type;}void HandleModCastingSpeed(AuraApplication const*,uint8,bool)const;void HandleModMeleeRangedSpeedPct(AuraApplication const*,uint8,bool)const;void HandleModMeleeSpeedPct(AuraApplication const*,uint8,bool)const;void HandleAuraModRangedHaste(AuraApplication const*,uint8,bool)const;};
@TIMING@
@HANDLERS@
bool close(float a,float b){return std::abs(a-b)<.001;}
int main(){for(int amount:{33,40}){Unit u;AuraApplication app{&u};AuraEffect ranged{amount,140};ranged.HandleAuraModRangedHaste(&app,0,true);assert(close(u.fields[12],2000));ranged.HandleAuraModRangedHaste(&app,1,true);assert(close(u.fields[12],2000.f/(1+amount/100.f)));assert(close(u.fields[10],2000)&&close(u.fields[11],2000)&&close(u.fields[20],1));ranged.HandleAuraModRangedHaste(&app,1,false);assert(close(u.fields[12],2000)&&close(u.m_modAttackSpeedPct[2],1));}

 for(int rank:{1,2,3})for(int stacks:{1,2,3}){int amount=rank*stacks;Unit u;AuraApplication app{&u};AuraEffect cast{amount,65},melee{amount,138},ranged{amount,140};cast.HandleModCastingSpeed(&app,1,true);melee.HandleModMeleeSpeedPct(&app,1,true);ranged.HandleAuraModRangedHaste(&app,1,true);assert(close(u.fields[20],1.f/(1+amount/100.f)));for(unsigned a=0;a<3;++a)assert(close(u.fields[10+a],2000.f/(1+amount/100.f)));cast.HandleModCastingSpeed(&app,1,false);melee.HandleModMeleeSpeedPct(&app,1,false);ranged.HandleAuraModRangedHaste(&app,1,false);assert(close(u.fields[20],1));for(unsigned a=0;a<3;++a)assert(close(u.fields[10+a],2000));}

 for(int amount:{4,8,12,16,20}){Unit u;AuraApplication app{&u};AuraEffect borrowed{amount,65};borrowed.HandleModCastingSpeed(&app,1,true);assert(close(u.fields[20],1.f/(1+amount/100.f)));for(unsigned a=0;a<3;++a)assert(close(u.fields[10+a],2000));borrowed.HandleModCastingSpeed(&app,1,false);assert(close(u.fields[20],1));borrowed.HandleModCastingSpeed(&app,1,true);assert(close(u.fields[20],1.f/(1+amount/100.f)));}

 for(unsigned rank:{1u,2u,3u}){Unit u;AuraApplication app{&u};AuraEffect cast{20,65},attack{20,192};cast.HandleModCastingSpeed(&app,1,true);attack.HandleModMeleeRangedSpeedPct(&app,1,true);assert(close(u.fields[20],1.f/1.2f));for(unsigned a=0;a<3;++a){assert(close(u.fields[10+a],2000.f/1.2f));assert(close(u.m_modAttackSpeedPct[a],1.f/1.2f));assert(u.m_attackTimer[a]==833);}
 cast.HandleModCastingSpeed(&app,1,false);attack.HandleModMeleeRangedSpeedPct(&app,1,false);assert(close(u.fields[20],1));for(unsigned a=0;a<3;++a)assert(close(u.fields[10+a],2000)&&close(u.m_modAttackSpeedPct[a],1));
 u.exclusive=30;cast.HandleModCastingSpeed(&app,1,true);attack.HandleModMeleeRangedSpeedPct(&app,1,true);assert(close(u.fields[20],1)&&close(u.fields[10],2000));
 u.exclusive=0;cast.HandleModCastingSpeed(&app,0,true);attack.HandleModMeleeRangedSpeedPct(&app,0,true);assert(close(u.fields[20],1)&&close(u.fields[10],2000));
 }
}
'''.replace('@TIMING@',timing).replace('@HANDLERS@',handlers)
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS selected AutoShot33/RapidFire40 ranged-only apply/remove plus full native casting and melee/ranged haste handlers plus timing functions:20% applies1/1.2 speed factor to casting/main/off/ranged, restores baseline, preserves stronger exclusive buff and respects mode. Native metadata/procchance/startup separate; timers modeled as existinghalfway attacks.')
if __name__=='__main__':main()

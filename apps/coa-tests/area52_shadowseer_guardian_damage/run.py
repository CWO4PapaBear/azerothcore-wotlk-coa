
from pathlib import Path
import json,os,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Entities/Unit/StatSystem.cpp').read_text();native=block(s,'void Guardian::UpdateAttackPowerAndDamage(')+'\n'+block(s,'void Guardian::UpdateDamagePhysical(')
header=(R/'src/server/game/Entities/Pet/AscensionLevelDamageSummons.h').read_text();start=header.index('constexpr std::array');end=header.index('\n#endif',start);leveldamage=header[start:end]
code=r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <map>
using uint32=unsigned;using int32=int;using WeaponAttackType=int;using UnitMods=int;
constexpr int UNIT_CREATED_BY_SPELL=0,CLASS_NECROMANCER=1,CLASS_TINKER=2,UNIT_MOD_ATTACK_POWER=0,UNIT_MOD_DAMAGE_MAINHAND=1,BASE_VALUE=0,BASE_PCT=1,TOTAL_VALUE=2,TOTAL_PCT=3,STAT_STRENGTH=0,STAT_AGILITY=1,NPC_IMP=416,NPC_FELGUARD=17252,SPELL_GLYPH_OF_FELGUARD=56246,EFFECT_0=0,UNIT_FIELD_ATTACK_POWER=1,UNIT_FIELD_ATTACK_POWER_MODS=2,UNIT_FIELD_ATTACK_POWER_MULTIPLIER=3,UNIT_FIELD_MINDAMAGE=4,UNIT_FIELD_MAXDAMAGE=5,BASE_ATTACK=0,MINDAMAGE=0,MAXDAMAGE=1,BASE_MINDAMAGE=1,BASE_MAXDAMAGE=2,HAPPY=1,CONTENT=2,UNHAPPY=3;
struct AuraEffect{int GetAmount()const{return 0;}};
struct Unit{int getClass(){return 0;}AuraEffect const*GetAuraEffectOfRankedSpellOrTwin(int,int){return nullptr;}};
struct Creature{void UpdateAttackPowerAndDamage(bool){assert(false);}void UpdateDamagePhysical(int){assert(false);}};
int GetStockPetEntry(int entry){return entry;}
@LEVELDAMAGE@
struct Guardian:Creature
{
 int entry=0,attack=2000;float strength=0,agility=0,min=0,max=0;float mods[2][4]{{0,1,0,1},{0,1,0,1}};std::map<int,float>fields;
 Unit*GetOwner(){return nullptr;}bool HasAura(int){return false;}int GetUInt32Value(int){return 0;}int GetEntry(){return entry;}
 bool IsPetGhoul(){return false;}float GetStat(int id){return id==0?strength:agility;}
 float GetFlatModifierValue(int mod,int slot){return mods[mod][slot];}float GetPctModifierValue(int mod,int slot){return mods[mod][slot];}
 void SetStatFlatModifier(int mod,int slot,float n){mods[mod][slot]=n;}
 void SetInt32Value(int id,int32 n){fields[id]=n;}void SetFloatValue(int id,float n){fields[id]=n;}
 int GetAttackTime(int){return attack;}float GetTotalAttackPowerValue(int){return std::max(0.f,(fields[1]+fields[2])*(1.f+fields[3]));}
 float GetWeaponDamageRange(int,int slot){return slot==0?min:max;}
 bool IsHunterPet(){return false;}Guardian*ToPet(){return this;}int GetHappinessState(){return CONTENT;}
 void SetStatFloatValue(int id,float n){fields[id]=n;}
 void UpdateAttackPowerAndDamage(bool ranged=false);void UpdateDamagePhysical(int);
};
@NATIVE@
bool close(float a,float b){return std::abs(a-b)<.002f;}
void Run(int entry,int level,float strength,float agility,float min,float max)
{
 for(int sp:{0,100,1000})for(float multiplier:{1.f,1.1f})
 {
  Guardian g;g.entry=entry;g.strength=strength;g.agility=agility;
  g.min=entry==19668?float(level)*1.5f:min;g.max=entry==19668?float(level)*3.5f:max;g.attack=entry==19668?1500:2000;
  int inherited=entry==19668?sp*3:sp*57/100;g.mods[0][2]=inherited;g.mods[0][3]=multiplier;
  g.UpdateAttackPowerAndDamage();float ap=std::max(0.f,(float(int(2*strength-20))+inherited)*multiplier);
  assert(g.fields[1]==int(2*strength-20)&&g.fields[2]==inherited);
  float expectedMin=g.min+ap/14.f*(g.attack/1000.f),expectedMax=g.max+ap/14.f*(g.attack/1000.f);
  assert(close(g.fields[4],expectedMin)&&close(g.fields[5],expectedMax));
  auto before=g.fields;g.UpdateAttackPowerAndDamage(true);assert(g.fields==before);g.UpdateDamagePhysical(1);assert(g.fields==before);
 }
}
int main(){@CASES@}
"""
rows=json.loads((T/'guardian-stats-world-current.json').read_text())['cloud']['rows']['levelstats'];assert len(rows)==320
cases=[]
for row in rows:
 entry,level,hp,mana,armor,strength,agi,sta,intellect,spi,low,high=row
 cases.append('Run('+','.join(map(str,[entry,level,strength,agi,float(low),float(high)]))+');')
code=code.replace('@LEVELDAMAGE@',leveldamage).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole GuardianUpdateAttackPowerAndDamage/UpdateDamagePhysical with actual320petlevel records, captured3demon weapons/fiend1.5..3.5level weapons, physicalAP stat arithmetic plus separatelyqualified57/300percent inherited AP,1.5/2sec intervals, multiplier cases, ranged/offhand exclusion. Field/aura transports and final combat mitigation adapted; unrelatedcustom guardian/glyph/happiness branches notselected.')

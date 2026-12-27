from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text())
s=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text();a=s.index('    //add dynamic flat mods',s.index('void Player::UpdateAttackPowerAndDamage('));b=s.index('    float attPowerMultiplier',a);attack=s[a:b]
s=(root/'src/server/game/Entities/Player/PlayerUpdates.cpp').read_text();a=s.index('    int32 amount = m_baseRatingValue[cr];',s.index('void Player::UpdateRating('));b=s.index('    bool affectStats',a);rating=s[a:b]
cases=[]
for row in queue:
 if row['root'] not in [56339,18551]:continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields'];signed=lambda v:v-(4294967296 if v>=2147483648 else 0)
  if row['root']==56339:
   assert r[95]==268 and r[96]==212 and r[110]==r[111]==2
   cases.append(f'Attack({id},{signed(r[80])+r[74]},{signed(r[81])+r[75]});')
  else:
   assert r[97]==220 and r[112]==1792 and r[115]==3
   cases.append(f'Rating({id},{signed(r[82])+r[76]},{r[112]},{r[115]});')
code=r"""#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <vector>
using int32=int;using uint32=unsigned;using uint16=std::uint16_t;using Stats=int;using CombatRating=int;
constexpr int SPELL_AURA_MOD_RANGED_ATTACK_POWER_OF_STAT_PERCENT=212,SPELL_AURA_MOD_ATTACK_POWER_OF_STAT_PERCENT=268,SPELL_AURA_MOD_ATTACK_POWER_OF_ARMOR=285,SPELL_AURA_MOD_RATING_FROM_STAT=220,CLASSMASK_WAND_USERS=1,PLAYER_FIELD_COMBAT_RATING_1=100;
struct AuraEffect{unsigned id;int type,amount,misc,miscB=0;int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetMiscValueB()const{return miscB;}};
template<class T,class U>float CalculatePct(T value,U percent){return float(value)*float(percent)/100.f;}
struct Player{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList ap,rap,armor,rating;float stats[5]={11,33,317,123,71};int m_baseRatingValue[32]{};unsigned fields[32]{};bool wand=false;float GetStat(int stat)const{return stats[stat];}float GetArmor()const{return 12345;}float GetArmorWithoutBattlegroundLift()const{assert(false);return 0;}int getClassMask()const{return wand?1:0;}AuraEffectList const&GetAuraEffectsByType(int type)const{return type==212?rap:type==268?ap:type==285?armor:rating;}void SetUInt32Value(unsigned index,unsigned value){fields[index-100]=value;}float AttackPower(bool ranged){float attPowerMod=100;@ATTACK@ return attPowerMod;}void UpdateRating(int cr){@RATING@}};
void Attack(unsigned id,int melee,int ranged){Player p;AuraEffect a{id,268,melee,2},b{id,212,ranged,2};for(float stamina:{0.f,100.f,317.f,3333.f}){p.stats[2]=stamina;p.ap={&a};p.rap={&b};assert(std::abs(p.AttackPower(false)-(100+stamina*melee/100.f))<.001f);assert(std::abs(p.AttackPower(true)-(100+stamina*ranged/100.f))<.001f);p.wand=true;assert(p.AttackPower(true)==100);assert(std::abs(p.AttackPower(false)-(100+stamina*melee/100.f))<.001f);p.wand=false;p.ap.clear();p.rap.clear();assert(p.AttackPower(false)==100&&p.AttackPower(true)==100);}}
void Rating(unsigned id,int amount,int mask,int miscB){Player p;AuraEffect aura{id,220,amount,mask,miscB};for(float intellect:{0.f,100.f,123.f,3333.f}){p.stats[3]=intellect;for(int cr=0;cr<31;++cr){p.m_baseRatingValue[cr]=10;p.rating={&aura};p.UpdateRating(cr);assert(p.fields[cr]==unsigned(10+((mask&(1<<cr))?int(intellect*amount/100.f):0)));p.rating.clear();p.UpdateRating(cr);assert(p.fields[cr]==10);p.m_baseRatingValue[cr]=-20;p.UpdateRating(cr);assert(p.fields[cr]==0);}}}
int main(){@CASES@}
""".replace('@ATTACK@',attack).replace('@RATING@',rating).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native dynamic AP/RAP-from-stat and actual rating field update: HunterVsWild3ranks7/14/20percentStamina; MentalStrength3ranks2/4/6percentIntellect for exactly melee/ranged/spell critrating; multiple statvalues, truncation, wandRAP exclusion, removal, unrelatedstat/ratings and negativeclamp. Final weapon damage, rating-to-percent coefficients and stat-change dispatch separate gates.')

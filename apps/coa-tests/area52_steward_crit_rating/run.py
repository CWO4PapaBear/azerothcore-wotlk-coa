from pathlib import Path
import subprocess,tempfile,struct
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 crit=extract((ROOT/'src/server/game/Entities/Unit/StatSystem.cpp').read_text(),'void Player::UpdateSpellCritChance(')
 rating=extract((ROOT/'src/server/game/Entities/Player/PlayerUpdates.cpp').read_text(),'void Player::UpdateRating(');rating=rating[:rating.index('    bool affectStats')]+ '}\n'
 raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert(f,z)==(234,936);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
 tests=[]
 for ids,slot,amounts in (((411000,411001,411002),0,(2,4,6)),((20257,20258,20259),1,(1,2,3)),((11232,12500,12501),1,(1,2,3))):
  for id,amount in zip(ids,amounts):
   r=rows[id];assert r[71+slot]==6 and r[95+slot]==71 and r[80+slot]+1==amount;mask=r[110+slot]
   tests.append(f'{{AuraEffect e{{71,{amount},{mask},0}};p.effects={{&e}};for(unsigned school=0;school<7;++school){{p.UpdateSpellCritChance(school);assert(p.values[school]==(school?2+(({mask}&(1u<<school))?{amount}:0):0));}}p.effects.clear();p.UpdateSpellCritChance(2);assert(p.values[2]==2);}}')
 for id,amount in ((18551,2),(18552,4),(18553,6)):
  r=rows[id];assert r[71+2]==6 and r[95+2]==220 and r[80+2]+1==amount and r[113+2]==3;mask=r[112]
  tests.append(f'{{AuraEffect e{{220,{amount},{mask},3}};p.effects={{&e}};for(unsigned rating=0;rating<25;++rating){{p.UpdateRating(rating);assert(p.values[100+rating]==5+(({mask}&(1u<<rating))?{amount*10}:0));}}p.effects.clear();p.UpdateRating(8);assert(p.values[108]==5);}}')
 code=r'''
#include <cassert>
#include <map>
#include <vector>
using uint32=unsigned;using uint16=unsigned short;using int32=int;using CombatRating=unsigned;using Stats=int;
constexpr unsigned SPELL_SCHOOL_NORMAL=0,PLAYER_SPELL_CRIT_PERCENTAGE1=0,PLAYER_FIELD_COMBAT_RATING_1=100,CR_CRIT_SPELL=10,SPELL_AURA_MOD_SPELL_CRIT_CHANCE=57,SPELL_AURA_MOD_CRIT_PCT=290,SPELL_AURA_MOD_SPELL_CRIT_CHANCE_SCHOOL=71,SPELL_AURA_MOD_RATING_FROM_STAT=220;
struct AuraEffect{unsigned type;int amount,misc,miscb;int GetMiscValue()const{return misc;}int GetMiscValueB()const{return miscb;}int GetAmount()const{return amount;}};
using AuraEffectList=std::vector<AuraEffect const*>;float CalculatePct(float a,float b){return a*b/100;}
struct Player{AuraEffectList effects;std::map<unsigned,float>values;unsigned m_baseRatingValue[25];Player(){for(auto&v:m_baseRatingValue)v=5;}float GetSpellCritFromIntellect(){return 1;}float GetRatingBonusValue(unsigned){return 1;}int GetTotalAuraModifier(unsigned a,unsigned b){int n=0;for(auto e:effects)if(e->type==a||e->type==b)n+=e->amount;return n;}int GetTotalAuraModifierByMiscMask(unsigned type,unsigned mask){int n=0;for(auto e:effects)if(e->type==type&&(e->misc&mask))n+=e->amount;return n;}void SetFloatValue(unsigned f,float v){values[f]=v;}void SetUInt32Value(unsigned f,unsigned v){values[f]=v;}auto const&GetAuraEffectsByType(unsigned){return effects;}float GetStat(unsigned s){return s==3?1000:0;}void UpdateSpellCritChance(uint32);void UpdateRating(CombatRating);};
@CRIT@
@RATING@
int main(){Player p;@TESTS@}
'''.replace('@CRIT@',crit).replace('@RATING@',rating).replace('@TESTS@',''.join(tests))
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS full native school crit calculation for Raze/DivineIntellect/ArcaneMind allranks; native UpdateRating stat-conversion prefix for MentalStrength allranks/all25ratingmasks with exact DBC mapping. Rating downstream recalculation and percentstat acquisition separate.')
if __name__=='__main__':main()

from pathlib import Path
import subprocess,tempfile,struct
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();functions='\n'.join(extract(source,x) for x in ('int32 Unit::SpellBaseDamageBonusDone(', 'int32 Unit::SpellBaseHealingBonusDone('))
 raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert(f,z)==(234,936);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
 contract=extract((ROOT/'src/server/coa/AscensionSummonedEffects.cpp').read_text(),'static void ApplyArea52StewardTalentContract(')
 tests=[]
 for ids,slot,aura,amounts,stat in (((20257,20258,20259),0,175,(3,6,9),3),((31837,31838,31839),1,175,(4,8,12),3),((30867,30868,30869),0,175,(4,8,12),3),((31837,31838,31839),0,174,(4,8,12),3),((44399,),1,174,(15,),4)):
  for id,amount in zip(ids,amounts):
   r=rows[id];assert r[71+slot]==6 and r[95+slot]==aura and r[80+slot]+1==amount
   misc=r[110+slot];miscb=r[113+slot]
   used=misc if aura==175 and 0<=misc<5 and id not in (31837,31838,31839) else miscb;assert used==stat
   if aura==175 and id in (31837,31838,31839):assert (misc,miscb)==(2,3)
   tests.append(f'{{AuraEffect e{{{id},{aura},{amount},{misc},{miscb},{slot}}};u.effects={{&e}};assert(u.SpellBaseHealingBonusDone(2)=={1000*amount//100 if aura==175 else 0});assert(u.SpellBaseDamageBonusDone(2)=={(1000 if stat==3 else 800)*amount//100 if aura==174 else 0});'+(f'assert(u.SpellBaseDamageBonusDone(4)=={0 if misc==2 else 800*amount//100});' if aura==174 else '')+'u.effects.clear();assert(u.SpellBaseHealingBonusDone(2)==0&&u.SpellBaseDamageBonusDone(2)==0);}')
 import os,json
 scope=Path(os.environ['SHADOWSEER_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text());fel=[]
 for id,v in records.items():
  if v['name']!='Fel Intelligence':continue
  f=v['fields'];assert list(rows[int(id)])==f and f[72]==65 and f[96]==345 and f[111]==126
  fel.append((int(id),f[81]+1))
 assert len(fel)==5
 for id,amount in tuple(fel)+((1459,2),(1460,7),(1461,15),(10156,20),(10157,27),(23028,27),(27126,50),(27127,50),(42995,70),(43002,70)):
  r=rows[id];assert r[72] in (6,65) and r[96]==345 and r[81]+1==amount and r[111]==(126 if id in {54424,57564,57565,57566,57567} else 127)
  tests.append(f'{{AuraEffect e{{{id},345,{amount},{r[111]},0,1}};u.effects={{&e}};assert(u.SpellBaseHealingBonusDone(2)=={amount}&&u.SpellBaseDamageBonusDone(2)=={amount});u.spiritpath=true;assert(u.SpellBaseHealingBonusDone(2)=={2*amount}&&u.SpellBaseDamageBonusDone(2)=={amount});AscensionFreePick::applies=false;assert(u.SpellBaseHealingBonusDone(2)=={amount});AscensionFreePick::applies=true;u.spiritpath=false;u.intellectpath=true;assert(u.SpellBaseHealingBonusDone(2)=={amount}&&u.SpellBaseDamageBonusDone(2)=={2*amount});u.intellectpath=false;u.effects.clear();assert(u.SpellBaseHealingBonusDone(2)==0&&u.SpellBaseDamageBonusDone(2)==0);}}')
 code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <limits>
#include <vector>
using int32=int;using int64=long long;using uint32=unsigned;using SpellSchoolMask=unsigned;using Stats=int;
constexpr int STAT_STRENGTH=0,STAT_INTELLECT=3,MAX_STATS=5,BASE_ATTACK=0,EFFECT_1=1,SPELL_AURA_MOD_MELEE_RANGED_HASTE=192;
enum{SPELL_AURA_MOD_DAMAGE_DONE=13,SPELL_AURA_ASCENSION_MOD_SPELL_POWER_FLAT=345,SPELL_AURA_MOD_SPELL_DAMAGE_OF_STAT_PERCENT=174,SPELL_AURA_MOD_SPELL_DAMAGE_OF_ATTACK_POWER=237,SPELL_AURA_MOD_HEALING_DONE=135,SPELL_AURA_MOD_SPELL_HEALING_OF_STAT_PERCENT=175,SPELL_AURA_MOD_SPELL_HEALING_OF_ATTACK_POWER=238};
struct SpellEffectInfo{int MiscValue=0,MiscValueB=0,ApplyAuraName=0,BasePoints=0,DieSides=1;};struct SpellInfo{unsigned Id=0;int EquippedItemClass=-1,EquippedItemInventoryTypeMask=0;SpellEffectInfo Effects[3];};
namespace AscensionFreePick{bool Enabled(){return true;}}
@CONTRACT@
struct AuraEffect{unsigned id;int type,amount,misc,miscb,index=0;mutable SpellInfo info;int GetMiscValue()const{return misc;}int GetMiscValueB()const{return miscb;}int GetAmount()const{return amount;}unsigned GetId()const{return id;}unsigned GetEffIndex()const{return index;}SpellInfo const* GetSpellInfo()const{info.Id=id;info.Effects[index]={misc,miscb,type};ApplyArea52StewardTalentContract(&info);return &info;}};
using AuraEffectList=std::vector<AuraEffect const*>;
struct Unit;namespace AscensionFreePick{bool applies=true;bool Applies(Unit*){return applies;}}
float CalculatePct(float a,float b){return a*b/100;}
struct Unit{bool intellectpath=false,spiritpath=false;int basePower=0,baseHealing=0;AuraEffectList effects,filtered;bool IsPlayer(){return true;}Unit* ToPlayer(){return this;}bool HasAura(unsigned id){return (intellectpath&&id==84866)||(spiritpath&&id==84867);}int GetBaseSpellPowerBonus(){return basePower;}int GetBaseSpellDamageBonus(){return 0;}int GetBaseSpellHealingBonus(){return baseHealing;}float GetStat(int s){return s==3?1000:s==4?800:0;}int GetTotalAttackPowerValue(int){return 0;}
 template<class P>int GetTotalAuraModifier(int type,P p){int sum=0;for(auto e:effects)if(e->type==type&&p(e))sum+=e->amount;return sum;}int GetTotalAuraModifierByMiscMask(int type,unsigned mask){return GetTotalAuraModifier(type,[&](auto e){return e->misc&mask;});}
 AuraEffectList const&GetAuraEffectsByType(int type){filtered.clear();for(auto e:effects)if(e->type==type)filtered.push_back(e);return filtered;}
 int SpellBaseDamageBonusDone(SpellSchoolMask);int SpellBaseHealingBonusDone(SpellSchoolMask);
};
@FUNCTIONS@
int main(){Unit u;@TESTS@
 u.effects.clear();u.basePower=100;u.baseHealing=0;u.intellectpath=true;assert(u.SpellBaseDamageBonusDone(32)==200);assert(u.SpellBaseHealingBonusDone(32)==100);
 AuraEffect bonus{1459,345,70,127,0,1};u.effects={&bonus};assert(u.SpellBaseDamageBonusDone(32)==340);assert(u.SpellBaseHealingBonusDone(32)==170);

 u.intellectpath=false;assert(u.SpellBaseDamageBonusDone(32)==170);u.effects.clear();u.basePower=0;
 for(int value:{0,1,99,101,10000}){u.basePower=value;u.intellectpath=true;assert(u.SpellBaseDamageBonusDone(32)==value*2);assert(u.SpellBaseHealingBonusDone(32)==value);AscensionFreePick::applies=false;assert(u.SpellBaseDamageBonusDone(32)==value);AscensionFreePick::applies=true;u.intellectpath=false;}u.basePower=0;
 for(unsigned rank=1;rank<=3;++rank){AuraEffect mastery{31583+rank,174,int(rank*3),127,3,0};u.effects={&mastery};assert(u.SpellBaseDamageBonusDone(32)==int(rank*30));assert(u.SpellBaseHealingBonusDone(32)==0);u.intellectpath=true;u.basePower=100;assert(u.SpellBaseDamageBonusDone(32)==200+int(rank*60));assert(u.SpellBaseHealingBonusDone(32)==100);u.intellectpath=false;u.basePower=0;}u.effects.clear();

 for(unsigned level=1;level<=80;++level)for(unsigned copies=1;copies<=3;++copies){int amount=int(level*copies*2/5);AuraEffect wizard{781300,345,amount,127,0,0};u.effects={&wizard};u.intellectpath=true;for(unsigned school:{2u,4u,8u,16u,32u,64u}){assert(u.SpellBaseDamageBonusDone(school)==2*amount);assert(u.SpellBaseHealingBonusDone(school)==amount);}u.effects.clear();u.intellectpath=false;}
 u.intellectpath=true;u.basePower=2147483647;assert(u.SpellBaseDamageBonusDone(32)==2147483647);u.basePower=-2147483647;assert(u.SpellBaseDamageBonusDone(32)==(-2147483647-1));u.intellectpath=false;u.basePower=0;


 AuraEffect divine{20259,175,9,3,0},blessing{30869,175,12,3,0},guidance{31839,175,12,2,3,1};u.effects={&divine,&blessing,&guidance};assert(u.SpellBaseHealingBonusDone(2)==330);u.effects={&divine,&blessing};assert(u.SpellBaseHealingBonusDone(2)==210);
 u.effects.clear();u.basePower=100;u.baseHealing=50;assert(u.SpellBaseHealingBonusDone(2)==150);u.spiritpath=true;assert(u.SpellBaseHealingBonusDone(2)==250);assert(u.SpellBaseDamageBonusDone(2)==100);u.effects={&divine,&blessing,&guidance};assert(u.SpellBaseHealingBonusDone(2)==580);AscensionFreePick::applies=false;assert(u.SpellBaseHealingBonusDone(2)==480);AscensionFreePick::applies=true;u.spiritpath=false;assert(u.SpellBaseHealingBonusDone(2)==480);
}
'''.replace('@CONTRACT@',contract).replace('@FUNCTIONS@',functions).replace('@TESTS@',''.join(tests))
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS full native damage/healing power functions with all selected DivineIntellect/HolyGuidance/NaturesBlessing ranks and StudentMind capstone, exact DBC stat/school mapping, simultaneous talent contributions and removed contribution. Aura storage/stat acquisition mocked; no percentstat/crit/capstone event claim.')
if __name__=='__main__':main()

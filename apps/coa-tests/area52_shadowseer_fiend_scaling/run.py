
from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3];s=(R/'src/server/scripts/Spells/spell_priest.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=block(s,'class spell_pri_shadowfiend_scaling')
methods='\n'.join(block(s,'void '+name+'(') for name in ['CalculateResistanceAmount','CalculateStatAmount','CalculateAPAmount','CalculateSPAmount','HandleEffectApply'])
code=r"""
#include <algorithm>
#include <cassert>
#include <set>
using int32=int;using uint32=unsigned;using Stats=int;using SpellSchoolMask=int;using AuraEffectHandleModes=int;
constexpr int SPELL_SCHOOL_MASK_NORMAL=1,SPELL_SCHOOL_MASK_SHADOW=32,STAT_STAMINA=2,IMMUNITY_STATE=1,SPELL_BLOCK_TYPE_POSITIVE=1,PLAYER_PET_SPELL_POWER=1,SPELL_AURA_MOD_ATTACK_POWER=99,SPELL_AURA_MOD_ATTACK_POWER_PCT=166,SPELL_AURA_MOD_STAT=29,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137;
template<class T>int CalculatePct(T v,int p){return v*p/100;}
struct Unit{Unit*owner=nullptr;int value=0,display=-1;bool player=true;std::set<int>immunity;Unit*GetOwner(){return owner;}int GetResistance(int){return value;}int GetStat(int){return value;}int SpellBaseDamageBonusDone(int){return value;}bool IsPlayer(){return player;}void SetUInt32Value(int,unsigned n){display=n;}void ApplySpellImmune(int,int,int type,bool apply,int){assert(apply);immunity.insert(type);}};
struct SpellInfo{struct E{int MiscValue=1;}Effects[1];};struct AuraEffect{SpellInfo info;int type=99;SpellInfo const*GetSpellInfo()const{return &info;}int GetEffIndex()const{return 0;}int GetAuraType()const{return type;}};
struct Scaling{Unit*pet;Unit*GetUnitOwner(){return pet;}
@METHODS@
};
int main(){Unit owner,pet;Scaling scaling{&pet};AuraEffect effect;bool recalc=false;
 for(int value:{-100,0,1,99,100,1234}){owner.value=value;pet.owner=&owner;int n=-1;
 for(int school:{1,4,8,16,32,64}){effect.info.Effects[0].MiscValue=school;scaling.CalculateResistanceAmount(&effect,n,recalc);assert(n==std::max(value,0)*(school==1?35:40)/100);}
 for(int stat:{2,3}){effect.info.Effects[0].MiscValue=stat;scaling.CalculateStatAmount(&effect,n,recalc);assert(n==std::max(value,0)*(stat==2?65:30)/100);}
 scaling.CalculateAPAmount(nullptr,n,recalc);assert(n==std::max(value,0)*3);scaling.CalculateSPAmount(nullptr,n,recalc);assert(n==std::max(value,0)*30/100&&owner.display==n);
 owner.player=false;owner.display=-1;scaling.CalculateSPAmount(nullptr,n,recalc);assert(owner.display==-1);owner.player=true;
 }
 pet.owner=nullptr;int n=777;scaling.CalculateAPAmount(nullptr,n,recalc);assert(n==777);scaling.CalculateSPAmount(nullptr,n,recalc);assert(n==777);scaling.CalculateStatAmount(&effect,n,recalc);assert(n==777);scaling.CalculateResistanceAmount(&effect,n,recalc);assert(n==777);
 for(int type:{99,29,22}){pet.immunity.clear();effect.type=type;scaling.HandleEffectApply(&effect,1);assert(pet.immunity.contains(type));assert(pet.immunity.size()==(type==99||type==29?2:1));}
}
""".replace('@METHODS@',methods)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS exact native Shadowfiend scaling callbacks:35percent armor/40resistance,65stamina/30int,300percent shadowSP to AP/30percentSP, nonnegative clamps, owner/player/noowner and positive-buff immunities. Owner stat lookup/field/aura dispatch adapted; base stat generation not represented.')

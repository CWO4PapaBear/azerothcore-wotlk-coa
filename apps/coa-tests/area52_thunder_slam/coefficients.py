from pathlib import Path
import subprocess,tempfile,json,os
R=Path(__file__).resolve().parents[3];s=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=s.index('    if (bonus)\n',s.index('uint32 Unit::SpellDamageBonusDone(',s.index('uint32 Unit::SpellDamageBonusDone(')+1));b=s.index('    if (agilityDamage)\n        *agilityDamage *= DoneTotalMod;',a);native=s[a:b]
rows=[[978826, 978826, 0.15, 0, 0.15, 0], [978992, 978992, 0.15, 0, 0.15, 0], [978993, 978993, 0.15, 0, 0.15, 0], [978994, 978994, 0.15, 0, 0.15, 0], [978995, 978995, 0.15, 0, 0.15, 0], [978996, 978996, 0.15, 0, 0.15, 0], [978997, 978997, 0.15, 0, 0.15, 0], [978998, 978998, 0.15, 0, 0.15, 0], [978840, 978840, 0.13, 0, 0.13, 0], [6343, 6343, 0, 0, 0.12, 0]]
rows += [[979913, 978840, 0.13, 0, 0.13, 0], [979914, 978840, 0.13, 0, 0.13, 0], [979915, 978840, 0.13, 0, 0.13, 0], [979916, 978840, 0.13, 0, 0.13, 0], [979917, 978840, 0.13, 0, 0.13, 0], [979918, 978840, 0.13, 0, 0.13, 0], [979919, 978840, 0.13, 0, 0.13, 0]]
scope=Path(os.environ['STORM_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text())
bonus={int(fields[0]):list(map(float,fields[1:5])) for line in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines() if (fields:=line.split('\t'))}
for row in rows:assert bonus.get(row[0],bonus.get(row[1]))==row[2:]
init='\n'.join('{Info info;info.Id=%d;info.root=%d;info.DmgClass=%d;info.SpellFamilyName=%d;Bonus bonus{%sf,%sf,%sf,%sf};check(info,bonus);}'%(x[0],x[1],records[str(x[0])]['fields'][213],records[str(x[0])]['fields'][208],*(str(float(v)) for v in x[2:])) for x in rows)
code=r"""
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cmath>
#include <initializer_list>
using uint32=unsigned;using int32=int;using WeaponAttackType=int;constexpr int DOT=1,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_NONE=0,RANGED_ATTACK=1,BASE_ATTACK=0,SPELL_AURA_MELEE_ATTACK_POWER_ATTACKER_BONUS=1,SPELL_AURA_RANGED_ATTACK_POWER_ATTACKER_BONUS=2,SPELLMOD_BONUS_MULTIPLIER=3,EFFECT_0=0;
struct Info{unsigned Id=0,root=0;int DmgClass=1,SpellFamilyName=5;bool UseRangedAttackPowerForDamage=false;bool IsRangedWeaponSpell()const{return root==1978||root==42243;}};struct Bonus{float direct_damage,dot_damage,ap_bonus,ap_dot_bonus;};struct AuraEffect{int GetAmount()const{return 0;}};
float ApplyAscensionCoefficientMods(void const*,bool,bool,float value){return value;}
namespace AscensionBattlegroundCombat {float StatTermAttackPower(void const*,void const*,unsigned,int,float value){return value;}}
struct Unit;namespace AscensionFreePick{bool Applies(Unit*);float AgilityAttackPower(Unit*,bool){return 0;}}
struct Manager{unsigned root=0;unsigned GetFirstSpellInChain(unsigned){return root;}}manager;auto sSpellMgr=&manager;
template<class T>void AddPct(T&v,float pct){v+=v*pct/100;}
struct Unit{bool realm=true;float AP=1000,RAP=2000,SP=1000,penalty=1,flatAP=0,flatSP=0,mod=1;Unit*ToPlayer(){return this;}int GetTotalAuraModifier(int){return 0;}float GetTotalAttackPowerValue(int type){return type==RANGED_ATTACK?RAP:AP;}float GetSpellAttackPowerCoefficientFlatBonus(Info const*){return flatAP;}float GetSpellPowerCoefficientFlatBonus(Info const*){return flatSP;}float CalculateLevelPenalty(Info const*){return penalty;}Unit*GetSpellModOwner(){return this;}void ApplySpellMod(unsigned,int,float&v){v*=mod;}bool HasAura(unsigned){return false;}AuraEffect const*GetAuraEffect(unsigned,int){return nullptr;}
unsigned calc(Info const*spellProto,Bonus const*bonus,int damagetype,unsigned stack){Unit*victim=this;float apCoeff=0,coeff=1,ApCoeffMod=1,area52CoefficientScale=1,DoneTotalMod=1;int DoneTotal=0,DoneAdvertisedBenefit=int(SP);float*agilityDamage=nullptr;unsigned pdamage=100;int effIndex=0;
NATIVE
return unsigned(100+DoneTotal);}
};using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
void check(Info info,Bonus const&b){manager.root=info.root;info.UseRangedAttackPowerForDamage=info.root==2974;for(bool area:{false,true})for(float sp:{0.f,1000.f})for(float ap:{0.f,1000.f})for(unsigned stacks:{1u,3u})for(float flat:{0.f,.25f}){Unit u;u.flatSP=flat;u.realm=area;u.SP=sp;u.AP=ap;u.RAP=2*ap;int type=(info.root==1978||info.root==5570)?DOT:0;float coefficient=type?b.dot_damage:b.direct_damage;float apCoeff=type?b.ap_dot_bonus:b.ap_bonus;if(area&&info.root==1978)apCoeff=.06f;if(area&&info.root==42243)apCoeff=.1f;float power=(info.root==1978||info.root==42243||info.root==2974)?u.RAP:u.AP;unsigned expected=100+int(sp*(coefficient+flat)*stacks)+int(apCoeff*stacks*power);if(u.calc(&info,&b,type,stacks)!=expected){std::fprintf(stderr,"id%u root%u area%d sp%g ap%g stacks%u actual%u expected%u\n",info.Id,info.root,area,sp,ap,stacks,u.calc(&info,&b,type,stacks),expected);assert(false);}}}
int main(){INIT}
"""
code=code.replace('struct Unit{','using Player=Unit;\nstruct Unit{').replace('};using Player=Unit;','};').replace('NATIVE',native).replace('INIT',init)
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.cpp';exe=Path(d)/'test';p.write_text(code);subprocess.run(['c++','-std=c++17',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
print('PASS exact native SpellDamageBonusDone coefficient block: all Thunder Slam ranks and Lightning Blade separate AP/SP, zero/nonzero stats, additive +0.25 coefficient including zero base, stack and other-realm controls. Native mask acquisition separately qualified.')

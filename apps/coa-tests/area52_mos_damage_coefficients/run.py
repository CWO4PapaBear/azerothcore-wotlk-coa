from pathlib import Path
import subprocess,tempfile,json
R=Path(__file__).resolve().parents[3];s=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=s.index('    float apCoeff = 0.0f;\n',s.index('uint32 Unit::SpellDamageBonusDone(',s.index('uint32 Unit::SpellDamageBonusDone(')+1));b=s.index('    if (agilityDamage)\n        *agilityDamage *= DoneTotalMod;',a);native=s[a:b]
rows=json.loads(Path(__file__).with_name('bonus.json').read_text())
init='\n'.join('{Info info;info.Id=%d;info.root=%d;Bonus bonus{%sf,%sf,%sf,%sf};check(info,bonus);}'%(x[0],x[1],*(str(float(v)) for v in x[2:])) for x in rows)
code=r"""
#include <algorithm>
#include <cassert>
#include <cmath>
#include <initializer_list>
using uint32=unsigned;using int32=int;using WeaponAttackType=int;constexpr int DOT=1,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_NONE=0,RANGED_ATTACK=1,BASE_ATTACK=0,SPELL_AURA_MELEE_ATTACK_POWER_ATTACKER_BONUS=1,SPELL_AURA_RANGED_ATTACK_POWER_ATTACKER_BONUS=2,SPELLMOD_BONUS_MULTIPLIER=3,EFFECT_0=0;
struct Info{unsigned Id=0,root=0;int DmgClass=1,SpellFamilyName=5;bool UseRangedAttackPowerForDamage=false;bool IsRangedWeaponSpell()const{return false;}};struct Bonus{float direct_damage,dot_damage,ap_bonus,ap_dot_bonus;};struct AuraEffect{int GetAmount()const{return 0;}};
// No coefficient auras or battleground adjustment in these fixtures.
float ApplyAscensionCoefficientMods(void const*, bool, bool, float value) { return value; }
namespace AscensionBattlegroundCombat {
    float StatTermAttackPower(void const*, void const*, unsigned, int, float value) { return value; }
}
struct Unit;namespace AscensionFreePick{bool Applies(Unit*);float AgilityAttackPower(Unit*,bool){return 0;}}
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id;}}manager;auto sSpellMgr=&manager;
template<class T>void AddPct(T&v,float pct){v+=v*pct/100;}
struct Unit{bool realm=true;float AP=1000,SP=1000,penalty=1,flatAP=0,flatSP=0,mod=1;Unit*ToPlayer(){return this;}int GetTotalAuraModifier(int){return 0;}float GetTotalAttackPowerValue(int){return AP;}float GetSpellAttackPowerCoefficientFlatBonus(Info const*){return flatAP;}float GetSpellPowerCoefficientFlatBonus(Info const*){return flatSP;}float CalculateLevelPenalty(Info const*){return penalty;}Unit*GetSpellModOwner(){return this;}void ApplySpellMod(unsigned,int,float&v){v*=mod;}bool HasAura(unsigned){return false;}AuraEffect const*GetAuraEffect(unsigned,int){return nullptr;}
unsigned calc(Info const*spellProto,Bonus const*bonus,int damagetype,unsigned stack){Unit*victim=this;float coeff=1,ApCoeffMod=1,area52CoefficientScale=1,DoneTotalMod=1;int DoneTotal=0,DoneAdvertisedBenefit=int(SP);float*agilityDamage=nullptr;unsigned pdamage=100;int effIndex=0;
NATIVE
return unsigned(100+DoneTotal);}
};using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
void check(Info const&info,Bonus const&b){for(float sp:{0.f,1000.f})for(float ap:{0.f,1000.f})for(float penalty:{0.5f,1.f})for(float mod:{1.f,1.5f})for(unsigned stacks:{1u,3u}){Unit u;u.SP=sp;u.AP=ap;u.penalty=penalty;u.mod=mod;int type=info.root==172?DOT:0;float coefficient=(type?b.dot_damage:b.direct_damage)*mod;assert(b.ap_bonus==0&&b.ap_dot_bonus==0);unsigned expected=100+int(sp*coefficient*penalty*stacks);assert(u.calc(&info,&b,type,stacks)==expected);u.flatAP=.15f;expected+=type?0:int(.15f*ap*stacks);assert(u.calc(&info,&b,type,stacks)==expected);}}
int main(){INIT}
"""
code=code.replace('struct Unit{','using Player=Unit;\nstruct Unit{').replace('};using Player=Unit;','};').replace('NATIVE',native).replace('INIT',init)
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.cpp';exe=Path(d)/'test';p.write_text(code);subprocess.run(['c++','-std=c++17',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
print('PASS actual Unit::SpellDamageBonusDone direct/DOT coefficient block for all13 Shadow Bolt and10 Corruption SQL rows: baseline AP0, SP coefficient, stack, level factor and spellmod, direct AP-flat only. Level penalty and stat acquisition are parameter adapters; dispatch/timing/crit covered separately.')

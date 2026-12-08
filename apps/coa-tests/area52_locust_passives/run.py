from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();names=['HandleModStealthLevel','HandleModHitChance','HandleModSpellHitChance','HandleAscensionModHitChanceAll','HandleAuraModWeaponCritPercent','HandleAuraModAttackPowerPercent','HandleAuraModRangedAttackPowerPercent'];functions='\n'.join(block(s,'void AuraEffect::'+n+'(') for n in names)
code=r"""#include <cassert>
#include <map>
using uint8=unsigned char;using StealthType=int;
constexpr unsigned AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,UNIT_MOD_ATTACK_POWER=1,UNIT_MOD_ATTACK_POWER_RANGED=2,TOTAL_PCT=0,SPELL_AURA_MOD_ATTACK_POWER_PCT=166,SPELL_AURA_MOD_RANGED_ATTACK_POWER_PCT=167,CLASSMASK_WAND_USERS=1;
struct Unit;using Player=Unit;struct GUID{bool IsPlayer(){return false;}};struct Stealth{int value=0;void AddValue(int,int n){value+=n;}};
struct Unit{bool player=true;unsigned mask=0,melee=0,ranged=0,spell=0,crit=0,visibility=0;float m_modMeleeHitChance=0,m_modRangedHitChance=0,m_modSpellHitChance=0;float multiplier=1;std::map<unsigned,float>stats;Stealth m_stealth;bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}GUID GetOwnerGUID(){return {};}void UpdateObjectVisibility(bool){++visibility;}void UpdateMeleeHitChances(){++melee;}void UpdateRangedHitChances(){++ranged;}void UpdateSpellHitChances(){++spell;}void UpdateAllWeaponDependentCritAuras(){++crit;}unsigned getClassMask(){return mask;}float GetTotalAuraMultiplier(unsigned){return multiplier;}void SetStatPctModifier(unsigned id,unsigned,float v){stats[id]=v;}};
struct AuraApplication{Unit*unit;Unit*GetTarget()const{return unit;}};
struct AuraEffect{int amount=0,misc=0;int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}@DECL@};
@FUNCTIONS@
int main(){for(int amount:{7,14,20}){Unit u;AuraApplication a{&u};AuraEffect e{amount};e.HandleModStealthLevel(&a,0,true);assert(u.m_stealth.value==0);e.HandleModStealthLevel(&a,1,true);assert(u.m_stealth.value==amount);e.HandleModStealthLevel(&a,1,false);assert(u.m_stealth.value==0&&u.visibility==2);}for(int amount:{1,2,3}){Unit u;AuraApplication a{&u};AuraEffect e{amount};e.HandleAscensionModHitChanceAll(&a,1,true);e.HandleAscensionModHitChanceAll(&a,1,false);assert(u.melee==2&&u.ranged==2&&u.spell==2);u.player=false;e.HandleAscensionModHitChanceAll(&a,1,true);assert(u.m_modMeleeHitChance==amount&&u.m_modRangedHitChance==amount&&u.m_modSpellHitChance==amount);e.HandleAscensionModHitChanceAll(&a,1,false);assert(!u.m_modMeleeHitChance&&!u.m_modRangedHitChance&&!u.m_modSpellHitChance);}for(int amount:{1,2,3,4,5,6}){Unit u;AuraApplication a{&u};AuraEffect e{amount};u.multiplier=1+amount/100.f;e.HandleAuraModAttackPowerPercent(&a,1,true);e.HandleAuraModRangedAttackPowerPercent(&a,1,true);assert(u.stats[1]==u.multiplier&&u.stats[2]==u.multiplier);u.multiplier=1;e.HandleAuraModAttackPowerPercent(&a,1,false);e.HandleAuraModRangedAttackPowerPercent(&a,1,false);assert(u.stats[1]==1&&u.stats[2]==1);u.mask=1;u.multiplier=2;e.HandleAuraModRangedAttackPowerPercent(&a,1,true);assert(u.stats[2]==1);}for(int amount:{2,4,6}){Unit u;AuraApplication a{&u};AuraEffect e{amount};e.HandleAuraModWeaponCritPercent(&a,0,true);assert(!u.crit);e.HandleAuraModWeaponCritPercent(&a,1,true);e.HandleAuraModWeaponCritPercent(&a,1,false);assert(u.crit==2);u.player=false;e.HandleAuraModWeaponCritPercent(&a,1,true);assert(u.crit==2);}}
""".replace('@DECL@',''.join('void '+n+'(AuraApplication const*,uint8,bool)const;' for n in names)).replace('@FUNCTIONS@',functions)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS production MasterDeception7/14/20 stealthapply/remove; FocusedAim1/2/3 melee+ranged+spell refresh/nonplayeramount; AP/RAP callbacksmodes/wandguard/removal; MasterMarksman2/4/6 weaponcritrefresh. Aggregation, equippedweapon predicates and area-aura targeting separately traced.')

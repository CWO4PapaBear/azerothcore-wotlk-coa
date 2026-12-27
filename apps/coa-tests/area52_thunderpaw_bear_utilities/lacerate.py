from pathlib import Path
import json,csv,subprocess,tempfile
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent;records=json.loads((here/'records.json').read_text());ranks=[v for v in records.values() if v['name']=='Lacerate'];assert len(ranks)==10
s=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();s=s[s.index('uint32 Unit::SpellDamageBonusDone(Unit* victim, SpellInfo const* spellProto, uint32 pdamage, DamageEffectType damagetype, uint8 effIndex, float TotalMod, uint32 stack, float* agilityDamage)'):]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
part='float apCoeff=0;'+block(s,'    if (bonus)')+block(s,'    if (apCoeff > 0)');a=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();assert 'amount *= GetBase()->GetStackAmount();' in a and 'GetEffIndex(), GetPctMods(), 1, track ? &m_area52PeriodicAgilityDamage : nullptr)' in a
bonus_rows=[line.split('\t')for line in (here/'lacerate-bonus.tsv').read_text().splitlines() if line.split('\t')[0] in ['33745','48567','48568']];assert len(bonus_rows)==3 and all(list(map(float,r[1:5]))==[0,0,0,.01]for r in bonus_rows)
getter=block((root/'src/server/game/Spells/SpellMgr.cpp').read_text(),'SpellBonusEntry const* SpellMgr::GetSpellBonusData(').replace('SpellMgr::','Manager::')
cases=''
for v in ranks:
 r=v['fields'];cases+='Run('+str(r[0])+','+str(r[80]+1)+','+str(r[81]+1)+');'
code=r'''
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <map>
using uint32=unsigned;using int32=int;using WeaponAttackType=unsigned;constexpr unsigned DOT=1,BASE_ATTACK=0,RANGED_ATTACK=2,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_AURA_MELEE_ATTACK_POWER_ATTACKER_BONUS=1,SPELL_AURA_RANGED_ATTACK_POWER_ATTACKER_BONUS=2;
struct SpellInfo{unsigned Id=33745,DmgClass=2;bool UseRangedAttackPowerForDamage=false;bool IsRangedWeaponSpell()const{return false;}};
struct SpellBonusEntry{float direct_damage=0,dot_damage=0,ap_bonus=0,ap_dot_bonus=.01f;};
namespace AscensionFreePick{bool Enabled(){return true;}}using SpellBonusMap=std::map<unsigned,SpellBonusEntry>;struct Manager{SpellBonusMap mSpellBonusMap{};unsigned GetFirstSpellInChain(unsigned)const{return 33745;}SpellBonusEntry const*GetSpellBonusData(unsigned)const;}manager;auto*sSpellMgr=&manager;
@GETTER@
namespace AscensionBattlegroundCombat{float StatTermAttackPower(void const*,void const*,unsigned,unsigned,float v){return v;}}
struct Unit;namespace AscensionFreePick{bool Applies(Unit*);float AgilityAttackPower(Unit*,bool){return 0;}}
struct Unit{bool area=true;float ap=0;int victimBonus=0;Unit*ToPlayer(){return this;}int GetTotalAuraModifier(unsigned){return victimBonus;}float GetTotalAttackPowerValue(unsigned type){assert(type==BASE_ATTACK);return ap;}float GetSpellAttackPowerCoefficientFlatBonus(SpellInfo const*){return 0;}int Snapshot(Unit*victim,SpellInfo const*spellProto,int base,unsigned damagetype,unsigned stack){auto*bonus=sSpellMgr->GetSpellBonusData(spellProto->Id);assert(bonus);float coeff=0,ApCoeffMod=1,area52CoefficientScale=1;unsigned effIndex=0;float*agilityDamage=nullptr;int DoneTotal=0;@PART@ assert(coeff==0);return base+DoneTotal;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
void Run(unsigned id,int periodicBase,int directBase){Unit caster,victim;SpellInfo info;info.Id=id;for(bool area:{false,true})for(float ap:{0.f,100.f,1234.f,10000.f})for(int bonus:{0,50})for(unsigned stacks:{1u,2u,5u,7u}){caster.area=area;caster.ap=ap;victim.victimBonus=bonus;int amount=caster.Snapshot(&victim,&info,periodicBase,DOT,1);amount*=stacks;assert(amount==(periodicBase+int(.01f*(ap+bonus)))*int(stacks));assert(caster.Snapshot(&victim,&info,directBase,0,1)==directBase);}}
int main(){@BONUS_ROWS@ @CASES@}
'''.replace('@PART@',part).replace('@CASES@',cases).replace('@GETTER@',getter).replace('@BONUS_ROWS@',''.join('manager.mSpellBonusMap['+r[0]+']={'+','.join(str(float(v))+'f'for v in r[1:5])+'};'for r in bonus_rows))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Unit::SpellDamageBonusDone AP coefficient branch bound to effective Lacerate SQL0.01periodic/0direct andall10actualrankbaseamounts: snapshotone beforestack1/2/5/7, AP/victimbonus/rounding/realm; no duplicateAP duringUNIT_AURA tick sourceproof. Nativewholefunction SP/aura totals, final damage taken/crit/proc/threat delivery andcastresource remain explicit boundaries; Relentless nativeconsumer covers timing/max7 separately.')

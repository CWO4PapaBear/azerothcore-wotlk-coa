
from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();start=unit.index('    SpellBonusEntry consecratedGroundBonus{};');end=unit.index('    if (bonus)',start);a=unit.index('    if (apCoeff > 0)',end)
ap=unit[end:a]+block(unit,'    if (apCoeff > 0)')
sp=unit[unit.index('        float contribution = DoneAdvertisedBenefit * coeff * factorMod;',a):unit.index('        DoneTotal += int32(contribution);',a)+len('        DoneTotal += int32(contribution);')]
a=unit.index('    if (AscensionFreePick::Applies(ToPlayer()) && spellProto->GetFirstRankSpell()->Id == 6343)');b=unit.index('\n\n',a);twohand=unit[a:b]
effects=block((root/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectSchoolDMG(')
a=effects.index('case SPELLFAMILY_WARRIOR:');b=effects.index('case SPELLFAMILY_WARLOCK:',a);warrior=effects[a:b]
hero=(root/'src/server/coa/AscensionHeroWarrior.cpp').read_text();contracts=block(hero,'void ApplyAscensionHeroWarriorContracts(')
lookup=block((root/'src/server/game/Spells/SpellMgr.cpp').read_text(),'SpellBonusEntry const* SpellMgr::GetSpellBonusData(').replace('SpellMgr::','Manager::')
power=block(unit,'int32 Unit::SpellBaseDamageBonusDone(')
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
names=set(re.findall(r'\b(?:SPELL_AURA|SPELL_EFFECT|SPELLFAMILY|INVTYPE)_[A-Z0-9_]+',power+contracts+warrior+twohand+ap+sp))
constants=[]
for name in sorted(names):
 match=re.search(r'\b'+name+r'\s*=\s*(\d+)',defs)
 if not match:
  item=(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text();match=re.search(r'\b'+name+r'\s*=\s*(\d+)',item)
 assert match,name
 constants.append('constexpr uint32 '+name+'='+match[1]+';')
code=r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <limits>
#include <map>
#include <string>
#include <type_traits>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;using int32=std::int32_t;using int64=std::int64_t;using WeaponAttackType=int;using SpellSchoolMask=uint32;using Stats=int;
constexpr int DOT=1,SPELL_DIRECT_DAMAGE=2,EFFECT_0=0,BASE_ATTACK=0,RANGED_ATTACK=2,SPELL_DAMAGE_CLASS_MELEE=2;
constexpr uint32 SPELL_SCHOOL_MASK_NATURE=8,SPELL_SCHOOL_MASK_FIRE=4;
@CONSTANTS@
struct SpellInfo;
struct AuraEffect{int GetAmount()const{return 0;}int GetMiscValue()const{return 0;}int GetMiscValueB()const{return 0;}SpellInfo const*GetSpellInfo()const{return nullptr;}};
struct Effect{uint32 Effect=0,ApplyAuraName=0;int32 BasePoints=0;};
struct SpellInfo{uint32 Id=0,SpellFamilyName=4,category=0,school=1,BaseLevel=0;int DmgClass=3,EquippedItemClass=-1;uint32 EquippedItemInventoryTypeMask=0;std::array<uint32,3>SpellFamilyFlags{};std::array<Effect,3>Effects{};SpellInfo const*first=nullptr;bool UseRangedAttackPowerForDamage=false;bool IsRangedWeaponSpell()const{return false;}SpellInfo const*GetFirstRankSpell()const{return first?first:this;}uint32 GetCategory()const{return category;}uint32 GetSchoolMask()const{return school;}};
struct SpellBonusEntry{float direct_damage=0,dot_damage=0,ap_bonus=0,ap_dot_bonus=0;};
struct Manager{using SpellBonusMap=std::map<uint32,SpellBonusEntry>;SpellBonusMap mSpellBonusMap;std::map<uint32,uint32>roots;uint32 GetFirstSpellInChain(uint32 id)const{auto i=roots.find(id);return i==roots.end()?id:i->second;}SpellBonusEntry const*GetSpellBonusData(uint32)const;}manager,*sSpellMgr=&manager;
struct Unit;namespace AscensionFreePick{bool Applies(Unit const*);bool Enabled(){return true;}float AgilityAttackPower(Unit const*,bool){return 0;}}
namespace AscensionBattlegroundCombat{float StatTermAttackPower(void const*,void const*,unsigned,int,float value){return value;}}
float ApplyAscensionCoefficientMods(void const*,bool,bool,float value){return value;}float GetSpellAttackPowerCoefficientFlatBonus(SpellInfo const*){return 0;}
void AddPct(float& value,int pct){value*=1+pct/100.f;}
float CalculatePct(float value,int pct){return value*pct/100.f;}void ApplyPct(int32& value,float pct){value=int32(value*pct/100.f);}
struct ItemTemplate{uint32 InventoryType=17;};struct Item{ItemTemplate info;ItemTemplate const*GetTemplate()const{return &info;}};
struct Unit{
 using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList empty;bool area=true,player=true,hasMain=true;float ap=0,sp=0;Item weapon;
 Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}uint32 GetLevel()const{return 80;}
 int GetTotalAuraModifier(int)const{return 0;}template<class F>int GetTotalAuraModifier(int,F const&)const{return 0;}
 AuraEffectList const&GetAuraEffectsByType(int)const{return empty;}int GetTotalAuraModifierByMiscMask(int,uint32)const{return 0;}
 float GetTotalAttackPowerValue(int)const{return ap;}bool HasAura(uint32)const{return false;}bool HasAuraOrTwin(uint32)const{return false;}AuraEffect const*GetAuraEffect(uint32,int)const{return nullptr;}
 int GetBaseSpellPowerBonus()const{return int(sp);}int GetBaseSpellDamageBonus()const{return 0;}int GetStat(Stats)const{return 0;}
 uint32 GetShieldBlockValue(uint32 low,uint32)const{return low;}float ApplyEffectModifiers(SpellInfo const*,int,float value)const{return value;}int32 CalculateSpellDamage(Unit*,SpellInfo const*,int)const{return 0;}
 Item*GetWeaponForAttack(int,bool){return hasMain?&weapon:nullptr;}
 int32 SpellBaseDamageBonusDone(SpellSchoolMask);
 int Damage(SpellInfo const*spellProto,int pdamage,int damagetype=SPELL_DIRECT_DAMAGE){uint8 effIndex=0;SpellBonusEntry const*bonus=sSpellMgr->GetSpellBonusData(spellProto->Id);float coeff=0,apCoeff=0,ApCoeffMod=1,area52CoefficientScale=1;int DoneTotal=0;uint32 stack=1;float*agilityDamage=nullptr;Unit*victim=this;float DoneTotalMod=1;
 @TWOHAND@
 @AP@
 float DoneAdvertisedBenefit=SpellBaseDamageBonusDone(spellProto->GetSchoolMask()),factorMod=1;
 @SP@
 float tmpDamage=(float(pdamage)+DoneTotal)*DoneTotalMod;return uint32(std::max(tmpDamage,0.0f));
 }
};
namespace AscensionFreePick{bool Applies(Unit const* p){return p&&p->area;}}
@POWER@
@LOOKUP@
constexpr int32 VICTORY_RUSH_STOCK_PERCENT=45;constexpr uint32 VICTORY_RUSH=34428;
@CONTRACTS@
struct Config{bool area=true;template<class T>T GetOption(std::string const& key,T){if constexpr(std::is_same_v<T,bool>){assert(key=="CoA.Enable");return area;}else if constexpr(std::is_same_v<T,uint32>){assert(key=="CoA.GameModeMask");return 0;}else{return key=="CoA.ClassModel"?(area?"hero":"coa"):"live";}}}config,*sConfigMgr=&config;
struct SchoolSpell{Unit*m_caster;SpellInfo const*m_spellInfo;int Preprocess(int damage){Unit*unitTarget=m_caster;int effIndex=0;bool trackAgility=false;Unit*agilityPlayer=m_caster;float agilityDamage=0;switch(m_spellInfo->SpellFamilyName){@WARRIOR@ default:break;}return damage;}};
int main(){
 @BONUSES@
 @ROOTS@
 @RECORDS@
}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@TWOHAND@',twohand).replace('@AP@',ap).replace('@SP@',sp).replace('@POWER@',power).replace('@LOOKUP@',lookup).replace('@CONTRACTS@',contracts).replace('@WARRIOR@',warrior)
bonuses=[]
for line in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines():
 row=line.split('\t');bonuses.append('manager.mSpellBonusMap['+row[0]+']={'+','.join(str(float(v))+'f' for v in row[1:5])+'};')
rank_rows=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text());roots='\n'.join(f'manager.roots[{id}]={first};' for first,id,rank in rank_rows)
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id in [6343,8198,8204,8205,11580,11581,25264,47501,47502,34428]:
 r=records[str(id)]['fields'];assert r[77]==0 and r[74]==1
 setup=f'{{SpellInfo info;info.Id={id};info.SpellFamilyName={r[208]};info.DmgClass={r[213]};info.school={r[225]};info.SpellFamilyFlags={{{r[209]},{r[210]},{r[211]}}};info.Effects[0].BasePoints={r[80]};ApplyAscensionHeroWarriorContracts(&info);SpellInfo first=info;first.Id=manager.roots[{id}];info.first=&first;'
 if id!=34428:
  setup+=f'assert(info.Effects[0].BasePoints+1=={r[80]+1});'
  setup+=r'for(bool realm:{false,true})for(bool twohand:{false,true})for(float ap:{0.f,1.f,1000.f,5000.f})for(float sp:{0.f,1000.f,5000.f}){Unit caster;caster.area=realm;caster.ap=ap;caster.sp=sp;caster.weapon.info.InventoryType=twohand?17:13;config.area=realm;SchoolSpell school{&caster,&info};int base=info.Effects[0].BasePoints+1;assert(school.Preprocess(base)==base);auto* bonus=manager.GetSpellBonusData(info.Id);assert(bonus&&bonus->direct_damage==0&&std::abs(bonus->ap_bonus-.12f)<.000001f);int expected=int((base+int(ap*12/100.f))*(realm&&twohand?1.6f:1.f));assert(caster.Damage(&info,school.Preprocess(base))==expected);}'
 else:
  setup+=r'assert(info.Effects[0].BasePoints==44);for(float ap:{0.f,1.f,1000.f,5000.f})for(float sp:{0.f,1000.f,5000.f}){Unit caster;caster.ap=ap;caster.sp=sp;config.area=true;SchoolSpell school{&caster,&info};assert(school.Preprocess(45)==0);assert(caster.SpellBaseDamageBonusDone(1)==int(sp));auto* bonus=manager.GetSpellBonusData(info.Id);assert(bonus&&std::abs(bonus->ap_bonus-.45f)<.000001f&&std::abs(bonus->direct_damage-.45f)<.000001f);assert(caster.Damage(&info,school.Preprocess(45))==int(ap*45/100.f)+int(sp*45/100.f));config.area=false;caster.area=false;assert(school.Preprocess(45)==int(45*ap/100.f));}'
 cases.append(setup+'}')
code=code.replace('@BONUSES@','\n'.join(bonuses)).replace('@ROOTS@',roots).replace('@RECORDS@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS connected native HeroWarrior contracts/Warrior school preprocessor/SpellMgr rank coefficient fallback/physical-school genericSP/Unit AP-SP contribution and ThunderClap mainhand2H bonus:9TClapranks base+12%AP times1.6with2H,A52only; VictoryRush45%AP+45%SP exactlyonce and originalotherrealmAPpreprocess retained. Neutral aura/stat/coefficient/spellmod/BG services explicit; pre-mitigation values, finaltargetarmor/crit/threat/log transport separate.')

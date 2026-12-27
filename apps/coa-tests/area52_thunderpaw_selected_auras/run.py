from pathlib import Path
import json,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
def block(s,marker):
 a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
exclusive=block(info,'bool SpellInfo::IsAuraExclusiveBySpecificWith(')
specific=block(info,'SpellSpecificType SpellInfo::LoadSpellSpecific() const');a=specific.index('case SPELLFAMILY_MAGE:');b=specific.index('case SPELLFAMILY_WARLOCK:',a);mage=specific[a:b]
symbols=sorted(set(re.findall(r'SPELL_SPECIFIC_\w+',exclusive+mage)))
rows=json.loads(Path(__file__).with_name('mage-armor-records.json').read_text());r=rows['6117']['record'];amount=r[80]-(2**32 if r[80]>=2**31 else 0)+1;assert r[95]==87 and r[110]==126
cases=[]
for key,row in rows.items():
 r=row['record'];expected='SPELL_SPECIFIC_MAGE_ARMOR' if int(key) in [6117,168,30482] else ('SPELL_SPECIFIC_MAGE_POLYMORPH' if int(key)==118 else 'SPELL_SPECIFIC_MAGE_ARCANE_BRILLANCE')
 cases.append(f'{{SpellInfo i;i.SpellFamilyName={r[208]};i.SpellFamilyFlags[0]={r[209]}u;i.Effects[0].ApplyAuraName={r[95]};assert(i.GetSpellSpecific()=={expected});assert(i.IsAuraExclusiveBySpecificWith(&armor)==({expected}==SPELL_SPECIFIC_MAGE_ARMOR));}}')
import os
scope=Path(os.environ['STORM_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text())
threat=block((root/'src/server/game/Combat/ThreatManager.cpp').read_text(),'void ThreatManager::UpdateMySpellSchoolModifiers(')
misc=block(unit,'float Unit::GetTotalAuraMultiplierByMiscMask(')
code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <array>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using AuraType=int;using SpellGroup=int;using SpellSpecificType=int;
enum {@ENUMS@};
constexpr int SPELLFAMILY_MAGE=3,SPELL_AURA_MOD_CONFUSE=5,SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN=87,EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,DISPEL_ENRAGE=9,SPELL_AURA_MOD_THREAT=10,MAX_SPELL_SCHOOL=7;
struct SpellInfo{uint32 Dispel=0,SpellFamilyName=3,SpellFamilyFlags[3]{},school=64;struct Effect{int ApplyAuraName=0;}Effects[3];uint32 GetSchoolMask()const{return school;}SpellSpecificType GetSpellSpecific()const{switch(SpellFamilyName){@MAGE@ default:break;}return -1;}bool IsAuraExclusiveBySpecificWith(SpellInfo const*)const;};
int TrackedResourceType(SpellInfo const*){return 0;}
struct AuraEffect{int amount=@AMOUNT@,misc=126;uint32 id=6117;uint32 GetId()const{return id;}int GetMiscValue()const{return misc;}int GetMiscValueB()const{return 0;}int GetEffIndex()const{return 0;}int GetAmount()const{return amount;}SpellInfo const* GetSpellInfo()const{static SpellInfo i;return &i;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;AuraEffectList const& GetAuraEffectsByType(int)const{return auras;}bool HasAura(int)const{return false;}Unit const* ToPlayer()const{return this;}Unit const* GetCharmerOrOwner()const{return nullptr;}bool IsCharmedOwnedByPlayerOrPlayer()const{return true;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;bool IsPlayer()const{return true;}float GetTotalAuraMultiplierByMiscMask(AuraType,uint32)const;float Taken(Unit const* caster,SpellInfo const* spellProto)const;};
namespace AscensionFreePick{bool Applies(Unit const*){return true;}}
namespace Area52Bulwark{bool InsightEffect(int,bool){return false;}}
bool IsAscensionPvpTuningAura(uint32){return false;}
int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
struct Manager{bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,int,uint32,int,std::map<int,int>&){return false;}}manager;Manager* sSpellMgr=&manager;
template<class T>void AddPct(T& v,int n){v+=v*n/100.f;}
namespace Area52WrathPetEffects {bool IsOwnedArea52Pet(Unit const*){return false;}}
@METHODS@

@MISC@
namespace Ascension {bool IsTankStanceAura(uint32){return false;}}
struct ThreatManager {
    Unit* _owner;
    std::array<float,7> _singleSchoolModifiers{};
    std::map<uint32,float> _multiSchoolModifiers;
    bool _inTankStance=false;
    void UpdateMySpellSchoolModifiers();
};
@THREAT@
float Unit::Taken(Unit const* caster,SpellInfo const* spellProto)const{return GetTotalAuraMultiplier(SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN,@PREDICATE@);}

int main(){
 Unit u;SpellInfo info;
 for(auto spec:std::vector<std::array<int,3>>{{18551,126,-1},{18552,126,-2},{18553,126,-3},{57873,1,-2},{57876,1,-4},{57877,1,-6}}){AuraEffect effect;effect.id=spec[0];effect.misc=spec[1];effect.amount=spec[2];u.auras={&effect};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,127u}){info.school=school;assert(std::abs(u.Taken(&u,&info)-((school&effect.misc)?1+effect.amount/100.f:1))<.00001f);u.auras.clear();assert(u.Taken(&u,&info)==1);u.auras={&effect};}}
 AuraEffect mental,protector;mental.id=18553;mental.misc=126;mental.amount=-3;protector.id=57877;protector.misc=1;protector.amount=-6;u.auras={&mental,&protector};info.school=1;assert(std::abs(u.Taken(&u,&info)-.94f)<.00001f);info.school=8;assert(std::abs(u.Taken(&u,&info)-.97f)<.00001f);
}

'''.replace('@THREAT@',threat).replace('@MISC@',misc).replace('@ENUMS@',','.join(symbols)).replace('@MAGE@',mage).replace('@AMOUNT@',str(amount)).replace('@METHODS@',exclusive+'\n'+block(unit,'static bool IsAscensionTuningDamageTakenSource(')+'\n'+block(unit,'float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function<bool(AuraEffect const*)> const& predicate) const')).replace('@PREDICATE@',block(unit,'[this, caster, spellProto](AuraEffect const* effect)')).replace('@CASES@',''.join(cases))

predicate=block(unit,'[spellProto, this, damagetype](AuraEffect const* aurEff)')
code=code.replace('struct SpellInfo{','struct Unit;struct AuraEffect;\nstruct SpellInfo{bool allowed=true,attribute=false;int EquippedItemClass=-1,EquippedItemSubClassMask=0,DmgClass=1;bool HasAttribute(int)const{return attribute;}bool ValidateAttribute6SpellDamageMods(Unit const*,AuraEffect const*,bool)const{return allowed;}')
code=code.replace('struct AuraEffect{','struct AuraEffect{SpellInfo const* info=nullptr;').replace('static SpellInfo i;return &i;','static SpellInfo i;return info?info:&i;')
code=code.replace('struct Unit{','struct Unit{bool itemFit=true;bool HasItemFitToSpellRequirements(SpellInfo const*)const{return itemFit;}float Done(SpellInfo const*,int)const;')
code=code.replace('using uint8=', 'constexpr int DOT=1,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,SPELL_SCHOOL_MASK_NORMAL=1,SPELL_ATTR5_AURA_AFFECTS_NOT_JUST_REQ_EQUIPPED_ITEM=1;\nusing uint8=')
pos=code.index('int main()')
code=code[:pos]+'float Unit::Done(SpellInfo const* spellProto,int damagetype)const{return GetTotalAuraMultiplier(SPELL_AURA_MOD_DAMAGE_PERCENT_DONE,'+predicate+');}\n'+code[pos:]

tests=''
for id,expected in [(830822,10),(840822,5),(816913,8)]:
 r=records[str(id)]['fields'];assert r[71]==6 and r[95]==79 and r[110]==126 and r[80]+r[74]==expected
 tests+=r"""{Unit owner;SpellInfo spell;AuraEffect buff;buff.id=@ID@;buff.misc=126;buff.amount=@AMOUNT@;for(int kind:{0,DOT})for(unsigned school=1;school<128;++school){spell.school=school;owner.auras={&buff};assert(std::abs(owner.Done(&spell,kind)-((school&126)?1+@AMOUNT@/100.f:1))<.00001f);spell.allowed=false;assert(owner.Done(&spell,kind)==1);spell.allowed=true;owner.auras.clear();assert(owner.Done(&spell,kind)==1);}}""".replace('@ID@',str(id)).replace('@AMOUNT@',str(expected))
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

rules=(root/'src/server/coa/Area52BulwarkRules.h').read_text()
insight=block(rules,'inline bool InsightEffect(')
code=code.replace('bool InsightEffect(int,bool){return false;}',insight)
code=code.replace('struct Unit{bool itemFit=', 'struct Unit{bool controlled=true;bool itemFit=')
code=code.replace('bool IsCharmedOwnedByPlayerOrPlayer()const{return true;}', 'bool IsCharmedOwnedByPlayerOrPlayer()const{return controlled;}')
code=code.replace('struct AuraEffect{SpellInfo const* info=', 'struct AuraEffect{int effectIndex=0;SpellInfo const* info=')
code=code.replace('int GetEffIndex()const{return 0;}', 'int GetEffIndex()const{return effectIndex;}')
tests=r"""{Unit target,attacker;SpellInfo spell;spell.school=127;AuraEffect base,playerTuning;base.id=playerTuning.id=86379;base.misc=playerTuning.misc=127;base.effectIndex=0;playerTuning.effectIndex=2;for(bool pvp:{false,true})for(int stacks=1;stacks<=5;++stacks){attacker.controlled=pvp;base.amount=-5*stacks;playerTuning.amount=-3*stacks;target.auras={&base,&playerTuning};assert(std::abs(target.Taken(&attacker,&spell)-(1-(pvp?3:5)*stacks/100.f))<.00001f);target.auras.clear();assert(target.Taken(&attacker,&spell)==1);}}"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native taken/done multipliers and exact aura eligibility: Mental Strength3ranks, Protector of the Pack3ranks, Mental Quickness10/5 and Vengeance8; allschools/direct+periodic, combined, removal and validateattribute rejection. Aura active-form gating, armor/stat and crit-rating effects remain separate gates; no stale Elemental Precision behavior included.')

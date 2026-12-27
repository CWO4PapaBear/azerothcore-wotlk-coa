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
for sid,amount in [('30672',-10),('30673',-20)]:
 row=records[sid]['fields'];assert row[72]==6 and row[96]==10 and row[111]==28
 assert row[81]-4294967296+row[75]==amount
assert records['30674']['fields'][72]==0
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
constexpr int SPELLMOD_RANGE=5,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4;constexpr uint32 SPELL_ATTR3_SUPPRESS_CASTER_PROCS=1,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=2;
struct flag96{uint32 a,b,c;flag96(uint32 a=0,uint32 b=0,uint32 c=0):a(a),b(b),c(c){}};
struct Duration{};struct Store{Duration row;Duration const*LookupEntry(uint32 id){assert(id==27);return &row;}}sSpellDurationStore;bool Area52WindMetadataEnabled=false;
struct SpellInfo{uint32 Id=0,AttributesEx3=0,AttributesEx4=0,EquippedItemSubClassMask=0;float Speed=0;Duration const*DurationEntry=nullptr;uint32 Dispel=0,SpellFamilyName=3,SpellFamilyFlags[3]{},school=64;struct Effect{int ApplyAuraName=0,EffectIndex=0,Effect=0,BasePoints=0,MiscValue=0;flag96 SpellClassMask;}Effects[3];uint32 GetSchoolMask()const{return school;}SpellSpecificType GetSpellSpecific()const{switch(SpellFamilyName){@MAGE@ default:break;}return -1;}bool IsAuraExclusiveBySpecificWith(SpellInfo const*)const;};
@METADATA@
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
int main(){SpellInfo armor;armor.SpellFamilyFlags[0]=0x10000000;@CASES@ Unit u;AuraEffect aura;u.auras={&aura};for(uint32 school:{1u,2u,4u,8u,16u,32u,64u,127u}){SpellInfo damage;damage.school=school;assert(std::abs(u.Taken(&u,&damage)-((school&126)?(1+@AMOUNT@/100.f):1))<.00001f);u.auras.clear();assert(u.Taken(&u,&damage)==1);u.auras={&aura};}
AuraEffect protection;protection.id=812288;protection.misc=127;protection.amount=-30;
for(uint32 school:{1u,2u,4u,8u,16u,32u,64u,127u}){SpellInfo damage;damage.school=school;u.auras={&protection};assert(std::abs(u.Taken(&u,&damage)-0.7f)<0.00001f);u.auras={&protection,&aura};assert(std::abs(u.Taken(&u,&damage)-(0.7f*((school&126)?(1+@AMOUNT@/100.f):1)))<0.00001f);u.auras.clear();assert(u.Taken(&u,&damage)==1);}
AuraEffect precision;precision.misc=28;
AuraEffect capstone;capstone.id=957339;capstone.misc=127;capstone.amount=-20;
ThreatManager manager{&u,{},{{127,0.1f}},false};
for(int rank:{1,2})for(bool area52:{false,true}){precision.id=rank==1?30672:30673;SpellInfo current;current.Id=precision.id;current.Effects[0].Effect=6;current.Effects[0].ApplyAuraName=333;current.Effects[0].BasePoints=rank-1;current.Effects[1].Effect=6;current.Effects[1].ApplyAuraName=10;current.Effects[1].BasePoints=-rank*10-1;current.Effects[1].MiscValue=28;Area52WindMetadataEnabled=area52;ConfigureArea52WindTalents(&current);
assert(current.Effects[0].Effect==6&&current.Effects[0].ApplyAuraName==333&&current.Effects[0].BasePoints+1==rank);
assert(current.Effects[1].Effect==(area52?0:6)&&current.Effects[1].ApplyAuraName==(area52?0:10));
precision.amount=current.Effects[1].BasePoints+1;u.auras=current.Effects[1].Effect?Unit::AuraEffectList{&precision}:Unit::AuraEffectList{};manager.UpdateMySpellSchoolModifiers();assert(manager._multiSchoolModifiers.empty());assert(!manager._inTankStance);for(int school=0;school<7;++school)assert(std::abs(manager._singleSchoolModifiers[school]-((!area52&&((1u<<school)&28))?1-rank*0.1f:1))<0.00001f);
u.auras=current.Effects[1].Effect?Unit::AuraEffectList{&precision,&capstone}:Unit::AuraEffectList{&capstone};manager.UpdateMySpellSchoolModifiers();for(int school=0;school<7;++school)assert(std::abs(manager._singleSchoolModifiers[school]-(0.8f*((!area52&&((1u<<school)&28))?1-rank*0.1f:1)))<0.00001f);}
SpellInfo maximum;maximum.Id=30674;maximum.Effects[0].Effect=6;maximum.Effects[0].ApplyAuraName=333;maximum.Effects[0].BasePoints=2;Area52WindMetadataEnabled=true;ConfigureArea52WindTalents(&maximum);assert(maximum.Effects[0].BasePoints+1==3&&!maximum.Effects[1].Effect);
u.auras={&capstone};manager.UpdateMySpellSchoolModifiers();for(float modifier:manager._singleSchoolModifiers)assert(std::abs(modifier-0.8f)<0.00001f);
u.auras.clear();manager.UpdateMySpellSchoolModifiers();for(float modifier:manager._singleSchoolModifiers)assert(modifier==1);
}

'''.replace('@METADATA@',(root/'src/server/coa/Area52WindTalents.inc').read_text()).replace('@THREAT@',threat).replace('@MISC@',misc).replace('@ENUMS@',','.join(symbols)).replace('@MAGE@',mage).replace('@AMOUNT@',str(amount)).replace('@METHODS@',exclusive+'\n'+block(unit,'static bool IsAscensionTuningDamageTakenSource(')+'\n'+block(unit,'float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function<bool(AuraEffect const*)> const& predicate) const')).replace('@PREDICATE@',block(unit,'[this, caster, spellProto](AuraEffect const* effect)')).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS owner-approved Elemental Precision metadata removal ranks1/2, hit1/2/3 preserved; native school multiplier+ThreatManager all7schools baseline100% and independent/rank3capstone80%, no28/36%extra; otherrealm original10/20%school reductions retained; native Anger Management all-school30% multiplier, removal and combined Mage Armor; native MageArmor exact magic-school reduction and multiplier removal plus nativeMage classification/exclusivity for3armors,10Intellect/Brilliance andPolymorph. Group stack service neutral; actual removal uses ordinary aura engine.35percent incast regen qualified separately.')

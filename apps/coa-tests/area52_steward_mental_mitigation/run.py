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
talents=json.loads(Path(__file__).with_name('mental-records.json').read_text());mental=[]
for id in [18551,18552,18553]:
 r=talents[str(id)]['record'];assert r[96]==87 and r[111]==126 and r[75]==1;value=r[81]-(2**32 if r[81]>=2**31 else 0)+1;mental.append('{'+str(id)+','+str(value)+'}')
cases=[]
for key,row in rows.items():
 r=row['record'];expected='SPELL_SPECIFIC_MAGE_ARMOR' if int(key) in [6117,168,30482] else ('SPELL_SPECIFIC_MAGE_POLYMORPH' if int(key)==118 else 'SPELL_SPECIFIC_MAGE_ARCANE_BRILLANCE')
 cases.append(f'{{SpellInfo i;i.SpellFamilyName={r[208]};i.SpellFamilyFlags[0]={r[209]}u;i.Effects[0].ApplyAuraName={r[95]};assert(i.GetSpellSpecific()=={expected});assert(i.IsAuraExclusiveBySpecificWith(&armor)==({expected}==SPELL_SPECIFIC_MAGE_ARMOR));}}')
code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using AuraType=int;using SpellGroup=int;using SpellSpecificType=int;
enum {@ENUMS@};
constexpr int SPELLFAMILY_MAGE=3,SPELL_AURA_MOD_CONFUSE=5,SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN=87,EFFECT_0=0,EFFECT_1=1;
struct SpellInfo{uint32 SpellFamilyName=3,SpellFamilyFlags[3]{},school=64;struct Effect{int ApplyAuraName=0;}Effects[3];uint32 GetSchoolMask()const{return school;}SpellSpecificType GetSpellSpecific()const{switch(SpellFamilyName){@MAGE@ default:break;}return -1;}bool IsAuraExclusiveBySpecificWith(SpellInfo const*)const;};
int TrackedResourceType(SpellInfo const*){return 0;}
struct AuraEffect{int amount=@AMOUNT@;uint32 id=6117;uint32 GetId()const{return id;}int GetMiscValue()const{return 126;}int GetMiscValueB()const{return 0;}int GetEffIndex()const{return 0;}int GetAmount()const{return amount;}SpellInfo const* GetSpellInfo()const{static SpellInfo i;return &i;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;AuraEffectList const& GetAuraEffectsByType(int)const{return auras;}bool HasAura(int)const{return false;}Unit const* ToPlayer()const{return this;}Unit const* GetCharmerOrOwner()const{return nullptr;}bool IsCharmedOwnedByPlayerOrPlayer()const{return true;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;float Taken(Unit const* caster,SpellInfo const* spellProto)const;};
namespace AscensionFreePick{bool Applies(Unit const*){return true;}}
namespace Area52Bulwark{bool InsightEffect(int,bool){return false;}}
bool IsAscensionPvpTuningAura(uint32){return false;}
int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
struct Manager{bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,int,uint32,int,std::map<int,int>&){return false;}}manager;Manager* sSpellMgr=&manager;
template<class T>void AddPct(T& v,int n){v+=v*n/100.f;}
@METHODS@
float Unit::Taken(Unit const* caster,SpellInfo const* spellProto)const{return GetTotalAuraMultiplier(SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN,@PREDICATE@);}
int main(){for(auto [id,amount]:{ @MENTAL@ }){Unit target;AuraEffect effect;effect.id=id;effect.amount=amount;target.auras={&effect};for(uint32 school:{1u,2u,4u,8u,16u,32u,64u,127u}){SpellInfo spell;spell.school=school;assert(std::abs(target.Taken(&target,&spell)-((school&126)?1+amount/100.f:1))<.00001f);target.auras.clear();assert(target.Taken(&target,&spell)==1);target.auras={&effect};}}SpellInfo armor;armor.SpellFamilyFlags[0]=0x10000000;@CASES@ Unit u;AuraEffect aura;u.auras={&aura};for(uint32 school:{1u,2u,4u,8u,16u,32u,64u,127u}){SpellInfo damage;damage.school=school;assert(std::abs(u.Taken(&u,&damage)-((school&126)?(1+@AMOUNT@/100.f):1))<.00001f);u.auras.clear();assert(u.Taken(&u,&damage)==1);u.auras={&aura};}}
'''.replace('@MENTAL@',','.join('std::pair<int,int>'+x for x in mental)).replace('@ENUMS@',','.join(symbols)).replace('@MAGE@',mage).replace('@AMOUNT@',str(amount)).replace('@METHODS@',exclusive+'\n'+block(unit,'static bool IsAscensionTuningDamageTakenSource(')+'\n'+block(unit,'float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function<bool(AuraEffect const*)> const& predicate) const')).replace('@PREDICATE@',block(unit,'[this, caster, spellProto](AuraEffect const* effect)')).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native school-mitigation predicate plus aura multiplier for all3 MentalStrength ranks:1/2/3percent allmagic,physical excluded,removal/relearn. Neutral stackgroup adapter; native percentstat/crit-rating components have separate receipts.')

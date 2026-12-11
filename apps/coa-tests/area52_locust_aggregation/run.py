from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=s.index('float Unit::GetTotalAuraMultiplier(AuraType auraType,');b=s.index('int32 Unit::GetMaxPositiveAuraModifier',a);fn=s[a:b]
code=r"""#include <cassert>
#include <cmath>
#include <map>
#include <vector>
#include <functional>
using uint32=unsigned;using int32=int;using AuraType=int;using SpellGroup=int;
constexpr unsigned SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137;
struct SpellInfo{unsigned group=0;};struct AuraEffect{unsigned id=0;int amount=0,misc=127;SpellInfo info;int GetAmount()const{return amount;}unsigned GetId()const{return id;}int GetMiscValue()const{return misc;}SpellInfo const*GetSpellInfo()const{return &info;}unsigned GetEffIndex()const{return 0;}};
using AuraEffectList=std::vector<AuraEffect const*>;struct Unit{AuraEffectList list;bool HasAura(unsigned)const{return false;}Unit const*ToPlayer()const{return this;}Unit const*GetCharmerOrOwner()const{return nullptr;}AuraEffectList const&GetAuraEffectsByType(unsigned)const{return list;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;};
namespace AscensionFreePick{bool Applies(Unit const*){return true;}}
int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
struct Manager{bool AddSameEffectStackRuleSpellGroups(SpellInfo const*i,unsigned,unsigned,int amount,std::map<SpellGroup,int>&groups){if(!i->group)return false;int&v=groups[i->group];if(std::abs(amount)>std::abs(v))v=amount;return true;}}manager;auto*sSpellMgr=&manager;
void AddPct(float&v,int n){v*=1+n/100.f;}bool near(float a,float b){return std::abs(a-b)<.00001;}
@FN@
int main(){Unit u;auto all=[](AuraEffect const*){return true;};for(int amount:{-50,-40,-27,-17,-15,-10,-5,-3,-2,-1,1,2,3,4,5,6,7,8,10,12}){AuraEffect a{1,amount};u.list={&a};assert(near(u.GetTotalAuraMultiplier(87,all),1+amount/100.f));for(unsigned school:{1u,2u,4u,8u,16u,32u,64u})assert(near(u.GetTotalAuraMultiplier(87,[school](AuraEffect const*a){return a->GetMiscValue()&school;}),1+amount/100.f));a.misc=126;assert(u.GetTotalAuraMultiplier(87,[](AuraEffect const*a){return a->GetMiscValue()&1;})==1);u.list.clear();assert(u.GetTotalAuraMultiplier(87,all)==1);}AuraEffect low{1,4,127,{1}},high{2,10,127,{1}},other{3,3};u.list={&low,&high};assert(near(u.GetTotalAuraMultiplier(87,all),1.10f));u.list.push_back(&other);assert(near(u.GetTotalAuraMultiplier(87,all),1.10f*1.03f));u.list={&low};assert(near(u.GetTotalAuraMultiplier(87,all),1.04f));low.amount=-17;high.amount=-27;u.list={&low,&high};assert(near(u.GetTotalAuraMultiplier(118,all),.73f));}
""".replace('@FN@',fn)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native total multiplier: allselected damage/heal/statpercentagepayloads, allseven schools, physicalexcludedformagic, removal, strongestgroup andindependent multiplicativegroups. Group-resolution adapter uses synthetic groups; actual SQL membership and loader/arbitration separately traced.')

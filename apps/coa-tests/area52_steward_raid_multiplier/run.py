from pathlib import Path
import subprocess,tempfile,json
R=Path(__file__).resolve().parents[3]
def block(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
u=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();m=(R/'src/server/game/Spells/SpellMgr.cpp').read_text()
rows=json.loads(Path(__file__).with_name('raid-helper-records.json').read_text())['records']
for id,amount in [(731579,1),(731582,2),(731583,3)]:
 r=rows[str(id)]['record'];assert r[71]==65 and r[95]==79 and r[110]==127 and r[80]+1==amount
code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <set>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using SpellGroup=int;using AuraType=int;
constexpr int SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137;
struct SpellInfo{uint32 Id;struct Effect{bool IsAreaAuraEffect()const{return true;}}Effects[3];SpellInfo const*GetFirstRankSpell()const{return this;}};
struct AuraEffect{SpellInfo info;int amount;uint32 GetId()const{return info.Id;}int GetAmount()const{return amount;}int GetEffIndex()const{return 0;}SpellInfo const*GetSpellInfo()const{return &info;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;AuraEffectList const&GetAuraEffectsByType(int)const{return auras;}bool HasAura(int)const{return false;}Unit const*ToPlayer()const{return this;}Unit const*GetCharmerOrOwner()const{return nullptr;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;};
namespace AscensionFreePick{bool Applies(Unit const*){return true;}}int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}template<class T>void AddPct(T&v,int p){v*=1+p/100.f;}
struct SpellMgr{std::multimap<uint32,int>members;std::map<int,std::set<uint32>>mSpellSameEffectStack{{1056,{79}},{2000184,{79}}};auto GetSpellSpellGroupMapBounds(uint32 id)const{return members.equal_range(id);}bool IsSpellMemberOfSpellGroup(uint32 id,int group)const{auto bounds=members.equal_range(id);for(auto i=bounds.first;i!=bounds.second;++i)if(i->second==group)return true;return false;}bool IsEffectInSameEffectStackGroup(SpellInfo const*,uint8,int)const;bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,uint8,uint32,int32,std::map<SpellGroup,int32>&)const;};SpellMgr mgr;SpellMgr*sSpellMgr=&mgr;
'''+block(m,'bool SpellMgr::IsEffectInSameEffectStackGroup(')+'\n'+block(m,'bool SpellMgr::AddSameEffectStackRuleSpellGroups(')+'\n'+block(u,'float Unit::GetTotalAuraMultiplier(AuraType auraType,')+r'''
int main(){Unit u;AuraEffect a{{731579},1},b{{731582},2},c{{731583},3},similar{{75593},3},custom{{300929},3},unrelated{{999},10};auto eligible=[](AuraEffect const*){return true;};mgr.members.emplace(75593,1056);mgr.members.emplace(300929,2000184);u.auras={&a,&b,&c,&similar,&custom};float baseline=u.GetTotalAuraMultiplier(79,eligible);assert(std::abs(baseline-1.03f)>0.01f);for(uint32 id:{731579u,731582u,731583u}){mgr.members.emplace(id,1056);mgr.members.emplace(id,2000184);}mgr.members.emplace(75593,2000184);assert(std::abs(u.GetTotalAuraMultiplier(79,eligible)-1.03f)<1e-6f);u.auras.push_back(&unrelated);assert(std::abs(u.GetTotalAuraMultiplier(79,eligible)-1.133f)<1e-6f);for(auto*e:{&a,&b,&c}){u.auras={e};assert(std::abs(u.GetTotalAuraMultiplier(79,eligible)-(1+e->amount/100.f))<1e-6f);}u.auras={&a,&b};assert(std::abs(u.GetTotalAuraMultiplier(79,eligible)-1.02f)<1e-6f);for(uint32 id:{731579u,731582u,731583u})mgr.members.erase(id);mgr.members.erase(75593);mgr.members.emplace(75593,1056);u.auras={&a,&b,&c,&similar,&custom};assert(std::abs(u.GetTotalAuraMultiplier(79,eligible)-baseline)<1e-6f);assert(mgr.members.count(75593)==1);}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native raid damage multiplier+same-effect group consumer: observed missing-membership baseline stacks incorrectly; additive1056 memberships select max1/2/3 including similar buff, unrelated10% stacks, removal/lower rank and rollback recover exact baseline. Nested2000184 membership expansion supplied as loader output; SQL parser/startup loader separate.')

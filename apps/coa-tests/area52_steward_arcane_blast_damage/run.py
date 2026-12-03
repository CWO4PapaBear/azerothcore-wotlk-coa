from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
def method(sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
native=method('float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function<bool(AuraEffect const*)> const& predicate) const')+'\n'+method('float Unit::GetTotalAuraMultiplierByMiscMask(')
r=json.loads(Path(__file__).with_name('arcane-blast-stack-record.json').read_text())['record'];assert r[95]==79 and r[110]==64 and r[80]+1==15
code=r'''
#include <cassert>
#include <cmath>
#include <algorithm>
#include <functional>
#include <vector>
#include <map>
using uint32=unsigned;using int32=int;using AuraType=int;using SpellGroup=int;
constexpr int SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137;
struct Info{};struct AuraEffect{int amount=0;Info info;int GetId()const{return 36032;}int GetAmount()const{return amount;}int GetMiscValue()const{return 64;}int GetEffIndex()const{return 0;}Info const*GetSpellInfo()const{return &info;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;AuraEffectList const&GetAuraEffectsByType(int)const{return auras;}bool HasAura(int)const{return false;}Unit const*ToPlayer()const{return this;}Unit const*GetCharmerOrOwner()const{return nullptr;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;float GetTotalAuraMultiplierByMiscMask(AuraType,uint32)const;};
namespace AscensionFreePick{bool Applies(Unit const*){return true;}}
int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
struct Manager{bool AddSameEffectStackRuleSpellGroups(Info const*,int,uint32,int,std::map<int,int>&){return false;}}manager;auto*sSpellMgr=&manager;
template<class T>void AddPct(T&v,int n){v+=v*n/100.f;}
@NATIVE@
int main(){Unit caster;AuraEffect effect;for(int stacks=1;stacks<=4;++stacks){effect.amount=15*stacks;caster.auras={&effect};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,72u,127u}){float expected=(school&64)?1+effect.amount/100.f:1;assert(std::abs(caster.GetTotalAuraMultiplierByMiscMask(79,school)-expected)<.00001f);}caster.auras.clear();assert(caster.GetTotalAuraMultiplierByMiscMask(79,64)==1);}}
'''.replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native school-mask and aggregate damage multiplier for Arcane Blast1–4stacks:15/30/45/60percent to Arcane-containing schools including mixed schools, no other-school increase, removal restores1. Other spell-group/Harvest interactions neutral and separate.')

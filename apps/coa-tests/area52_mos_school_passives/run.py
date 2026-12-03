from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();functions=block(s,'float Unit::GetTotalAuraMultiplier(AuraType auraType,')+'\n'+block(s,'float Unit::GetTotalAuraMultiplierByMiscMask(')
code=r'''#include <algorithm>
#include <cassert>
#include <cmath>
#include <functional>
#include <map>
#include <vector>
using AuraType=unsigned;using SpellGroup=unsigned;using int32=int;using uint32=unsigned;
constexpr unsigned SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137;
template<class A,class B>void AddPct(A&n,B p){n+=n*p/100;}
struct SpellInfo{unsigned id=0;};struct AuraEffect{int amount;unsigned mask,id;SpellInfo info;int GetAmount()const{return amount;}unsigned GetMiscValue()const{return mask;}unsigned GetId()const{return id;}SpellInfo const*GetSpellInfo()const{return &info;}unsigned GetEffIndex()const{return 0;}};
struct Manager{bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,unsigned,unsigned,int,std::map<unsigned,int>&){return false;}}manager;auto*sSpellMgr=&manager;
struct Unit;namespace AscensionFreePick{bool Applies(Unit const*);}
int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList effects;bool HasAura(unsigned)const{return false;}Unit const*ToPlayer()const{return this;}Unit const*GetCharmerOrOwner()const{return nullptr;}AuraEffectList const&GetAuraEffectsByType(unsigned)const{return effects;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;float GetTotalAuraMultiplierByMiscMask(AuraType,unsigned)const;};
namespace AscensionFreePick{bool Applies(Unit const*){return true;}}
@FUNCTIONS@
int main(){Unit u;for(unsigned rank=1;rank<=5;++rank){AuraEffect ice{int(rank*2),48,rank==1?49140:49659+rank,{}};u.effects={&ice};for(unsigned school:{16u,32u,48u})assert(std::abs(u.GetTotalAuraMultiplierByMiscMask(79,school)-(1+rank*.02))<.00001);for(unsigned school:{1u,2u,4u,8u,64u})assert(u.GetTotalAuraMultiplierByMiscMask(79,school)==1);u.effects.clear();assert(u.GetTotalAuraMultiplierByMiscMask(79,48)==1);}AuraEffect shadow{10,32,15473,{}};u.effects={&shadow};assert(std::abs(u.GetTotalAuraMultiplierByMiscMask(79,32)-1.1)<.00001);assert(u.GetTotalAuraMultiplierByMiscMask(79,16)==1);AuraEffect ice{10,48,49664,{}};u.effects.push_back(&ice);assert(std::abs(u.GetTotalAuraMultiplierByMiscMask(79,32)-1.21)<.00001);u.effects={&ice};assert(std::abs(u.GetTotalAuraMultiplierByMiscMask(79,32)-1.1)<.00001);}
'''.replace('@FUNCTIONS@',functions)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS actual native schoolmask+multiplier aggregation:BlackIceall5ranks Frost/Shadow,other5schools excluded,removebaseline;Shadowform10%Shadowonly andcombinedmultiplicative21%. Aura enumeration/groupregistry adapters; data has no relevant sameeffectgroup.')

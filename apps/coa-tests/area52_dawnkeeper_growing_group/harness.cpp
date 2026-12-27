#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <list>
#include <map>
#include <set>
#include <utility>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using SpellGroup=unsigned;using AuraType=unsigned;
constexpr int MAX_SPELL_EFFECTS=3;
#define ASSERT(x) assert(x)
@ENUM@
struct SpellInfo{unsigned Id=0,root=0;SpellInfo const*GetFirstRankSpell()const;};
using SpellSpellGroupMap=std::multimap<unsigned,unsigned>;using SpellSpellGroupMapBounds=std::pair<SpellSpellGroupMap::const_iterator,SpellSpellGroupMap::const_iterator>;using SpellGroupSpellMap=std::multimap<unsigned,int>;using SpellGroupSpellMapBounds=std::pair<SpellGroupSpellMap::const_iterator,SpellGroupSpellMap::const_iterator>;using SpellGroupStackMap=std::map<unsigned,SpellGroupStackRule>;
struct SpellMgr{std::map<unsigned,SpellInfo>rows;SpellSpellGroupMap mSpellSpellGroup;SpellGroupSpellMap mSpellGroupSpell;SpellGroupStackMap mSpellGroupStack;unsigned GetFirstSpellInChain(unsigned id)const{return rows.at(id).root;}SpellSpellGroupMapBounds GetSpellSpellGroupMapBounds(unsigned)const;bool IsSpellMemberOfSpellGroup(unsigned,unsigned)const;SpellGroupSpellMapBounds GetSpellGroupSpellMapBounds(unsigned)const;SpellGroupStackRule GetSpellGroupStackRule(unsigned)const;SpellGroupStackRule CheckSpellGroupStackRules(SpellInfo const*,SpellInfo const*)const;}manager,*sSpellMgr=&manager;
SpellInfo const*SpellInfo::GetFirstRankSpell()const{return &manager.rows.at(root);}
namespace AscensionFreePick{bool Enabled(){return true;}}
@MANAGER@
struct Unit;struct Aura;
struct AuraApplication{Aura const*base;};
struct Aura{bool area=false,multiple=false;Unit*owner=nullptr;AuraApplication app{this};unsigned GetEffectMask()const{return 1;}bool IsArea()const{return area;}Unit*GetOwner()const{return owner;}AuraApplication*GetApplicationOfTarget(unsigned)const{return const_cast<AuraApplication*>(&app);}bool HasMoreThanOneEffectForType(unsigned)const{return multiple;}};
struct AuraEffect{SpellInfo const*info;int amount;Aura base;SpellInfo const*GetSpellInfo()const{return info;}int GetAmount()const{return amount;}Aura const*GetBase()const{return &base;}};
struct Unit{using AuraEffectList=std::list<AuraEffect const*>;AuraEffectList effects;unsigned m_removedAurasCount=0;AuraEffectList const&GetAuraEffectsByType(unsigned)const{return effects;}unsigned GetGUID()const{return 7;}void RemoveAura(AuraApplication*app){effects.remove_if([app](auto*effect){return effect->GetBase()==app->base;});++m_removedAurasCount;}bool IsHighestExclusiveAuraEffect(SpellInfo const*,unsigned,int,uint8,bool);};
@HIGHEST@
bool Coexists(SpellInfo const*m_spellInfo,SpellInfo const*existingSpellInfo,bool sameCaster){@DISPOSITION@return true;}
int main(){@SETUP@manager.mSpellGroupStack[1095]=SPELL_GROUP_STACK_RULE_EXCLUSIVE_HIGHEST;auto*growing=&manager.rows.at(977990);auto*wall=&manager.rows.at(871);
for(unsigned id:{14893u,15357u,15359u,16177u,16236u,16237u}){auto*other=&manager.rows.at(id);assert(manager.CheckSpellGroupStackRules(growing,other)==SPELL_GROUP_STACK_RULE_EXCLUSIVE_HIGHEST);assert(manager.CheckSpellGroupStackRules(other,growing)==SPELL_GROUP_STACK_RULE_EXCLUSIVE_HIGHEST);assert(!Coexists(growing,other,false)&&!Coexists(growing,other,true));for(int amount:{-3,-7,-10,-20}){Unit target;AuraEffect effect{other,amount,{}};target.effects={&effect};bool allowed=target.IsHighestExclusiveAuraEffect(growing,87,-10,1,true);assert(allowed==(amount>=-10));assert(target.effects.empty()==(amount>-10));}}
assert(manager.CheckSpellGroupStackRules(growing,wall)==SPELL_GROUP_STACK_RULE_DEFAULT);assert(Coexists(growing,wall,true));Unit target;AuraEffect effect{wall,-40,{}};target.effects={&effect};assert(target.IsHighestExclusiveAuraEffect(growing,87,-10,1,true)&&target.effects.size()==1);
}

#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=std::uint32_t;
enum{SPELL_ATTR1_NO_THREAT=1,SPELL_ATTR3_SUPPRESS_TARGET_PROCS=2,SPELL_ATTR0_CU_NO_INITIAL_THREAT=4,BASE_ATTACK=0,SPELL_MISS_NONE=0};
#define LOG_DEBUG(...) ((void)0)
struct SpellInfo{unsigned Id=2139,SpellLevel=24,attrs=0;bool positive=false;bool HasAttribute(unsigned flag)const{return attrs&flag;}bool _IsPositiveSpell()const{return positive;}};
struct Unit;struct Threat{Unit*caster=nullptr;float amount=-1;unsigned calls=0;void AddThreat(Unit*who,float value,SpellInfo const*,bool ignore){assert(ignore);caster=who;amount=value;++calls;}void ForwardThreatForAssistingMe(Unit*who,float value,SpellInfo const*){caster=who;amount=value;++calls;}};
struct Unit{bool list=true;Threat threat;float GetTotalAttackPowerValue(unsigned)const{return 10000;}bool CanHaveThreatList()const{return list;}Threat&GetThreatMgr(){return threat;}};
namespace ObjectAccessor{std::map<unsigned,Unit*>units;Unit*GetUnit(Unit&,unsigned id){auto it=units.find(id);return it==units.end()?nullptr:it->second;}}
namespace LocalLevelScaling{float PoolThreatFor(Unit*,Unit*,float value){return value;}}
struct SpellThreatEntry{float flatMod=180,pctMod=1,apPctMod=0;};struct Manager{SpellThreatEntry entry;SpellThreatEntry const*GetSpellThreatEntry(unsigned id){return id==2139?&entry:nullptr;}}manager,*sSpellMgr=&manager;
struct Target{unsigned targetGUID=1,missCondition=0;};
struct Spell{std::vector<Target>m_UniqueTargetInfo;SpellInfo const*m_spellInfo;Unit*m_originalCaster=nullptr,*m_caster;void HandleThreatSpells();};
@FUNCTION@
int main(){Unit caster,original,target;SpellInfo info;Spell spell{{{1,0}},&info,nullptr,&caster};ObjectAccessor::units[1]=&target;spell.HandleThreatSpells();assert(target.threat.amount==180&&target.threat.caster==&caster);spell.m_originalCaster=&original;spell.HandleThreatSpells();assert(target.threat.amount==180&&target.threat.caster==&original);spell.m_UniqueTargetInfo[0].missCondition=1;spell.HandleThreatSpells();assert(target.threat.amount==0);spell.m_UniqueTargetInfo[0].missCondition=0;
 for(unsigned attr:{1u,2u}){info.attrs=attr;unsigned n=target.threat.calls;spell.HandleThreatSpells();assert(target.threat.calls==n);}info.attrs=0;
 target.list=false;unsigned n=target.threat.calls;spell.HandleThreatSpells();assert(target.threat.calls==n);target.list=true;
 ObjectAccessor::units.clear();spell.HandleThreatSpells();assert(target.threat.calls==n);ObjectAccessor::units[1]=&target;spell.m_UniqueTargetInfo.clear();spell.HandleThreatSpells();assert(target.threat.calls==n);
 spell.m_UniqueTargetInfo={{1,0},{2,0}};spell.HandleThreatSpells();assert(target.threat.amount==90);info.positive=true;spell.HandleThreatSpells();assert(target.threat.amount==90);
}

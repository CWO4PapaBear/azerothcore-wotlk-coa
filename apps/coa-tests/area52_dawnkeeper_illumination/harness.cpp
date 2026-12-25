#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <tuple>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr unsigned EFFECT_1=1,SPELL_PALADIN_HOLY_SHOCK_R1=20473,SPELL_PALADIN_ILLUMINATION_ENERGIZE=18350;
template<class T,class U>auto CalculatePct(T n,U pct){return n*pct/100;}
struct SpellInfo{unsigned Id=0,rank=1,first=0,ManaCost=0,ManaCostPercentage=0;std::array<unsigned,3>SpellFamilyFlags{};struct Effect{int amount=50;int CalcValue()const{return amount;}};Effect Effects[3]{};unsigned GetRank()const{return rank;}};
struct SpellChainNode{unsigned rank;SpellInfo const*prev=nullptr,*next=nullptr;};
struct SpellMgr{std::map<unsigned,SpellInfo>rows;std::map<unsigned,SpellChainNode>nodes;SpellInfo const*GetSpellInfo(unsigned id)const{auto it=rows.find(id);return it==rows.end()?nullptr:&it->second;}SpellChainNode const*GetSpellChainNode(unsigned id)const{auto it=nodes.find(id);return it==nodes.end()?nullptr:&it->second;}unsigned GetSpellTwinFor(unsigned id,unsigned)const{return id;}uint32 GetSpellWithRankFor(uint32,uint32,bool=false)const;uint32 GetSpellWithRank(uint32,uint32,bool=false)const;void chains(){for(auto const&[id,s]:rows){auto&n=nodes[id];n.rank=s.rank;for(auto const&[other,t]:rows)if(t.first==s.first){if(t.rank+1==s.rank)n.prev=&t;if(t.rank==s.rank+1)n.next=&t;}}}}manager,*sSpellMgr=&manager;
@MAPPING@
struct AuraEffect{SpellInfo info;SpellInfo const*GetSpellInfo()const{return &info;}};
struct Unit{unsigned base=1000,calls=0,lastSpell=0;int last=-1;unsigned GetCreateMana()const{return base;}void CastCustomSpell(Unit*target,unsigned id,int const*bp,void*,void*,bool,void*,AuraEffect const*){assert(target==this);++calls;last=*bp;lastSpell=id;}};
struct HealInfo{SpellInfo const*info=nullptr;SpellInfo const*GetSpellInfo()const{return info;}};
struct ProcEventInfo{Unit*actor;HealInfo*heal;Unit*GetActor()const{return actor;}HealInfo*GetHealInfo()const{return heal;}};
struct Script{void PreventDefaultAction(){}@HANDLER@};
int main(){@SETUP@ manager.chains();Script script;Unit owner;AuraEffect effect;HealInfo heal;ProcEventInfo event{&owner,&heal};unsigned tested=0;
for(auto const&[id,info]:manager.rows)if(info.first==635||info.first==19750||info.first==25914){heal.info=&info;for(unsigned mana:{0u,1u,99u,1000u,10000u}){owner.base=mana;owner.calls=0;script.HandleProc(&effect,event);auto const*parent=info.first==25914?manager.GetSpellInfo(manager.GetSpellWithRankFor(20473,id)): &info;assert(parent);int base=parent->ManaCost+CalculatePct(mana,parent->ManaCostPercentage);assert(owner.calls==1&&owner.lastSpell==18350&&owner.last==base*50/100);}++tested;}
assert(tested>10);owner.calls=0;heal.info=nullptr;script.HandleProc(&effect,event);assert(owner.calls==0);event.heal=nullptr;script.HandleProc(&effect,event);assert(owner.calls==0);assert(manager.GetSpellWithRankFor(20473,999999,true)==0);assert(manager.GetSpellWithRankFor(20473,999999,false)==20473);
}

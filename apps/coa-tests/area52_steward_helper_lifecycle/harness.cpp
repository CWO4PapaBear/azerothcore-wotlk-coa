#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <list>
#include <set>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;
constexpr int MAX_SPELLMOD=50,SPELLFAMILY_MAGE=3,AURA_REMOVE_BY_EXPIRE=1;
struct SpellInfo{uint32 Id=0,SpellFamilyName=0,SpellIconID=0,SpellFamilyFlags=0;};
struct Aura{SpellInfo info;bool charged=true;int charges=1,used=0;bool IsUsingCharges(){return charged;}SpellInfo const* GetSpellInfo(){return &info;}bool DropCharge(int){++used;--charges;return charges==0;}};
struct AuraEffect{int GetAmount(){return 100;}};
struct SpellModifier{uint32 spellId=0;Aura* ownerAura=nullptr;uint32 mask=0;};
using SpellModContainer=std::list<SpellModifier*>;
struct Spell{using UsedSpellMods=std::set<Aura*>;UsedSpellMods m_appliedMods;SpellInfo* m_spellInfo;};
struct Manager{std::set<uint32> procs;bool GetSpellProcEntry(uint32 id){return procs.contains(id);}bool GetSpellProcEntryForActor(uint32 id,void const*){return procs.contains(id);}}manager;Manager* sSpellMgr=&manager;
bool roll_chance_i(int){return true;}
struct Player{std::array<SpellModContainer,MAX_SPELLMOD>m_spellMods;AuraEffect* GetAuraEffectDummy(uint32){return nullptr;}void RemoveSpellMods(Spell*);void RestoreSpellMods(Spell*,uint32=0,Aura* =nullptr);};
@REMOVE@
@RESTORE@
struct WorldObject{int id;};
struct Explosion{WorldObject*primary=nullptr;WorldObject*GetExplTarget(){return primary;}WorldObject*GetExplTargetUnit(){return primary;}@SELECT@};
int main(){
 for(uint32 id:{760198u,81390u}){
  Player player;Aura aura{{id,3,0,0}},unrelated{{12,3,0,0}};SpellModifier a{id,&aura,4},b{id,&aura,4},c{id,&aura,4},wrong{12,&unrelated,4};player.m_spellMods[0]={&a,&wrong};player.m_spellMods[10]={&b};player.m_spellMods[22]={&c};SpellInfo info{2912,7,0,4};Spell cast{{&aura},&info};
  player.RemoveSpellMods(&cast);assert(aura.used==1&&aura.charges==0&&unrelated.used==0);player.RemoveSpellMods(&cast);assert(aura.used==1);
  aura.charges=1;aura.used=0;cast.m_appliedMods.insert(&aura);player.RestoreSpellMods(&cast);player.RemoveSpellMods(&cast);assert(aura.used==0&&aura.charges==1);
  cast.m_appliedMods.insert(&aura);manager.procs.insert(id);player.RemoveSpellMods(&cast);assert(aura.used==0);manager.procs.clear();cast.m_appliedMods.clear();
  aura.charged=false;cast.m_appliedMods.insert(&aura);player.RemoveSpellMods(&cast);assert(aura.used==0);
 }
 std::array<WorldObject,10> targets{};for(int i=0;i<10;++i)targets[i].id=i;
 for(int size=1;size<=10;++size){for(int primary=0;primary<size;++primary){std::list<WorldObject*> values;for(int i=0;i<size;++i)values.push_back(&targets[i]);Explosion e{&targets[primary]};e.Select(values);assert(values.front()==&targets[primary]);assert(values.size()==std::size_t(std::min(size,6)));assert(std::count(values.begin(),values.end(),&targets[primary])==1);}}
 std::list<WorldObject*> values{&targets[0],&targets[1]};auto original=values;Explosion absent{&targets[9]};absent.Select(values);assert(values==original);Explosion missing;missing.Select(values);assert(values==original);
}

@BASE@
#include <array>
#include "AscensionMysticSpellGrants.h"
#include "AscensionFreePickLinkedSpells.h"
struct SpellInfo {unsigned SpellLevel=50,BaseLevel=0;};
struct Manager {std::map<unsigned,unsigned> next,first;std::map<unsigned,SpellInfo> infos;unsigned GetFirstSpellInChain(unsigned id){return first.contains(id)?first[id]:id;}unsigned GetNextSpellInChain(unsigned id){return next[id];}SpellInfo const* GetSpellInfo(unsigned id){auto i=infos.find(id);return i==infos.end()?nullptr:&i->second;}}manager;auto* sSpellMgr=&manager;
namespace Area52CompanionTraining {inline constexpr std::array<unsigned,0> Spells{},Runes{};constexpr unsigned Runeforging=53428;unsigned Parent(unsigned){return 0;}}
constexpr unsigned SKILL_RUNEFORGING=776;
namespace AscensionMysticEnchant {
bool GrantsActive(Player const* p,unsigned id){return p&&p->enchants.contains(id);}
@MYSTIC@
struct State {std::set<unsigned> Applied;};
void Sync(Player* player) {State stateValue;stateValue.Applied=player->enchants;auto* state=&stateValue;@LOOP@}
}
namespace AscensionFreePick {
constexpr char SelectionSetting[]="core.ascension_freepick_entries";
struct Entry {std::vector<unsigned> Spells;};struct KnownEntry {unsigned EntryId,Rank,ChosenRank=0;bool Extra=false;unsigned Order=0;};struct Catalog{std::map<unsigned,Entry> Entries;}Data;
std::set<unsigned> ClassSpells;
bool Applies(Player const* p){return p&&p->applies;}bool SynchronizeTalentRanks(Player*){return false;}
@LINKED@
}
void persist(Player const& old,Player& next)
{
 next.settings=old.settings;next.enchants=old.enchants;
 for(auto [id,record]:old.spells){next.storage[id]=*record;next.spells[id]=&next.storage[id];}
}
int main()
{
 using namespace AscensionMysticEnchant;
 std::array<unsigned,5> ranks{30283,30413,30414,47846,47847};
 manager.infos[92560]={50,0};
 for(unsigned i=0;i<ranks.size();++i){manager.first[ranks[i]]=30283;manager.next[ranks[i]]=i+1<ranks.size()?ranks[i+1]:0;}
 unsigned matching=0;for(auto const& grant:SpellGrants)if(grant.Enchant==92556){assert(grant.Spell==92560&&grant.Requires==30283&&grant.Replaces==0);++matching;}assert(matching==1);
 for(unsigned rank:ranks)
 {
  Player p;p.enchants={92556};Sync(&p);assert(!p.HasSpell(92560));p.learnSpell(rank);Sync(&p);assert(p.HasSpell(92560));auto count=p.learns;Sync(&p);assert(p.learns==count);
  Player loaded;persist(p,loaded);Sync(&loaded);assert(loaded.HasSpell(92560));loaded.spells.erase(92560);Sync(&loaded);assert(loaded.HasSpell(92560));
  p.enchants.clear();Sync(&p);assert(!p.HasSpell(92560));p.enchants={92556};Sync(&p);assert(p.HasSpell(92560));p.spells.erase(rank);Sync(&p);assert(!p.HasSpell(92560));
 }
 Player independent;independent.learnSpell(92560);independent.learnSpell(30283);independent.enchants={92556};Sync(&independent);independent.enchants.clear();Sync(&independent);assert(independent.HasSpell(92560));
 Player logout;logout.learnSpell(30283);logout.enchants={92556};Sync(&logout);logout.session.logout=true;logout.enchants.clear();Sync(&logout);assert(logout.HasSpell(92560));logout.session.logout=false;Sync(&logout);assert(!logout.HasSpell(92560));
 using namespace AscensionFreePick;
 Data.Entries[3006]={{48018}};ClassSpells={48018};manager.infos[48018]={1,0};manager.infos[48020]={1,0};
 auto choose=[](Player& p,bool enabled){p.UpdatePlayerSetting(SelectionSetting,0,enabled?30061:0);};
 Player p;choose(p,true);p.learnSpell(48018);assert(SynchronizeLinkedSpells(&p));assert(p.HasSpell(48020));assert(!SynchronizeLinkedSpells(&p));
 auto known=KnownEntries(&p);assert(known.size()==1&&known[0].EntryId==3006&&known[0].Rank==1);
 Player loaded;persist(p,loaded);assert(!SynchronizeLinkedSpells(&loaded));loaded.spells.erase(48020);assert(SynchronizeLinkedSpells(&loaded)&&loaded.HasSpell(48020));
 p.spells.erase(48018);choose(p,false);assert(SynchronizeLinkedSpells(&p)&&!p.HasSpell(48020));choose(p,true);p.learnSpell(48018);assert(SynchronizeLinkedSpells(&p));
 Player separate;separate.learnSpell(48020);separate.learnSpell(48018);choose(separate,true);SynchronizeLinkedSpells(&separate);separate.spells.erase(48018);choose(separate,false);assert(!SynchronizeLinkedSpells(&separate)&&separate.HasSpell(48020));
 p.spells.erase(48020);p.world=false;assert(!SynchronizeLinkedSpells(&p)&&!p.HasSpell(48020));p.world=true;p.session.logout=true;assert(!SynchronizeLinkedSpells(&p)&&!p.HasSpell(48020));p.session.logout=false;assert(SynchronizeLinkedSpells(&p)&&p.HasSpell(48020));
 p.UpdatePlayerSetting(SelectionSetting,0,9999991);assert(KnownEntries(&p).empty());p.UpdatePlayerSetting(SelectionSetting,0,30069);assert(KnownEntries(&p).empty());
}

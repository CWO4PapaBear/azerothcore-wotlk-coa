
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint8=std::uint8_t; using uint32=std::uint32_t; using int32=std::int32_t;
using uint64=std::uint64_t; using int64=std::int64_t;
constexpr unsigned MAX_ITEM_PROTO_STATS=10,MAX_ITEM_ENCHANTMENT_EFFECTS=3;
constexpr unsigned MAX_SPELL_ITEM_ENCHANTMENT_EFFECTS=3,ITEM_ENCHANTMENT_TYPE_STAT=5;
@STATS@
@ENUM@
struct Stat {uint32 ItemStatType=0;int32 ItemStatValue=0;};
struct ItemTemplate {uint32 StatsCount=0,ItemId=1;int32 RandomProperty=0,RandomSuffix=0;Stat ItemStat[10]{};};
struct Affix {std::array<uint32,3> Enchantment{},AllocationPct{};};
struct Enchant {std::array<uint32,3> type{},spellid{};std::array<int32,3> amount{};};
template<class T> struct Store {std::map<int32,T> rows;T const* LookupEntry(int32 id) const {auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}};
Store<Affix> sItemRandomPropertiesStore,sItemRandomSuffixStore;
Store<Enchant> sSpellItemEnchantmentStore;
std::map<int32,std::vector<uint32>> choices;
bool HasItemEnchantTemplate(int32 id){return choices.contains(id);}
std::vector<uint32> GetItemEnchantModChoices(int32 id){return choices[id];}
uint32 factor=100;
uint32 GenerateEnchSuffixFactor(uint32,bool){return factor;}
@HELPERS@
int main(){
 ItemTemplate item;item.StatsCount=2;
 item.ItemStat[0]={ITEM_MOD_AGILITY,20};item.ItemStat[1]={ITEM_MOD_ATTACK_POWER,20};
 assert((EvaluateReward(&item,0,ITEM_MOD_AGILITY,8)==RewardFit{2,2}));
 assert((EvaluateReward(&item,0,ITEM_MOD_INTELLECT,4)==RewardFit{0,0}));
 item.ItemStat[1]={ITEM_MOD_DEFENSE_SKILL_RATING,10};
 assert((EvaluateReward(&item,0,ITEM_MOD_AGILITY,2)==RewardFit{2,2}));
 item.ItemStat[0]={ITEM_MOD_INTELLECT,20};item.ItemStat[1]={ITEM_MOD_MANA_REGENERATION,10};
 assert((EvaluateReward(&item,0,ITEM_MOD_INTELLECT,4)==RewardFit{2,2}));
 assert((EvaluateReward(&item,0,ITEM_MOD_INTELLECT,8)==RewardFit{2,0}));
 item.ItemStat[1]={ITEM_MOD_SPELL_POWER,10};
 assert(EvaluateReward(&item,0,ITEM_MOD_INTELLECT,4)[1]==2);
 assert(EvaluateReward(&item,0,ITEM_MOD_INTELLECT,8)[1]==2);
 assert(EvaluateReward(&item,0,UINT32_MAX,0)[0]==1);
 item.StatsCount=0;item.RandomProperty=100;choices[100]={1,2,2,999};
 sItemRandomPropertiesStore.rows[1].Enchantment[0]=11;
 sItemRandomPropertiesStore.rows[2].Enchantment[0]=12;
 sSpellItemEnchantmentStore.rows[11]={{5,0,0},{ITEM_MOD_AGILITY,0,0},{10,0,0}};
 sSpellItemEnchantmentStore.rows[12]={{5,0,0},{ITEM_MOD_INTELLECT,0,0},{10,0,0}};
 assert((RewardAffixes(&item)==std::vector<int32>{1,2}));
 assert(EvaluateReward(&item,1,ITEM_MOD_AGILITY,8)[0]==2);
 assert(EvaluateReward(&item,2,ITEM_MOD_AGILITY,8)[0]==0);
 item.RandomProperty=1;assert((RewardAffixes(&item)==std::vector<int32>{1}));
 item.RandomProperty=0;item.RandomSuffix=200;choices[200]={3};
 sItemRandomSuffixStore.rows[3].Enchantment[0]=11;
 sItemRandomSuffixStore.rows[3].AllocationPct[0]=5000;
 assert((RewardAffixes(&item)==std::vector<int32>{-3}));
 assert(EvaluateReward(&item,-3,ITEM_MOD_AGILITY,8)[0]==2);
 factor=0;assert(EvaluateReward(&item,-3,ITEM_MOD_AGILITY,8)[0]==1);
 item.RandomProperty=1;assert(RewardAffixes(&item).empty());
 item.RandomProperty=0;item.RandomSuffix=999;assert(RewardAffixes(&item).empty());
 assert((EvaluateReward(&item,-999,ITEM_MOD_AGILITY,8)==RewardFit{}));
}

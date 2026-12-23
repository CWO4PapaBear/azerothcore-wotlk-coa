#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <utility>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using EnchantmentSlot=unsigned;
@COMBAT_ENUM@
enum{MAX_ENCHANTMENT_SLOT=6,SOCK_ENCHANTMENT_SLOT=2,SOCK_ENCHANTMENT_SLOT_2=3,SOCK_ENCHANTMENT_SLOT_3=4,PRISMATIC_ENCHANTMENT_SLOT=5,MAX_ITEM_ENCHANTMENT_EFFECTS=5,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2};
#define ASSERT(x) assert(x)
struct Item;struct Player;struct Session{unsigned updates=0;void SendItemEnchantTimeUpdate(unsigned,unsigned,unsigned,unsigned){++updates;}};
struct SpellItemEnchantmentEntry{unsigned EnchantmentCondition=0,requiredLevel=0,requiredSkill=0,requiredSkillValue=0;std::array<unsigned,3>spellid{};};struct Store{std::map<unsigned,SpellItemEnchantmentEntry>rows;auto const*LookupEntry(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}store;auto&sSpellItemEnchantmentStore=store;
struct ItemRandomSuffixEntry{unsigned Enchantment[5]{},AllocationPct[5]{};};struct SuffixStore{ItemRandomSuffixEntry const*LookupEntry(unsigned){return nullptr;}}sItemRandomSuffixStore;
struct EnchantDuration{Item*item;unsigned slot,leftduration;EnchantDuration(Item*i,unsigned s,unsigned n):item(i),slot(s),leftduration(n){}};using EnchantDurationList=std::list<EnchantDuration>;
struct Hooks{bool allowed=true;bool OnPlayerCanApplyEnchantment(Player*,Item*,unsigned,bool,bool,bool){return allowed;}}hooks,*sScriptMgr=&hooks;
struct Player{bool player=true,condition=true;unsigned level=80,skill=999;Session session;std::array<int,32>ratings{};std::set<std::pair<unsigned,unsigned>>auras;EnchantDurationList m_enchantDuration;unsigned GetGUID(){return 7;}Session*GetSession(){return &session;}bool IsPlayer(){return player;}Player*ToPlayer(){return player?this:nullptr;}unsigned GetLevel(){return level;}unsigned GetSkillValue(unsigned){return skill;}bool EnchantmentFitsRequirements(unsigned,int){return condition;}void ApplyEnchantmentInternal(Item*,unsigned,bool,bool,bool,bool);void ApplyEnchantment(Item*item,unsigned slot,bool apply,bool duration=false){ApplyEnchantmentInternal(item,slot,apply,duration,false,true);}void CastSpell(Player*,unsigned,bool,Item*);void CastCustomSpell(Player*,unsigned,int*,int*,int*,bool,Item*){assert(false);}void RemoveAurasDueToItemSpell(unsigned spell,unsigned item){auras.erase({spell,item});}void ApplyRatingMod(unsigned index,int amount,bool apply){ratings.at(index)+=apply?amount:-amount;}void UpdateEnchantTime(uint32);void AddEnchantmentDurations(Item*);void RemoveEnchantmentDurations(Item*);void RemoveEnchantmentDurationsReferences(Item*);void AddEnchantmentDuration(Item*,EnchantmentSlot,uint32);};
struct Item{unsigned guid=100,enchant=0,stored=7200000;bool equipped=true,broken=false;struct Template{struct Slot{unsigned Color=1;};Slot Socket[3];}info;bool IsEquipped(){return equipped;}bool IsBroken(){return broken;}Template const*GetTemplate(){return &info;}unsigned GetEnchantmentId(unsigned slot){return slot==1?enchant:0;}unsigned GetEnchantmentDuration(unsigned){return stored;}void SetEnchantmentDuration(unsigned,unsigned n,Player*){stored=n;}unsigned GetGUID(){return guid;}int GetItemRandomPropertyId(){return 0;}unsigned GetItemSuffixFactor(){return 0;}void ClearEnchantment(unsigned){enchant=0;stored=0;}};
void Player::CastSpell(Player*,unsigned spell,bool,Item*item){auras.insert({spell,item->guid});}
void Player::ApplyEnchantmentInternal(Item*item,EnchantmentSlot slot,bool apply,bool apply_dur,bool ignore_condition,bool notify){@GUARD@ if (item->IsBroken())
 {
  return;
 }
 unsigned enchant_spell_id=pEnchant->spellid[0];@FRAGMENT@}
using Unit=Player;
struct AuraApplication{Player*target;Player*GetTarget()const{return target;}};
struct AuraEffect{int amount;unsigned GetMiscValue()const{return 1u<<19;}int GetAmount()const{return amount;}void HandleModRating(AuraApplication const*,uint8,bool)const;};
@FUNCTIONS@
@RATING@
void Check(unsigned enchant,unsigned passive,int rating){Player p;Item first,second;first.enchant=second.enchant=enchant;second.guid=200;p.ApplyEnchantment(&first,1,true);p.ApplyEnchantment(&first,1,true);assert(p.auras.size()==1&&p.auras.contains({passive,100}));p.ApplyEnchantment(&second,1,true);assert(p.auras.size()==2);p.ApplyEnchantment(&first,1,false);assert(p.auras.size()==1&&p.auras.contains({passive,200}));p.ApplyEnchantment(&first,1,true);p.AddEnchantmentDurations(&first);assert(p.m_enchantDuration.size()==1);p.UpdateEnchantTime(7199999);assert(p.m_enchantDuration.front().leftduration==1&&first.enchant==enchant);p.AddEnchantmentDuration(&second,1,10);p.UpdateEnchantTime(1);assert(first.enchant==0&&p.m_enchantDuration.size()==1&&p.auras.contains({passive,200})&&!p.auras.contains({passive,100}));p.UpdateEnchantTime(9);assert(!second.enchant&&p.m_enchantDuration.empty()&&p.auras.empty());
 first.enchant=enchant;first.stored=7200000;p.AddEnchantmentDurations(&first);p.UpdateEnchantTime(1000);p.RemoveEnchantmentDurations(&first);assert(p.m_enchantDuration.empty()&&first.stored==7199000);p.AddEnchantmentDurations(&first);assert(p.m_enchantDuration.front().leftduration==7199000);p.AddEnchantmentDuration(&first,1,7200000);assert(p.m_enchantDuration.size()==1&&p.m_enchantDuration.front().leftduration==7200000);p.RemoveEnchantmentDurationsReferences(&first);assert(p.m_enchantDuration.empty());p.AddEnchantmentDuration(nullptr,1,1);p.AddEnchantmentDuration(&first,MAX_ENCHANTMENT_SLOT,1);assert(p.m_enchantDuration.empty());
 first.equipped=false;p.ApplyEnchantment(&first,1,true);assert(p.auras.empty());first.equipped=true;first.broken=true;p.ApplyEnchantment(&first,1,true);assert(p.auras.empty());first.broken=false;hooks.allowed=false;p.ApplyEnchantment(&first,1,true);assert(p.auras.empty());hooks.allowed=true;
 auto&record=store.rows.at(enchant);auto saved=record;record.requiredLevel=81;p.ApplyEnchantment(&first,1,true);assert(p.auras.empty());record=saved;record.requiredSkill=1;record.requiredSkillValue=1000;p.ApplyEnchantment(&first,1,true);assert(p.auras.empty());record=saved;record.EnchantmentCondition=1;p.condition=false;p.ApplyEnchantment(&first,1,true);assert(p.auras.empty());record=saved;
 AuraEffect effect{rating};AuraApplication app{&p};effect.HandleModRating(&app,0,true);for (int value:p.ratings)assert(!value);effect.HandleModRating(&app,1,true);for (unsigned i=0;i<32;++i)assert(p.ratings[i]==(i==19?rating:0));effect.HandleModRating(&app,1,false);for (int value:p.ratings)assert(!value);p.player=false;effect.HandleModRating(&app,1,true);for (int value:p.ratings)assert(!value);
}
int main(){@SETUP@ @CASES@}

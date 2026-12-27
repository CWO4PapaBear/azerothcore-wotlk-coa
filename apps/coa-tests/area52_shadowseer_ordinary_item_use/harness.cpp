#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;
constexpr int MAX_ITEM_PROTO_SPELLS=5;
constexpr unsigned ITEM_LIMIT_CATEGORY_MODE_HAVE=0,MAX_ENCHANTMENT_SLOT=1,MAX_SPELL_ITEM_ENCHANTMENT_EFFECTS=3,ITEM_ENCHANTMENT_TYPE_USE_SPELL=1,ITEM_SPELLTRIGGER_ON_USE=0,TRIGGERED_NONE=0,TRIGGERED_FULL_MASK=1,TRIGGERED_IGNORE_CAST_ITEM=2,SPELLVALUE_BASE_POINT0=0,ITEM_CHANGED=1;using EnchantmentSlot=unsigned;
enum InventoryResult {EQUIP_ERR_OK,EQUIP_ERR_CANT_CARRY_MORE_OF_THIS,EQUIP_ERR_ALREADY_LOOTED,EQUIP_ERR_ITEM_CANT_BE_EQUIPPED,EQUIP_ERR_ITEM_MAX_LIMIT_CATEGORY_COUNT_EXCEEDED,EQUIP_ERR_NONE};enum SpellCastResult {SPELL_CAST_OK,SPELL_FAILED_NOT_READY,SPELL_FAILED_OTHER};
#define LOG_ERROR(...) ((void)0)
struct ObjectGuid {unsigned value=1;void Clear(){value=0;}bool operator==(ObjectGuid const&)const=default;};
struct _Spell {int SpellId=0;unsigned SpellTrigger=0;int SpellCharges=0;};
struct ItemTemplate {unsigned ItemId=0;int MaxCount=0;unsigned ItemLimitCategory=3,Stackable=1;std::array<_Spell,5> Spells{};};
struct Item {ItemTemplate const* proto;bool m_lootGenerated=false,removed=false,changed=false;ObjectGuid guid;std::array<int,5> charges{};explicit Item(ItemTemplate const* p):proto(p){for (unsigned i=0;i<5;++i)charges[i]=p->Spells[i].SpellCharges;}ItemTemplate const* GetTemplate()const{return proto;}ObjectGuid GetGUID()const{return guid;}unsigned GetEnchantmentId(unsigned){return 0;}int GetSpellCharges(unsigned i){return charges[i];}void SetSpellCharges(unsigned i,int n){charges[i]=n;}template<class T>void SetState(unsigned state,T*){assert(state==1);changed=true;}};
struct ItemLimitCategoryEntry {unsigned mode=0,maxCount=1;};struct LimitStore {bool present=true;ItemLimitCategoryEntry row;ItemLimitCategoryEntry const* LookupEntry(unsigned id){return id==3&&present?&row:nullptr;}}sItemLimitCategoryStore;
struct Objects {std::map<unsigned,ItemTemplate> items;ItemTemplate const* GetItemTemplate(unsigned id){auto i=items.find(id);return i==items.end()?nullptr:&i->second;}}objects;auto* sObjectMgr=&objects;
struct SpellInfo {unsigned Id=0;};struct Manager {std::map<unsigned,SpellInfo> spells;SpellInfo const* GetSpellInfo(unsigned id){auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}}manager;auto* sSpellMgr=&manager;
struct SpellItemEnchantmentEntry {unsigned ID=0;std::array<unsigned,3> type{},spellid{};};struct EnchantStore {SpellItemEnchantmentEntry const* LookupEntry(unsigned){return nullptr;}}sSpellItemEnchantmentStore;
struct SpellCastTargets {Item* item=nullptr;Item* GetItemTarget(){return item;}void SetItemTarget(Item* p){item=p;}};
struct Player {std::map<unsigned,unsigned> inventory;std::vector<unsigned> prepared;std::set<unsigned> cooldowns;Item* item=nullptr;bool reject=false,allow=true;unsigned errors=0,destroyed=0;bool cleared=false;bool IsPlayer(){return true;}Player* ToPlayer(){return this;}
 uint32 GetItemCount(unsigned id,bool,Item* exclude)const{auto i=inventory.find(id);return i==inventory.end()?0:i->second-unsigned(exclude&&exclude->proto->ItemId==id);}
 uint32 GetItemCountWithLimitCategory(unsigned category,Item* exclude)const{unsigned n=0;for (auto [id,count]:inventory)if (objects.items.at(id).ItemLimitCategory==category)n+=count;return n-unsigned(exclude&&exclude->proto->ItemLimitCategory==category);}
 bool HasSpellCooldown(unsigned id){return cooldowns.contains(id);}void SendEquipError(InventoryResult,Item*,void*){++errors;}Item* GetItemByGuid(ObjectGuid guid){return item&&!item->removed&&item->guid==guid?item:nullptr;}void DestroyItemCount(Item* p,uint32& count,bool update){assert(count==1&&update);p->removed=true;++destroyed;}
 InventoryResult CanTakeMoreSimilarItems(uint32,uint32,Item*,uint32* = nullptr,uint32* = nullptr)const;void CastItemUseSpell(Item*,SpellCastTargets const&,uint8,uint32);
};
struct Hooks {bool OnPlayerCanCastItemUseSpell(Player* p,Item*,SpellCastTargets const&,uint8,uint32){return p->allow;}}hooks;auto* sScriptMgr=&hooks;
struct Spell {Player* m_caster;SpellInfo const* info;unsigned trigger=0;Item* m_CastItem=nullptr;unsigned m_cast_count=0,m_glyphIndex=0;ObjectGuid m_castItemGUID;SpellCastTargets m_targets;Spell(Player* p,SpellInfo const* i,unsigned t):m_caster(p),info(i),trigger(t){}void SetSpellValue(unsigned,unsigned){}void InitExplicitTargets(SpellCastTargets const& t){m_targets=t;}SpellCastResult CheckCast(bool){return m_caster->reject?SPELL_FAILED_OTHER:SPELL_CAST_OK;}void SendCastResult(SpellCastResult){++m_caster->errors;}static void SendCastResult(Player* p,SpellInfo const*,unsigned,SpellCastResult){++p->errors;}bool HasTriggeredCastFlag(unsigned flag){return trigger&flag;}void TakeCastItem();void prepare(SpellCastTargets const*){m_caster->prepared.push_back(info->Id);TakeCastItem();m_caster->cleared=!m_CastItem&&!m_targets.GetItemTarget();delete this;}};
@UNIQUE@
@USE@
@CONSUME@
int main()
{
 @SETUP@
 std::vector<unsigned> ids={@IDS@};assert(ids.size()==13);
 for (unsigned id:ids)
 {
  Player p;uint32 missing=0,limited=0;assert(p.CanTakeMoreSimilarItems(id,1,nullptr,&missing,&limited)==EQUIP_ERR_OK);
  for (unsigned other:ids){p.inventory={{other,1}};assert(p.CanTakeMoreSimilarItems(id,1,nullptr,&missing,&limited)==(id==other?EQUIP_ERR_CANT_CARRY_MORE_OF_THIS:EQUIP_ERR_OK));}p.inventory.clear();
  Item item(&objects.items.at(id));p.item=&item;SpellCastTargets targets;targets.item=&item;
  unsigned uses=unsigned(-item.proto->Spells[0].SpellCharges);assert(uses==1||uses==6);
  for (unsigned n=1;n<=uses;++n){p.prepared.clear();p.CastItemUseSpell(&item,targets,1,0);assert(p.prepared.size()==1&&p.prepared[0]==unsigned(item.proto->Spells[0].SpellId));assert(item.charges[0]==int(n)-int(uses)&&item.changed);assert(item.removed==(n==uses));assert(p.destroyed==unsigned(n==uses)&&p.cleared==(n==uses));}
  Item blocked(&objects.items.at(id));p.item=&blocked;targets.item=&blocked;p.prepared.clear();p.cooldowns={unsigned(blocked.proto->Spells[0].SpellId)};p.CastItemUseSpell(&blocked,targets,1,0);assert(p.prepared.empty()&&!blocked.removed);p.cooldowns.clear();p.reject=true;p.CastItemUseSpell(&blocked,targets,1,0);assert(p.prepared.empty()&&!blocked.removed);p.reject=false;p.allow=false;p.CastItemUseSpell(&blocked,targets,1,0);assert(p.prepared.empty()&&!blocked.removed);
  Spell triggered(&p,manager.GetSpellInfo(unsigned(blocked.proto->Spells[0].SpellId)),TRIGGERED_IGNORE_CAST_ITEM);triggered.m_CastItem=&blocked;triggered.TakeCastItem();assert(!blocked.removed&&blocked.charges[0]==blocked.proto->Spells[0].SpellCharges);
 }
}

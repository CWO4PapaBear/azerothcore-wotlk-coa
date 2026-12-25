#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=std::uint32_t;using SpellEffIndex=unsigned;using WeaponAttackType=int;
enum{SPELL_EFFECT_HANDLE_HIT_TARGET=1,SPELLFAMILY_SHAMAN=11,BASE_ATTACK=0,OFF_ATTACK=1,TRIGGERED_FULL_MASK=1,TEMP_ENCHANTMENT_SLOT=1};
#define LOG_ERROR(...)
#define LOG_GM(...)
struct SpellInfo{unsigned Id=0,SpellFamilyName=5;std::array<unsigned,3>SpellFamilyFlags{};struct Effect{unsigned MiscValue=0;};std::array<Effect,3>Effects;};
struct Manager{std::map<unsigned,SpellInfo>rows;unsigned GetSpellTwinSource(unsigned id){return id;}unsigned GetFirstSpellInChain(unsigned id){return rows.contains(id)?51730:id;}SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
struct SpellItemEnchantmentEntry{unsigned charges=0;};struct Store{std::map<unsigned,SpellItemEnchantmentEntry>rows;auto const*LookupEntry(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}store;auto& sSpellItemEnchantmentStore=store;
struct Item;struct Session{bool HasPermission(unsigned){return false;}};namespace rbac{enum{RBAC_PERM_LOG_GM_TRADE=1};}
struct Player{bool area=true,player=true;unsigned id=7;std::vector<unsigned>events;bool IsPlayer()const{return player;}Player*ToPlayer(){return player?this:nullptr;}unsigned GetGUID()const{return id;}Item*GetWeaponForAttack(int){return nullptr;}void ApplyEnchantment(Item*,unsigned,bool apply){events.push_back(apply?3:1);}Session*GetSession(){static Session session;return &session;}void RemoveTradeableItem(Item*){events.push_back(4);}};
namespace AscensionFreePick{bool Applies(Player const*p){return p&&p->area;}}
struct Item{Player*owner=nullptr;unsigned enchant=0,duration=0,charges=0,caster=0;Player*GetOwner(){return owner;}bool IsFitToSpellRequirements(SpellInfo const*){return false;}void SetEnchantment(unsigned,unsigned id,unsigned ms,unsigned uses,unsigned guid){owner->events.push_back(2);enchant=id;duration=ms;charges=uses;caster=guid;}void ClearSoulboundTradeable(Player*p){assert(p==owner);owner->events.push_back(5);}};
struct SpellCastTargets{void SetItemTarget(Item*){}};
struct Spell{Player*m_caster=nullptr;SpellInfo const*m_spellInfo=nullptr;Item*itemTarget=nullptr;unsigned effectHandleMode=1;int damage=0;Spell()=default;Spell(Player*p,SpellInfo const*s,unsigned):m_caster(p),m_spellInfo(s){}void prepare(SpellCastTargets*){assert(false);}void EffectEnchantItemTmp(SpellEffIndex);};
@HANDLER@
void Check(unsigned id,unsigned enchant,unsigned charges){for (bool area:{false,true})for (bool trade:{false,true}){Player caster,owner;caster.area=area;owner.id=9;Item item;item.owner=trade?&owner:&caster;Spell cast;cast.m_caster=&caster;cast.m_spellInfo=manager.GetSpellInfo(id);cast.itemTarget=&item;cast.EffectEnchantItemTmp(0);assert(item.enchant==enchant&&item.duration==(area?7200000u:1800000u)&&item.charges==charges&&item.caster==7);assert(item.owner->events==std::vector<unsigned>({1,2,3,4,5}));
 item.owner->events.clear();cast.effectHandleMode=0;cast.EffectEnchantItemTmp(0);assert(item.owner->events.empty());cast.effectHandleMode=1;caster.player=false;cast.EffectEnchantItemTmp(0);assert(item.owner->events.empty());caster.player=true;cast.itemTarget=nullptr;cast.EffectEnchantItemTmp(0);assert(item.owner->events.empty());cast.itemTarget=&item;item.owner=nullptr;cast.EffectEnchantItemTmp(0);assert(owner.events.empty()&&caster.events.empty());item.owner=&owner;auto broken=*cast.m_spellInfo;broken.Effects[0].MiscValue=0;cast.m_spellInfo=&broken;cast.EffectEnchantItemTmp(0);assert(owner.events.empty());broken.Effects[0].MiscValue=999999;cast.EffectEnchantItemTmp(0);assert(owner.events.empty());}}
int main(){@SETUP@ @CASES@}

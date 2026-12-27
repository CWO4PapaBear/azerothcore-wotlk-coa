#include <algorithm>
#include <cassert>
#include <map>
#include <vector>
#include "AscensionWhiteWalkerSupportRules.h"
using uint32=unsigned;using ObjectGuid=unsigned;using EnchantmentSlot=int;
constexpr unsigned TEMP_ENCHANTMENT_SLOT=0,TRIGGERED_FULL_MASK=0x7FFFF,SPELLFAMILY_SHAMAN=11;
bool Area52Enabled=true;
struct Unit{};struct Aura{unsigned item=0;unsigned GetCastItemGUID(){return item;}};struct App{Aura aura;Aura*GetBase(){return &aura;}};
struct Item{unsigned enchant=2,guid=7;unsigned GetEnchantmentId(unsigned){return enchant;}unsigned GetGUID(){return guid;}};
struct SpellInfo{unsigned Id=0,SpellFamilyName=11;};
struct Player:Unit{bool area=true;unsigned casts=0,enemyCasts=0;std::multimap<unsigned,App*>applied;auto const&GetAppliedAuras(){return applied;}void RemoveAurasDueToItemSpell(unsigned helper,unsigned item){for(auto i=applied.lower_bound(helper);i!=applied.upper_bound(helper);)if(i->second->aura.item==item){delete i->second;i=applied.erase(i);}else ++i;}void CastSpell(Unit*target,unsigned helper,unsigned flags,Item*item){assert(flags==TRIGGERED_FULL_MASK&&item);++casts;if(target!=this){++enemyCasts;return;}applied.emplace(helper,new App{{item->GetGUID()}});}bool Has(unsigned helper,unsigned item){auto range=applied.equal_range(helper);return std::any_of(range.first,range.second,[&](auto const&v){return v.second->aura.item==item;});}~Player(){for(auto const&v:applied)delete v.second;}};
struct PlayerScript{PlayerScript(char const*){}virtual~PlayerScript()=default;virtual bool OnPlayerCanApplyEnchantment(Player*,Item*,EnchantmentSlot,bool,bool,bool){return true;}};
struct AllItemScript{AllItemScript(char const*){}virtual~AllItemScript()=default;virtual bool OnItemCombatSpell(Player*,Unit*,SpellInfo const*,Item*){return true;}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct Manager{unsigned GetFirstSpellInChain(unsigned id){using namespace AscensionWhiteWalkerSupport;for(unsigned i:{8033u,8038u,10456u,16355u,16356u,25500u,58794u,58795u,58796u})if(id==i)return 8033;return id;}unsigned GetSpellTwinSource(unsigned id){return id;}}manager,*sSpellMgr=&manager;
struct Spell{Player*p_caster;SpellInfo const*m_spellInfo;unsigned Duration(){@DURATION@ return duration;}};
@NATIVE@
void Run(unsigned id,unsigned rank){using namespace AscensionWhiteWalkerSupport;player_area52_frostbrand hook;item_area52_frostbrand combat;Player p;Item item{FrostbrandEnchantments[rank],7},other{FrostbrandEnchantments[rank],8};unsigned helper=FrostbrandDamageHelpers[rank];assert(hook.OnPlayerCanApplyEnchantment(&p,&item,0,true,false,false));assert(p.Has(helper,7)&&p.casts==1);hook.OnPlayerCanApplyEnchantment(&p,&item,0,true,false,false);assert(p.casts==1);hook.OnPlayerCanApplyEnchantment(&p,&other,0,true,false,false);assert(p.Has(helper,8)&&p.casts==2);hook.OnPlayerCanApplyEnchantment(&p,&item,0,false,false,false);assert(!p.Has(helper,7)&&p.Has(helper,8));hook.OnPlayerCanApplyEnchantment(&p,&other,0,false,false,false);assert(p.applied.empty());
 for(unsigned previous:FrostbrandDamageHelpers){p.applied.emplace(previous,new App{{7}});}hook.OnPlayerCanApplyEnchantment(&p,&item,0,true,false,false);assert(p.applied.size()==1&&p.Has(helper,7));hook.OnPlayerCanApplyEnchantment(&p,&item,0,false,false,false);
 unsigned count=p.casts;hook.OnPlayerCanApplyEnchantment(&p,&item,1,true,false,false);assert(p.casts==count);Area52Enabled=false;hook.OnPlayerCanApplyEnchantment(&p,&item,0,true,false,false);assert(p.casts==count);Area52Enabled=true;hook.OnPlayerCanApplyEnchantment(nullptr,&item,0,true,false,false);hook.OnPlayerCanApplyEnchantment(&p,nullptr,0,true,false,false);
 item.enchant=999999;hook.OnPlayerCanApplyEnchantment(&p,&item,0,true,false,false);assert(p.casts==count);item.enchant=FrostbrandEnchantments[rank];Unit enemy;SpellInfo attack{FrostbrandSlowHelpers[rank]};assert(combat.OnItemCombatSpell(&p,&enemy,&attack,&item));assert(p.casts==count);SpellInfo passive{helper};assert(combat.OnItemCombatSpell(&p,&enemy,&passive,&item));assert(p.enemyCasts==1);
 SpellInfo info{id,11};Spell spell{&p,&info};assert(spell.Duration()==7200);p.area=false;assert(spell.Duration()==1800);p.area=true;info.Id=8024;assert(spell.Duration()==1800);info.Id=51730;assert(spell.Duration()==7200);
}
int main(){@SETUP@}

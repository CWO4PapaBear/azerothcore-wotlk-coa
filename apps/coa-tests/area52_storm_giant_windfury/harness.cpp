#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;
enum WeaponAttackType{BASE_ATTACK,OFF_ATTACK,RANGED_ATTACK};
constexpr unsigned TEMP_ENCHANTMENT_SLOT=1,EQUIPMENT_SLOT_MAINHAND=15,EQUIPMENT_SLOT_OFFHAND=16,INVTYPE_2HWEAPON=17;
constexpr unsigned SPELL_SHAMAN_WINDFURY_WEAPON_R1=8232,SPELL_SHAMAN_WINDFURY_ATTACK_MH=25504,SPELL_SHAMAN_WINDFURY_ATTACK_OH=33750;
constexpr unsigned PROC_FLAG_DONE_MAINHAND_ATTACK=0x400000,PROC_FLAG_DONE_OFFHAND_ATTACK=0x800000,SPELLVALUE_BASE_POINT0=0,EFFECT_0=0,EFFECT_1=1;
struct Player;
struct Unit {bool controlled=false,creature=true;virtual ~Unit()=default;virtual Player*ToPlayer(){return nullptr;}bool IsControlledByPlayer()const{return controlled;}bool IsCreature()const{return creature;}};
struct ItemTemplate {unsigned InventoryType=13;};
struct Item {unsigned enchant=0,slot=15;bool equipped=true;ItemTemplate info;
 unsigned GetEnchantmentId(unsigned)const{return enchant;}unsigned GetSlot()const{return slot;}bool IsEquipped()const{return equipped;}ItemTemplate const*GetTemplate()const{return &info;}};
struct Effect {int MiscValue=0,amount=0;int CalcValue(Player*)const{return amount;}};
struct SpellInfo {unsigned Id=0;std::array<Effect,2>Effects;};
struct Manager {std::map<unsigned,SpellInfo>info;std::map<unsigned,unsigned>next;
 SpellInfo const*GetSpellInfo(unsigned id)const{auto i=info.find(id);return i==info.end()?nullptr:&i->second;}
 unsigned GetNextSpellInChain(unsigned id)const{auto i=next.find(id);return i==next.end()?0:i->second;}}manager,*sSpellMgr=&manager;
struct Aura {unsigned guid=0,stacks=0;unsigned GetCastItemGUID()const{return guid;}unsigned GetStackAmount()const{return stacks;}};
struct AuraEffect{};
struct Cast {unsigned spell;int amount;Unit*target;};
struct Player:Unit {bool area=true,zephyr=false;unsigned removed=0;std::map<unsigned,Item*>items;std::array<Item*,2>weapons{};std::array<unsigned,2>speed{2000,2000};std::vector<Cast>casts;Aura wrath;
 Player*ToPlayer()override{return this;}unsigned GetGUID()const{return 1;}bool HasAura(unsigned)const{return zephyr;}
 Aura*GetAura(unsigned,unsigned){return wrath.stacks?&wrath:nullptr;}void RemoveAurasDueToSpell(unsigned,unsigned){wrath.stacks=0;++removed;}
 Item*GetItemByGuid(unsigned guid){auto i=items.find(guid);return i==items.end()?nullptr:i->second;}
 static WeaponAttackType GetAttackBySlot(unsigned slot){return slot==15?BASE_ATTACK:slot==16?OFF_ATTACK:RANGED_ATTACK;}
 unsigned GetAttackTime(WeaponAttackType type)const{return speed[type];}
 Item*GetWeaponForAttack(WeaponAttackType type,bool){return weapons[type];}
 void CastCustomSpell(unsigned id,unsigned,int amount,Unit*target,bool,Item*,AuraEffect const*){casts.push_back({id,amount,target});}
};
namespace AscensionFreePick {bool Applies(Player const*p){return p&&p->area;}}
void ApplyArea52DesolateWindfury(Player*,Unit*){}
@HELPER@
struct ProcEventInfo {Unit*actor=nullptr,*target=nullptr;unsigned flags=0;Unit*GetActor(){return actor;}Unit*GetActionTarget(){return target;}unsigned GetTypeMask()const{return flags;}};
struct Probe {Aura aura;Player*owner=nullptr;bool prevented=false;Aura*GetAura(){return &aura;}Unit*GetTarget(){return owner;}void PreventDefaultAction(){prevented=true;}
@CHECK@
@PROC@
};
template<class T>T CalculatePct(T value,int amount){return value*amount/100;}
struct DamageProbe {Player*owner=nullptr;Unit*target=nullptr;Item*item=nullptr;int damage=100;
 Unit*GetCaster(){return owner;}Unit*GetHitUnit(){return target;}Item*GetCastItem(){return item;}int GetHitDamage(){return damage;}void SetHitDamage(int value){damage=value;}
@LOAD@
@HIT@
};
int main(){
 @SETUP@
 Player p;Unit target;Item item;Probe probe;probe.owner=&p;probe.aura.guid=7;p.items[7]=&item;ProcEventInfo event{&p,&target,0};
 for(unsigned rank:ranks)for(unsigned slot:{15u,16u})for(unsigned speed:{1000u,1800u,2600u,3600u}){
  item.slot=slot;item.enchant=manager.info[rank].Effects[0].MiscValue;p.speed={speed,speed};
  event.flags=slot==15?PROC_FLAG_DONE_MAINHAND_ATTACK:PROC_FLAG_DONE_OFFHAND_ATTACK;
  assert(probe.CheckProc(event));p.casts.clear();probe.HandleProc(nullptr,event);assert(probe.prevented&&p.casts.size()==2);
  for(auto c:p.casts){assert(c.target==&target&&c.spell==(slot==15?25504u:33750u));assert(c.amount==int(manager.info[rank].Effects[1].amount*speed/14000.f));}
 }
 item.enchant=999999;assert(!probe.CheckProc(event));p.area=false;assert(probe.CheckProc(event));p.casts.clear();probe.HandleProc(nullptr,event);assert(p.casts[0].amount==int(46*p.speed[OFF_ATTACK]/1000.f));p.area=true;
 item.enchant=283;item.equipped=false;assert(!probe.CheckProc(event));item.equipped=true;item.slot=0;assert(!probe.CheckProc(event));item.slot=15;event.flags=PROC_FLAG_DONE_OFFHAND_ATTACK;assert(!probe.CheckProc(event));event.flags=PROC_FLAG_DONE_MAINHAND_ATTACK;
 probe.aura.guid=999;assert(!probe.CheckProc(event));probe.aura.guid=7;event.actor=&target;assert(!probe.CheckProc(event));event.actor=&p;
 p.zephyr=true;p.wrath.stacks=10;p.casts.clear();probe.HandleProc(nullptr,event);assert(p.casts.size()==4&&p.removed==1);p.zephyr=false;
 DamageProbe hit;hit.owner=&p;hit.target=&target;hit.item=&item;assert(hit.Load());
 item.info.InventoryType=17;target.controlled=false;hit.HandleHit();assert(hit.damage==130);
 Item other;p.weapons[OFF_ATTACK]=&other;hit.damage=100;hit.HandleHit();assert(hit.damage==100);
 target.controlled=true;hit.damage=100;hit.HandleHit();assert(hit.damage==80);
 item.info.InventoryType=13;hit.damage=100;hit.HandleHit();assert(hit.damage==100);
 item.info.InventoryType=17;hit.damage=0;hit.HandleHit();assert(!hit.damage);
 p.area=false;assert(!hit.Load());
}

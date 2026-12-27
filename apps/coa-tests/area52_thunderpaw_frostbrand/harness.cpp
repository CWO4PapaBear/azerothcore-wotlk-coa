#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <vector>
using uint32=unsigned;using uint8=unsigned char;using WeaponAttackType=int;using EnchantmentSlot=int;using EquipmentSlots=unsigned;using TriggerCastFlags=unsigned;
constexpr unsigned MAX_ITEM_SPELLS=5,MAX_ENCHANTMENT_SLOT=1,MAX_SPELL_ITEM_ENCHANTMENT_EFFECTS=3,TEMP_ENCHANTMENT_SLOT=0;
@CONSTANTS@
#define LOG_ERROR(...)
struct Unit{bool alive=true;bool IsAlive()const{return alive;}bool HasAura(unsigned,unsigned){return false;}};struct Item;
struct SpellInfo{unsigned Id=0,ProcChance=0;bool IsPositive()const{return false;}};
struct _Spell{unsigned SpellId=0,SpellTrigger=0;float SpellPPMRate=0;};
struct ItemTemplate{std::array<_Spell,5>Spells{};unsigned Class=ITEM_CLASS_WEAPON;};
struct Item{unsigned enchant=0,charges=0,clears=0;bool broken=false;ItemTemplate proto;bool IsBroken()const{return broken;}ItemTemplate const*GetTemplate()const{return &proto;}unsigned GetEnchantmentId(int){return enchant;}unsigned GetEnchantmentCharges(int){return charges;}void SetEnchantmentCharges(int,unsigned v){charges=v;}void ClearEnchantment(int){enchant=0;++clears;}};
struct SpellItemEnchantmentEntry{unsigned ID=0,requiredLevel=0,charges=0;std::array<unsigned,3>type{},spellid{},amount{};};
struct EnchantStore{std::map<unsigned,SpellItemEnchantmentEntry>rows;auto LookupEntry(unsigned i){auto it=rows.find(i);return it==rows.end()?nullptr:&it->second;}}sSpellItemEnchantmentStore;
struct SpellEnchantProcEntry{float PPMChance=8.8f;unsigned customChance=0,procEx=0,attributeMask=0;};
struct Manager{std::map<unsigned,SpellInfo>rows;SpellEnchantProcEntry entry;auto GetSpellEnchantProcEvent(unsigned){return &entry;}auto GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
struct Player;
struct Scripts{bool allow=true,cast=true;bool OnPlayerCanCastItemCombatSpell(Player*,Unit*,int,unsigned,unsigned,Item*,ItemTemplate const*){return allow;}bool OnCastItemCombatSpell(Player*,Unit*,SpellInfo const*,Item*){return cast;}}scripts,*sScriptMgr=&scripts;
bool roll=true;float lastChance=0;bool roll_chance_f(float chance){lastChance=chance;return roll;}
struct Player:Unit{unsigned level=80,speed=2500,casts=0,lastSpell=0,lastFlags=0,unapplies=0,form=5;bool canUse=true;std::map<unsigned,Item*>equipment;Item*GetItemByPos(unsigned,unsigned slot){auto i=equipment.find(slot);return i==equipment.end()?nullptr:i->second;}bool CanUseAttackType(int)const{return canUse;}unsigned GetShapeshiftForm()const{return form;}Unit*lastTarget=nullptr;bool HasAura(unsigned,unsigned){return false;}unsigned GetGUID()const{return 1;}unsigned GetLevel()const{return level;}unsigned GetAttackTime(int)const{return speed;}float GetWeaponProcChance()const{return 20;}Player*GetSpellModOwner()const{return const_cast<Player*>(this);}template<class T>void ApplySpellMod(unsigned,unsigned,T&){}bool FindCurrentSpellBySpellId(unsigned){return false;}void ApplyEnchantment(Item*,int,bool apply){assert(!apply);++unapplies;}void CastSpell(Unit*t,unsigned id,unsigned flags,Item*){++casts;lastSpell=id;lastTarget=t;lastFlags=flags;}void CastSpell(Unit*t,SpellInfo const*info,unsigned flags,Item*i){CastSpell(t,info->Id,flags,i);}float GetPPMProcChance(unsigned,float,SpellInfo const*)const;void CastItemCombatSpell(Unit*,int,unsigned,unsigned,Item*,ItemTemplate const*);void CastItemCombatSpell(Unit*,int,unsigned,unsigned);};
@NATIVE@
void Run(unsigned enchant,unsigned attack,unsigned required,unsigned charges,unsigned passive){
 auto&e=sSpellItemEnchantmentStore.rows[enchant];e.ID=enchant;e.requiredLevel=required;e.charges=charges;e.type={3,0,0};e.spellid={passive,0,0};manager.rows[attack]={attack};manager.rows[passive]={passive};Unit enemy;Item item;item.enchant=enchant;ItemTemplate proto;Player p;p.level=std::max(required,80u);scripts={};roll=true;
 p.CastItemCombatSpell(&enemy,0,PROC_FLAG_TAKEN_DAMAGE,1,&item,&proto);assert(!p.casts);
 e.type[1]=1;e.spellid[1]=attack;
 for(unsigned speed:{1000u,2000u,2500u,3500u}){p.speed=speed;p.casts=0;lastChance=0;p.CastItemCombatSpell(&enemy,0,PROC_FLAG_TAKEN_DAMAGE,1,&item,&proto);assert(p.casts==1&&p.lastSpell==attack&&p.lastTarget==&enemy&&p.lastFlags==(TRIGGERED_FULL_MASK&~TRIGGERED_IGNORE_SPELL_AND_CATEGORY_CD));assert(std::abs(lastChance-speed*8.8f/600.f)<.0001f);}
 p.casts=0;roll=false;p.CastItemCombatSpell(&enemy,0,PROC_FLAG_TAKEN_DAMAGE,1,&item,&proto);assert(!p.casts);roll=true;p.CastItemCombatSpell(&enemy,0,0,1,&item,&proto);assert(!p.casts);
 if (required){p.level=required-1;p.CastItemCombatSpell(&enemy,0,PROC_FLAG_TAKEN_DAMAGE,1,&item,&proto);assert(!p.casts);p.level=80;}
 scripts.allow=false;p.CastItemCombatSpell(&enemy,0,PROC_FLAG_TAKEN_DAMAGE,1,&item,&proto);assert(!p.casts);scripts.allow=true;
 item.charges=2;p.CastItemCombatSpell(&enemy,0,PROC_FLAG_TAKEN_DAMAGE,1,&item,&proto);assert(p.casts==1&&item.charges==1&&!item.clears);p.CastItemCombatSpell(&enemy,0,PROC_FLAG_TAKEN_DAMAGE,1,&item,&proto);assert(p.casts==2&&item.clears==1&&p.unapplies==1);
 assert(p.GetPPMProcChance(2500,0,&manager.rows[attack])==0);assert(p.GetPPMProcChance(2500,-1,&manager.rows[attack])==0);
 item.enchant=enchant;item.charges=0;p.equipment[EQUIPMENT_SLOT_MAINHAND]=&item;for(unsigned form:{0u,1u,5u,8u}){p.form=form;p.casts=0;p.CastItemCombatSpell(&enemy,BASE_ATTACK,PROC_FLAG_TAKEN_DAMAGE,1);assert(p.casts==1);p.casts=0;p.CastItemCombatSpell(&enemy,OFF_ATTACK,PROC_FLAG_TAKEN_DAMAGE,1);assert(!p.casts);}
 p.form=FORM_GHOSTWOLF;p.CastItemCombatSpell(&enemy,BASE_ATTACK,PROC_FLAG_TAKEN_DAMAGE,1);assert(!p.casts);p.form=5;p.canUse=false;p.CastItemCombatSpell(&enemy,BASE_ATTACK,PROC_FLAG_TAKEN_DAMAGE,1);assert(!p.casts);p.canUse=true;item.broken=true;p.CastItemCombatSpell(&enemy,BASE_ATTACK,PROC_FLAG_TAKEN_DAMAGE,1);assert(!p.casts);item.broken=false;enemy.alive=false;p.CastItemCombatSpell(&enemy,BASE_ATTACK,PROC_FLAG_TAKEN_DAMAGE,1);assert(!p.casts);enemy.alive=true;p.CastItemCombatSpell(&p,BASE_ATTACK,PROC_FLAG_TAKEN_DAMAGE,1);p.CastItemCombatSpell(nullptr,BASE_ATTACK,PROC_FLAG_TAKEN_DAMAGE,1);assert(!p.casts);
}
int main(){@SETUP@}

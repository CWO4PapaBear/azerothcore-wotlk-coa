from pathlib import Path
import csv,json,subprocess,tempfile,os
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
def block(marker):
 a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
scope=Path(os.environ['SHADOWSEER_SCOPE']);world=json.loads((scope/'ordinary-items-world-fixture.json').read_text())['item_template'];items={int(row[0]):dict(zip(world['columns'],row)) for row in world['rows']};records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());cases=[]
for row in queue:
 if row['key'] not in ['ability:2717','ability:2805']:continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields'];assert r[71]==24;item=r[107];assert item in items and not(int(items[item]['BagFamily'])&8192) and item not in [0,43307,43308,97751,1297306];cases.append(f'Run({id},{item},{r[80]+1},{items[item]["stackable"]});')
assert len(cases)==13
wallet=(root/'src/server/coa/Area52WalletPending.cpp').read_text();a=wallet.index('bool UsesSharedCurrency(');b=wallet.index('{',a)+1;n=1
while n:n+=(wallet[b]=='{')-(wallet[b]=='}');b+=1
wallet=wallet[a:b]
code=r'''
#include <algorithm>
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <vector>
#include <set>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using SpellEffIndex=int;using InventoryResult=int;using ItemPosCountVec=std::vector<uint32>;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,EQUIP_ERR_OK=0,EQUIP_ERR_ITEM_NOT_FOUND=1,EQUIP_ERR_INVENTORY_FULL=2,EQUIP_ERR_CANT_CARRY_MORE_OF_THIS=3,NULL_BAG=0,NULL_SLOT=0,ITEM_FIELD_CREATOR=1;
enum{SPELL_AV_MARK_WINNER=900001,SPELL_AV_MARK_LOSER,SPELL_WS_MARK_WINNER,SPELL_WS_MARK_LOSER,SPELL_WS_MARK_TIE,SPELL_AB_MARK_WINNER,SPELL_AB_MARK_LOSER,SPELL_WG_MARK_WINNER};
struct ItemTemplate{uint32 max=1;uint32 GetMaxStackSize()const{return max;}bool HasSignature()const{return false;}};
struct Item{ItemTemplate const* proto;ItemTemplate const* GetTemplate(){return proto;}void SetGuidValue(int,uint32){}};
struct Session{void KickPlayer(char const*){assert(false);}};struct Player{bool GetAccountWalletState()const{return true;}void RequireWalletRecovery(){assert(false);}Session*GetSession(){static Session session;return &session;}bool player=true,failStore=false;InventoryResult result=0;uint32 noSpace=0,stored=0,storeCalls=0,error=0,notified=0,skill=0;Item item{};bool IsPlayer(){return player;}Player* ToPlayer(){return player?this:nullptr;}bool HasAura(int){return false;}void SendEquipError(int e,void*,void*,uint32=0){error=e;}InventoryResult CanStoreNewItem(int,int,ItemPosCountVec&dest,uint32,uint32 n,uint32* no){*no=noSpace;dest.push_back(n-noSpace);return result;}Item* StoreNewItem(ItemPosCountVec const&dest,uint32,bool){++storeCalls;stored=dest[0];return failStore?nullptr:&item;}uint32 GetGUID(){return 1;}void SendNewItem(Item*,uint32 n,bool,bool){notified=n;}void UpdateCraftSkill(uint32){++skill;}};
namespace Area52::Wallet{bool IsCharacterSpecific(uint32){return false;}bool IsSharedItemCurrency(uint32){return false;}bool HoldPending(Player&){assert(false);return false;}enum class QueueResult{Queued};QueueResult QueueCurrency(Player&,uint32,int,uint32){assert(false);return QueueResult::Queued;}@WALLET@}
struct Manager{uint32 id=0;ItemTemplate item;ItemTemplate const* GetItemTemplate(uint32 n){return id==n?&item:nullptr;}}manager;Manager* sObjectMgr=&manager;
struct Scripts{int calls=0;void OnPlayerCreateItem(Player*,Item*,uint32){++calls;}}scripts;Scripts* sScriptMgr=&scripts;
bool CanCreatePerfectItem(Player*,uint32,float&,uint32&){return false;}bool canCreateExtraItems(Player*,uint32,float&,int32&){return false;}bool roll_chance_f(float){return false;}
struct Info{uint32 Id=0;struct Effect{uint32 ItemType=0;}Effects[3];};
struct Guid{bool IsEmpty()const{return true;}};struct Spell{std::set<uint32>m_walletItemRecipients;Guid m_castItemGUID;struct Reward{uint32 guid,item,number;bool self;};std::vector<Reward>m_walletItemRewards;void finish(bool){assert(false);}Player* unitTarget;Player* m_caster;Info const* m_spellInfo;int damage=1,effectHandleMode=1,logs=0;void ExecuteLogEffectCreateItem(int,uint32){++logs;}void DoCreateItem(uint8,uint32);void EffectCreateItem(SpellEffIndex);};
@METHODS@
void Run(uint32 spell,uint32 item,int amount,uint32 maximum){manager.id=item;manager.item.max=maximum;Info info;info.Id=spell;info.Effects[0].ItemType=item;Player p;p.item.proto=&manager.item;Spell s;s.unitTarget=&p;s.m_caster=&p;s.m_spellInfo=&info;s.damage=amount;s.EffectCreateItem(0);assert(p.stored==std::min(uint32(amount),maximum)&&p.notified==p.stored&&p.skill==1&&s.logs==1);p=Player{};p.item.proto=&manager.item;s.damage=1000;s.EffectCreateItem(0);assert(p.stored==maximum);for(int failure:{EQUIP_ERR_INVENTORY_FULL,EQUIP_ERR_CANT_CARRY_MORE_OF_THIS}){p=Player{};p.result=failure;p.noSpace=maximum;s.EffectCreateItem(0);assert(p.storeCalls==0&&p.skill==0&&p.notified==0);}p=Player{};p.item.proto=&manager.item;p.result=EQUIP_ERR_INVENTORY_FULL;p.noSpace=maximum>1?maximum-1:0;s.EffectCreateItem(0);assert(p.stored==1&&p.notified==1);p=Player{};p.failStore=true;s.EffectCreateItem(0);assert(p.error==EQUIP_ERR_ITEM_NOT_FOUND&&p.skill==0&&p.notified==0);p=Player{};p.player=false;s.EffectCreateItem(0);assert(p.storeCalls==0);s.unitTarget=nullptr;s.EffectCreateItem(0);}
int main(){@CASES@}
'''.replace('@WALLET@',wallet).replace('@METHODS@',block('void Spell::DoCreateItem(')+'\n'+block('void Spell::EffectCreateItem(')).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS13 current Soulstone/Spellstone ranks with captured currentSQL item templates and wallet BagFamily/exact currency exclusion; actual native UsesSharedCurrency executes; positive shared-currency settlement explicitly outofscope. Actual conjure ranks through full native EffectCreateItem/DoCreateItem: exact item identity/base count and stack cap, inventoryfull/unique rejection/partialcapacity, failedstore, target guards and delivery callback. Inventory admission/storage APIs adapters; perlevel input count calculation and drink/use outcomes separate.')

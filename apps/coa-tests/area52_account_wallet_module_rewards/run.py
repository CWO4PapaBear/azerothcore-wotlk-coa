from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
base=Path(os.environ.get('WALLET_MODULE_SOURCE',root))
source=(base/'modules/mod-coa-prestige/src/CoAPrestige.cpp').read_text()
prestige=source[source.index('    void GrantRewards('):source.index('    void MailItems(')]
source=(base/'modules/mod-coa-raid-difficulty/src/boss_world_custom_coa.cpp').read_text()
setis=source[source.index('    void GiveOrMail('):source.index('    struct boss_setis_coa')]
adapter=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>
using uint32=std::uint32_t;
constexpr uint32 NULL_BAG=0,NULL_SLOT=0,EQUIP_ERR_OK=0,MAIL_NORMAL=0,MAIL_STATIONERY_GM=0;
#define LOG_ERROR(...) ((void)0)
struct Player;
struct Transaction { bool valid=true; void Invalidate() {valid=false;} };
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct DB { int commits=0; CharacterDatabaseTransaction BeginTransaction(){return std::make_shared<Transaction>();} void CommitTransaction(CharacterDatabaseTransaction const&){++commits;} } CharacterDatabase;
struct Item { static int GenerateItemRandomPropertyId(uint32){return 0;} static Item* CreateItem(uint32,uint32,Player*){return new Item;} void SaveToDB(CharacterDatabaseTransaction const&){} };
struct ItemTemplate { uint32 GetMaxStackSize()const{return 20;} };
struct Obj {ItemTemplate item;ItemTemplate const* GetItemTemplate(uint32){return &item;} } manager;
auto sObjectMgr=&manager;
using ItemPosCountVec=std::vector<uint32>;
struct Session {bool kicked=false;void KickPlayer(char const*){kicked=true;}};
struct Guid {uint32 GetCounter()const{return 1;}};
struct Player {
 bool shared=true,reject=false,recovery=false;uint32 queued=0,physical=0,notices=0,grantCalls=0;Session session;Item item;
 uint32 CanStoreNewItem(uint32,uint32,ItemPosCountVec& dest,uint32,uint32 count,uint32* missing){*missing=0;dest.push_back(count);return 0;}
 Item* StoreNewItem(ItemPosCountVec const& dest,uint32,bool,int=0){for(auto n:dest)physical+=n;return &item;}
 void SendNewItem(Item*,uint32,bool,bool){++notices;}
 void RequireWalletRecovery(){recovery=true;}
 Session* GetSession(){return &session;} Guid GetGUID(){return {};}
 bool AddItem(uint32,uint32 count){++grantCalls;if(reject)return false;queued+=count;return true;}
};
struct RewardItem {uint32 item,count;};
struct MailReceiver { MailReceiver(Player*){} };
struct MailSender { MailSender(int,int,int){} };
struct MailDraft {MailDraft(char const*,char const*){} void AddItem(Item*){} void SendMailTo(CharacterDatabaseTransaction const&,MailReceiver const&,MailSender const&){} };
namespace Area52::Wallet {
 enum class QueueResult { Queued,Rejected };
 bool UsesSharedCurrency(Player const& p,uint32 item){return p.shared&&(item==975001||item==375250);}
 QueueResult QueueCurrency(Player& p,uint32,uint32,uint32 count){if(p.reject)return QueueResult::Rejected;p.queued+=count;return QueueResult::Queued;}
}
'''
tests=r'''
int main(){
 {Player p;std::vector<Item*> mail;auto tx=CharacterDatabase.BeginTransaction();GrantRewards(&p,{{375250,100000},{42,1}},mail,tx);assert(p.queued==100000&&p.physical==1&&tx->valid&&!p.recovery&&mail.empty());}
 {Player p;p.reject=true;std::vector<Item*> mail;auto tx=CharacterDatabase.BeginTransaction();GrantRewards(&p,{{375250,100000},{42,1}},mail,tx);assert(!p.queued&&!p.physical&&!tx->valid&&p.recovery&&p.session.kicked);}
 {Player p;p.shared=false;std::vector<Item*> mail;auto tx=CharacterDatabase.BeginTransaction();GrantRewards(&p,{{375250,10}},mail,tx);assert(!p.queued&&p.physical==10&&tx->valid);}
 {Player p;GiveOrMail(&p,975001,125);assert(p.queued==125&&!p.physical&&p.grantCalls==1);}
 {Player p;p.reject=true;GiveOrMail(&p,975001,125);assert(!p.queued&&!p.physical&&p.grantCalls==1);}
 {Player p;GiveOrMail(&p,42,2);assert(!p.queued&&p.physical==2&&!p.grantCalls);}
 {Player p;p.shared=false;GiveOrMail(&p,375250,250);assert(!p.queued&&p.physical==250&&!p.grantCalls);}
}
'''
with tempfile.TemporaryDirectory(prefix='wallet-module-rewards-') as d:
    p=Path(d);(p/'test.cpp').write_text(adapter+prestige+setis+tests)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-fsanitize=undefined',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS actual Prestige/Setis reward functions: shared currencies, equipment preservation, failure refuses physical duplicate, legacy routes unchanged.')
print('Adapter boundaries: wallet grant internals, database and Player persistence; actual transaction paths qualified separately.')

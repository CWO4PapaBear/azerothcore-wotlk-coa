#include <cassert>
#include <cstdint>
#include <limits>
#include <map>
#include <memory>
#include <mutex>
#include <optional>
#include <string>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using uint64=std::uint64_t;
constexpr uint32 MAX_MONEY_AMOUNT=2147483647,CONFIG_TRIAL_MONEY_CAP=1,SMSG_LOOT_MONEY_NOTIFY=1,ITEM_UNCHANGED=0,ITEM_CHANGED=1;
struct Guid{uint32 value=7;uint32 GetCounter()const{return value;}std::string ToString(){return "7";}static Guid Empty;};inline Guid Guid::Empty{0};
using ObjectGuid=Guid;
struct Transaction{std::vector<std::string> sql;template<class...T>void Append(char const*s,T const&...){sql.emplace_back(s);}};
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Database{CharacterDatabaseTransaction last;auto BeginTransaction(){last=std::make_shared<Transaction>();return last;}}CharacterDatabase;
inline uint64 walletGold=5000000000;inline bool flushed=true,appendOK=true,snapshotOK=true,sourceOK=true,committed=false,physicalOK=true;
inline unsigned commits=0,legacyCommits=0,notices=0,spawns=0,reports=0;
struct Session{bool trial=false;unsigned kicks=0;uint32 GetAccountId(){return 7;}bool IsTrialAccount(){return trial;}void KickPlayer(char const*){++kicks;}};
struct Item{uint32 entry=2589,count=2;Guid guid{101};uint32 GetEntry(){return entry;}uint32 GetCount(){return count;}Guid GetGUID(){return guid;}uint8 GetBagSlot(){return 0;}uint8 GetSlot(){return 1;}
 void DeleteFromInventoryDB(CharacterDatabaseTransaction const&t){t->Append("remove inventory");}int32 GetItemRandomPropertyId(){return 0;}uint32 GetItemSuffixFactor(){return 0;}uint8 GetState(){return 0;}void FSetState(uint8){}void SetOwnerGUID(Guid){}void SaveToDB(CharacterDatabaseTransaction const&t){t->Append("item escrow");}};
struct WorldPacket{WorldPacket(unsigned,unsigned){}template<class T>WorldPacket&operator<<(T){return *this;}};
struct Player{Session session;bool wallet=true,recovery=false;uint32 projection=MAX_MONEY_AMOUNT;unsigned success=0,removed=0,saves=0;
 auto GetAccountWalletState(){return wallet;}Session*GetSession(){return &session;}Guid GetGUID(){return {};}
 bool RequiresWalletRecovery(){return recovery;}void RequireWalletRecovery(){recovery=true;}uint32 GetMoney(){return projection;}
 bool ModifyMoney(int32 value){if(value<0&&projection<uint32(-value))return false;projection+=value;return true;}
 void SaveInventoryAndGoldToDB(CharacterDatabaseTransaction const&){++saves;}bool AppendInventoryAndGoldSnapshot(CharacterDatabaseTransaction const&){return snapshotOK;}
 void SendDirectMessage(WorldPacket*){assert(committed);++success;}uint32 GetMapId(){return 1;}uint32 GetPhaseMask(){return 1;}void*GetMap(){return nullptr;}
 void MoveItemFromInventory(uint8,uint8,bool){++removed;}};
struct Loot{uint32 gold=0;unsigned notifications=0;void NotifyMoneyRemoved(){assert(committed);++notifications;}};
struct GameObject{Loot loot;bool removed=false;void AddObjectToRemoveList(){assert(committed);removed=true;}};
struct ChatHandler{ChatHandler(Session*){}void SendSysMessage(char const*){}};
struct Realm{struct{uint32 Realm=52;}Id;}realm;
struct World{uint32 cap=0;uint32 getIntConfig(uint32){return cap;}}world;auto*sWorld=&world;
struct Scripts{int32 adjustment=0;void OnPlayerMoneyChanged(Player*,int32& value){value+=adjustment;}}scripts;auto*sScriptMgr=&scripts;
namespace Area52::Wallet{
using Amount=uint64;constexpr unsigned BazaarToken=975001;
enum class ReserveIntent{Spend,Transfer};struct ReserveRequest{ReserveIntent Intent=ReserveIntent::Spend;Amount BoundCredit=0,PhysicalDebit=0,PhysicalCredit=0;};
struct Mutation{unsigned Currency;Amount Debit,Credit;};struct Checkout{std::string Operation=std::string(32,'a');Mutation change{};ReserveRequest reserve;};
enum class CheckoutResult{Ready,Rejected};enum class SettlementResult{Committed,Rejected,Unresolved};
inline SettlementResult outcome=SettlementResult::Committed;inline bool prepareOK=true;
inline bool FlushPending(Player&){return flushed;}inline std::optional<Amount>ReadAvailableCurrency(Player&,unsigned){return walletGold;}
inline CheckoutResult PrepareSettlement(unsigned,unsigned,std::vector<Mutation> const& rows,Checkout& output,ReserveRequest reserve){
 auto c=rows[0];if(!prepareOK||c.Debit>walletGold||c.Credit>UINT64_MAX-(walletGold-c.Debit))return CheckoutResult::Rejected;output.change=c;output.reserve=reserve;return CheckoutResult::Ready;}
inline bool AppendCheckout(CharacterDatabaseTransaction const&,Checkout const&){return appendOK;}
inline SettlementResult CommitSettlement(CharacterDatabaseTransaction const&,Checkout const& c){++commits;if(outcome==SettlementResult::Committed&&sourceOK){walletGold=walletGold-c.change.Debit+c.change.Credit;committed=true;return outcome;}return sourceOK?outcome:SettlementResult::Rejected;}
inline bool RefreshGoldProjection(Player&p){p.projection=uint32(std::min(walletGold,uint64(MAX_MONEY_AMOUNT)));return true;}
inline void NotifyWalletChanged(Session&){assert(committed);++notices;}
inline bool AppendPhysicalOwnershipGuard(CharacterDatabaseTransaction const&,Checkout const& c){assert(c.reserve.Intent==ReserveIntent::Transfer);return physicalOK;}
}
namespace FelCommutation{inline void ReportLoss(Player*,uint32,uint32){assert(committed);++reports;}}
namespace Bloodforging{enum class Method{HighRiskDrop};inline void Convert(Item&,Method){}}
#define LOG_ERROR(...) do{}while(false)
#define LOG_INFO(...) do{}while(false)
using int64 = std::int64_t;
enum class CoAEconomyEvent { HighRiskClaim, HighRiskDrop };
struct CoAEconomyRow {
    CoAEconomyEvent event{};
    int64 gold{};
    uint32 source{}, otherGuid{}, itemEntry{}, itemGuid{}, itemCount{};
};
namespace CoAEconomyLog { inline void Queue(Player*, CoAEconomyRow const&) {} }
namespace HighRisk{
struct Position{void Relocate(Player*){}float GetPositionX(){return 0;}float GetPositionY(){return 0;}float GetPositionZ(){return 0;}float GetOrientation(){return 0;}};
struct StoredItem{uint32 guid,entry,count;int32 property;uint32 suffix;bool claimed;};
struct Chest{uint64 id=1;uint32 owner=7,map=1,phase=1,gold=100;bool goldQuarantined=false;Position position;std::map<uint8,StoredItem>items;bool Empty(){return gold==0&&items.empty();}};
inline Chest active;inline uint64 nextId=1;inline std::map<uint64,Chest>chests;inline std::mutex mutex;
inline bool Access(Player*p,GameObject*){return !p->recovery;}inline void Close(Player*,GameObject*){}inline Chest*Find(GameObject*){return &active;}inline bool LootAllowed(Player*,Chest const&){return true;}
inline void Commit(CharacterDatabaseTransaction const&){++legacyCommits;committed=true;}inline void Spawn(void*,Chest&){assert(committed);++spawns;}
}

#include <cassert>
#include <cstdint>
#include <functional>
#include <limits>
#include <memory>
#include <optional>
#include <set>
#include <string>
#include <vector>
#include <cmath>
using uint32=std::uint32_t;
struct ObjectGuid {uint32 value=0;uint32 GetCounter()const{return value;}explicit operator bool()const{return value!=0;}bool operator==(ObjectGuid const&)const=default;static ObjectGuid Empty;};
inline ObjectGuid ObjectGuid::Empty{};
struct AuctionEntry;struct Player;
struct Statement {template<class T>void SetData(int,T){}};
struct Transaction {unsigned writes=0;template<class... T>void Append(T const&...){++writes;}};
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
enum AuctionAction {AUCTION_SELL_ITEM,AUCTION_PLACE_BID,AUCTION_CANCEL};
enum AuctionError {ERR_AUCTION_DATABASE_ERROR,ERR_AUCTION_NOT_ENOUGHT_MONEY,ERR_AUCTION_HIGHER_BID,ERR_AUCTION_BID_INCREMENT,ERR_AUCTION_OK};
constexpr unsigned MAX_MONEY_AMOUNT=2147483647,CHAR_UPD_AUCTION_BID=1,RATE_AUCTION_CUT=1;
constexpr unsigned ACHIEVEMENT_CRITERIA_TYPE_HIGHEST_AUCTION_BID=1,AUCTION_CANCELED=1;
inline bool committed=false;inline unsigned published=0,actions=0,commits=0,notices=0,mailStages=0;
inline bool stageValid=true,appendValid=true,applies=true;
struct Session {unsigned account=7,kicks=0,success=0,errors=0;bool IsBot(){return false;}unsigned GetAccountId(){return account;}
 void KickPlayer(char const*){++kicks;}void SendAuctionCommandResult(unsigned,AuctionAction,AuctionError e,unsigned=0){if (e==ERR_AUCTION_OK){assert(committed);++success;}else ++errors;}};
struct Player {Session session;ObjectGuid guid{7};bool recovery=false;unsigned achievements=0;
 Session* GetSession(){return &session;}ObjectGuid GetGUID(){return guid;}bool RequiresWalletRecovery(){return recovery;}void RequireWalletRecovery(){recovery=true;}
 void UpdateAchievementCriteria(unsigned,unsigned){assert(committed);++achievements;}};
namespace AscensionFreePick {inline bool Applies(Player*){return applies;}inline bool Enabled(){return applies;}}
struct Item {};
struct HouseEntry {unsigned cutPercent=5;};
struct AuctionEntry {unsigned Id=1,houseId=7,item_template=2589,itemCount=1,bid=100,buyout=500,deposit=100,startbid=1;
 ObjectGuid item_guid{101},owner{9},bidder{8};long expire_time=1000;HouseEntry* auctionHouseEntry;
 unsigned GetAuctionOutBid(){return 5;}unsigned GetAuctionCut(){return bid/20;}
 void DeleteFromDB(CharacterDatabaseTransaction const& t){t->Append("delete auction");}
 std::string BuildAuctionMailSubject(unsigned){return {};}
 static std::string BuildAuctionMailBody(ObjectGuid,unsigned,unsigned,unsigned){return {};}};
struct AuctionHouseObject {unsigned removed=0;void RemoveAuction(AuctionEntry*){assert(committed);++removed;}};
struct MailReceiver {Player* player=nullptr;unsigned guid=0;MailReceiver(Player* p):player(p),guid(p->GetGUID().value){}MailReceiver(Player* p,unsigned g):player(p),guid(g){}};
struct MailSender {MailSender(AuctionEntry const*){}};
enum MailCheckMask {MAIL_CHECK_MASK_COPIED};
struct StagedMail {unsigned receiverGuidLow=0,delay=0;};
struct MailDraft {MailDraft(std::string={},std::string={}){}MailDraft& AddItem(Item*){return *this;}
 std::optional<StagedMail> StagePlayerMailTo(CharacterDatabaseTransaction const&,MailReceiver const& r,MailSender const&,MailCheckMask,unsigned d){++mailStages;if (!stageValid)return {};return StagedMail{r.guid,d};}
 void PublishStagedMail(StagedMail const&,Player*){assert(committed);++published;}
 void SendMailTo(CharacterDatabaseTransaction const&,MailReceiver const&,MailSender const&,MailCheckMask,unsigned){++published;}};
namespace ObjectAccessor {inline Player* connected=nullptr;inline Player* FindConnectedPlayer(ObjectGuid g){return connected&&connected->guid==g?connected:nullptr;}inline Player* FindPlayerByLowGUID(unsigned){return connected;}}
struct Field {unsigned value;template<class T>T Get(){return T(value);}};
struct Rows {Field field;Field* Fetch(){return &field;}};
struct Database {unsigned account=9,queries=0;bool available=true;Rows rows;Statement statement;
 auto BeginTransaction(){return std::make_shared<Transaction>();}Statement* GetPreparedStatement(unsigned){return &statement;}
 template<class...T>Rows* Query(char const* sql,T...){assert(std::string(sql).find("deleteInfos_Account")!=std::string::npos);++queries;rows.field.value=account;return available?&rows:nullptr;}};
inline Database CharacterDatabase;
struct Realm {struct{unsigned Realm=52;}Id;}realm;
namespace GameTime {inline auto GetGameTime(){struct Time{long count(){return 100;}};return Time{};}}
struct World {float rate=1;float getRate(unsigned){return rate;}}world;auto* sWorld=&world;
inline float CalculatePct(unsigned value,unsigned percentage){return float(value)*percentage/100;}
struct Scripts {unsigned successful=0,expired=0;int adjustment=0;void OnPlayerMoneyChanged(Player*,std::int32_t& value){value+=adjustment;}
 void OnAuctionSuccessful(AuctionHouseObject*,AuctionEntry*){assert(committed);++successful;}void OnAuctionExpire(AuctionHouseObject*,AuctionEntry*){assert(committed);++expired;}}scripts;auto* sScriptMgr=&scripts;
#define LOG_ERROR(...) do {} while(false)
namespace Area52::Wallet {
enum class CheckoutResult {Ready,Legacy,Rejected,Unavailable};enum class SettlementResult{Committed,Rejected,Unresolved};
struct ReserveRequest{};struct Mutation{unsigned Currency;std::uint64_t Debit,Credit;};
struct Checkout{std::string Operation=std::string(32,'a');};
inline CheckoutResult prepareResult=CheckoutResult::Ready;inline SettlementResult commitResult=SettlementResult::Committed;
inline bool acknowledgementLost=false;inline std::uint64_t lastDebit=0;
inline CheckoutResult PrepareSettlement(unsigned,unsigned,std::vector<Mutation>const& rows,Checkout&,ReserveRequest const& = {}){lastDebit=rows[0].Debit;return prepareResult;}
inline bool AppendCheckout(CharacterDatabaseTransaction const&,Checkout const&){return appendValid;}
inline SettlementResult CommitSettlement(CharacterDatabaseTransaction const&,Checkout const&){++commits;committed=commitResult==SettlementResult::Committed;return commitResult;}
inline void NotifyWalletChanged(Session&){assert(committed);++notices;}
class AuctionDelivery {
 struct Delivery{MailDraft Draft;StagedMail Mail;};std::vector<Delivery> _mail;std::vector<std::function<void()>> _actions;bool _valid=true;
 public:void Stage(CharacterDatabaseTransaction const&,MailDraft,MailReceiver const&,MailSender const&,MailCheckMask,unsigned);void Publish();
 void Fail(){_valid=false;}bool Valid()const{return _valid;}void AfterCommit(std::function<void()> f){_actions.push_back(std::move(f));}
};
inline void LogAction(Player&,AuctionEntry const&,char const*){assert(committed);}
}
struct Searcher {unsigned updates=0;void UpdateBid(AuctionEntry*){assert(committed);++updates;}};
struct AuctionManager {Item item;Searcher searcher;unsigned removed=0;bool missing=false;
 Item* GetAItem(ObjectGuid){return missing?nullptr:&item;}void RemoveAItem(ObjectGuid){assert(committed);++removed;}Searcher* GetAuctionHouseSearcher(){return &searcher;}
 void Mail(CharacterDatabaseTransaction const&t,Area52::Wallet::AuctionDelivery* d){d->Stage(t,MailDraft{},MailReceiver(nullptr,9),MailSender(nullptr),MAIL_CHECK_MASK_COPIED,3600);d->AfterCommit([]{assert(committed);++actions;});}
 void SendAuctionOutbiddedMail(AuctionEntry*,unsigned,Player*,CharacterDatabaseTransaction const&t,bool,bool,Area52::Wallet::AuctionDelivery*d){Mail(t,d);}
 void SendAuctionSalePendingMail(AuctionEntry*,CharacterDatabaseTransaction const&t,bool,Area52::Wallet::AuctionDelivery*d){Mail(t,d);}
 void SendAuctionSuccessfulMail(AuctionEntry*,CharacterDatabaseTransaction const&t,bool,bool,bool,Area52::Wallet::AuctionDelivery*d){Mail(t,d);}
 void SendAuctionWonMail(AuctionEntry*,CharacterDatabaseTransaction const&t,bool,bool,bool,Area52::Wallet::AuctionDelivery*d){Mail(t,d);}
 void SendAuctionCancelledToBidderMail(AuctionEntry*,CharacterDatabaseTransaction const&t,bool,Area52::Wallet::AuctionDelivery*d){Mail(t,d);}
 void SendAuctionExpiredMail(AuctionEntry*,CharacterDatabaseTransaction const&t,bool,bool,Area52::Wallet::AuctionDelivery*d){Mail(t,d);}
}manager;auto* sAuctionMgr=&manager;

#include <cassert>
#include <cstdint>
#include <ctime>
#include <map>
#include <memory>
#include <string>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;using int16=std::int16_t;
constexpr unsigned DAY=86400,MAIL_CHECK_MASK_RETURNED=2;
enum{CHAR_SEL_EXPIRED_MAIL,CHAR_SEL_EXPIRED_MAIL_ITEMS,CHAR_DEL_ITEM_INSTANCE,CHAR_DEL_MAIL_ITEM_BY_ID,CHAR_UPD_MAIL_RETURNED,CHAR_UPD_MAIL_ITEM_RECEIVER,CHAR_UPD_ITEM_OWNER,CHAR_DEL_MAIL_BY_ID};
struct CharacterDatabasePreparedStatement{int id;std::map<int,std::uint64_t>data;template<class T>void SetData(int index,T value){data[index]=std::uint64_t(value);}};
struct Transaction{bool valid=true;std::vector<std::unique_ptr<CharacterDatabasePreparedStatement>>sql;void Invalidate(){valid=false;}void Append(CharacterDatabasePreparedStatement*s){sql.emplace_back(s);}};
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Field{std::uint64_t value=0;std::string text;Field(std::uint64_t v):value(v){}template<std::size_t N>Field(char const(&s)[N]):text(s){}template<class T>T Get(){if constexpr(std::is_same_v<T,std::string>)return text;else return T(value);}};
struct Rows{std::vector<std::vector<Field>>rows;unsigned index=0;Field*Fetch(){return rows[index].data();}bool NextRow(){return ++index<rows.size();}};
using PreparedQueryResult=std::shared_ptr<Rows>;
inline bool committed=false;inline unsigned commits=0,legacy=0,returned=0,deleted=0;
struct Database{PreparedQueryResult mails,items,ownership;CharacterDatabaseTransaction last;
 auto BeginTransaction(){last=std::make_shared<Transaction>();return last;}
 auto*GetPreparedStatement(int id){return new CharacterDatabasePreparedStatement{id,{}};}
 PreparedQueryResult Query(CharacterDatabasePreparedStatement*s){auto id=s->id;delete s;return id==CHAR_SEL_EXPIRED_MAIL?mails:items;}
 template<class...T>PreparedQueryResult Query(char const*sql,T...){assert(std::string(sql).find("deleteInfos_Account")!=std::string::npos);return ownership;}
 void CommitTransaction(CharacterDatabaseTransaction const&t){assert(t->valid);++legacy;committed=true;}}CharacterDatabase;
struct MailItemInfo{uint32 item_guid=0,item_template=0;};using MailItemInfoVec=std::vector<MailItemInfo>;
struct Mail{uint32 messageID=0,sender=0,receiver=0;uint8 messageType=0,stationery=0,checked=0;int16 mailTemplateId=0;time_t expire_time=0,deliver_time=0;MailItemInfoVec items;
 bool IsSentByPlayer(){return messageType==0;}bool IsSentByGM(){return stationery==61;}bool IsCODPayment(){return checked==8;}bool IsReturnedMail(){return checked==2;}};
struct Player{};namespace ObjectAccessor{inline Player*online=nullptr;inline Player*FindPlayerByLowGUID(uint32){return online;}}
struct Realm{struct{unsigned Realm=52;}Id;}realm;
inline unsigned getMSTime(){return 0;}
namespace GameTime{inline auto GetGameTime(){struct Time{long count(){return 1000;}};return Time{};}}
#define LOG_INFO(...) do{}while(false)
namespace Area52::Wallet{
using Amount=std::uint64_t;enum class ReserveIntent{Spend,Transfer,ClaimEscrow,Deletion};struct ReserveRequest{ReserveIntent Intent=ReserveIntent::Spend;Amount BoundCredit=0,PhysicalDebit=0,PhysicalCredit=0;};
enum class CheckoutResult{Ready,Legacy,Rejected,Unavailable};enum class SettlementResult{Committed,Rejected,Unresolved};
struct Checkout{ReserveRequest request;};struct Mutation{unsigned Currency;Amount Debit,Credit;};
inline ReserveRequest last;inline unsigned account=0;inline bool append=true,guard=true;inline CheckoutResult prepared=CheckoutResult::Ready;inline SettlementResult outcome=SettlementResult::Committed;
inline CheckoutResult PrepareSettlement(unsigned realm,unsigned a,std::vector<Mutation>const&mutations,Checkout&c,ReserveRequest request){assert(realm==52&&mutations.size()==1&&!mutations[0].Debit&&!mutations[0].Credit);account=a;last=c.request=request;return prepared;}
inline bool AppendCheckout(CharacterDatabaseTransaction const&,Checkout const&){return append;}
inline bool AppendPhysicalOwnershipGuard(CharacterDatabaseTransaction const&,Checkout const&){return guard;}
inline SettlementResult CommitSettlement(CharacterDatabaseTransaction const&t,Checkout const&){assert(t->valid);++commits;committed=outcome==SettlementResult::Committed;return outcome;}
}
struct MailMgr{void ReturnOrDeleteOldMails(bool);void OnMailReturned(unsigned receiver,unsigned sender){assert(committed&&receiver==9&&sender==8);++returned;}void OnMailDeleted(unsigned receiver){assert(committed&&receiver==9);++deleted;}};

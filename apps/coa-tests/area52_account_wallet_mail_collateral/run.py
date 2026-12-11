from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
stage=Path(os.environ['WALLET_BOUND_RESERVE_STAGE']).parent/'reserve-lifecycle-candidate' if 'WALLET_BOUND_RESERVE_STAGE' in os.environ else root/'src/server/game/Handlers'
s=(stage/'MailHandler.cpp').read_text();a=s.index('bool HandleWalletCollateralMail(');b=s.index('\n}\n}',a)+2;body=s[a:b]
source=r'''
#include <cassert>
#include <cstdint>
#include <memory>
#include <optional>
#include <string>
#include <vector>
using uint32=std::uint32_t;template<class T>using Optional=std::optional<T>;
constexpr int MAIL_RETURNED_TO_SENDER=0,MAIL_DELETED=1,MAIL_ERR_INTERNAL_ERROR=2,MAIL_OK=0,MAIL_NORMAL=0,CHAR_DEL_MAIL_BY_ID=0,CHAR_DEL_MAIL_ITEM_BY_ID=1;
inline bool shared=true,prepare=true,append=true,stageOk=true,guard=true,committed=false;inline int commitResult=0,published=0,deleted=0,removed=0,notifications=0,commits=0,errors=0;inline uint32 recipientAccount=8;
struct Statement{template<class T>void SetData(int,T){}};struct Tx{bool valid=true;void Invalidate(){valid=false;}void Append(Statement*p){delete p;}};using Transaction=std::shared_ptr<Tx>;
struct DB{Transaction BeginTransaction(){return std::make_shared<Tx>();}Statement*GetPreparedStatement(int){return new Statement;}}CharacterDatabase;
enum class HighGuid{Player};struct ObjectGuid{uint32 id;ObjectGuid(HighGuid,uint32 n):id(n){}uint32 GetCounter(){return id;}};
struct Item{uint32 entry=975001,count=5,id=9;uint32 GetEntry(){return entry;}uint32 GetCount(){return count;}ObjectGuid GetGUID(){return {HighGuid::Player,id};}static void DeleteFromDB(Transaction,uint32){++deleted;}};
struct Info{uint32 item_guid=9;};struct Mail{uint32 messageID=1,sender=2,receiver=3,money=0;int messageType=MAIL_NORMAL;std::string subject,body;std::vector<Info>items{{}};bool HasItems(){return !items.empty();}};
struct Session{bool kicked=false;uint32 GetAccountId(){return 7;}void KickPlayer(char const*){kicked=true;}};
struct Player{bool recovery=false,teleport=false;Session session;Item*item=new Item;
bool GetAccountWalletState(){return shared;}bool RequiresWalletRecovery(){return recovery;}bool IsBeingTeleportedFar(){return teleport;}void RequireWalletRecovery(){recovery=true;}
Session*GetSession(){return &session;}Item*GetMItem(uint32){return item;}void RemoveMItem(uint32){assert(committed);++removed;item=nullptr;}void RemoveMail(uint32){assert(committed);}ObjectGuid GetGUID(){return {HighGuid::Player,3};}
void SendMailResult(uint32,int,int error){if(error)++errors;else assert(committed);}};
namespace ObjectAccessor{Player*FindPlayerByLowGUID(uint32){return nullptr;}}
struct Cache{uint32 GetCharacterAccountIdByGuid(ObjectGuid){return recipientAccount;}}cache;auto*sCharacterCache=&cache;
struct StagedMail{};struct MailDraft{std::vector<Item*>items;MailDraft(std::string,std::string){}void AddItem(Item*p){items.push_back(p);}MailDraft&AddMoney(uint32){return *this;}
bool StageReturnToSender(Transaction,uint32,uint32,Optional<StagedMail>&o){if(stageOk)o=StagedMail{};return stageOk;}
void PublishStagedMail(StagedMail,Player*){assert(committed);++published;for(auto*p:items)delete p;items.clear();}};
struct MailManager{void OnMailDeleted(uint32){assert(committed);}}manager;auto*sMailMgr=&manager;
struct Realm{struct{uint32 Realm=52;}Id;}realm;
namespace Area52::Wallet{using Amount=std::uint64_t;constexpr uint32 BazaarToken=975001;enum class ReserveIntent{Spend,Transfer,ClaimEscrow,Deletion};struct ReserveRequest{ReserveIntent Intent=ReserveIntent::Spend;Amount BoundCredit=0,PhysicalDebit=0,PhysicalCredit=0;};inline ReserveRequest request;
struct Mutation{uint32 Currency,Debit,Credit;};struct Checkout{};enum class CheckoutResult{Ready,Rejected};enum class SettlementResult{Committed,Rejected,Unresolved};
CheckoutResult PrepareSettlement(uint32,uint32,std::vector<Mutation>m,Checkout&,ReserveRequest r){assert(m.size()==1&&!m[0].Currency&&!m[0].Credit&&!m[0].Debit);request=r;return prepare?CheckoutResult::Ready:CheckoutResult::Rejected;}
bool AppendCheckout(Transaction,Checkout&){return append;}bool AppendPhysicalOwnershipGuard(Transaction,Checkout&){return guard;}
SettlementResult CommitSettlement(Transaction t,Checkout&){assert(t->valid);++commits;committed=!commitResult;return static_cast<SettlementResult>(commitResult);}
void NotifyWalletChanged(Session&){assert(committed);++notifications;}}
'''+body+r'''
void reset(){shared=prepare=append=stageOk=guard=true;committed=false;commitResult=published=deleted=removed=notifications=commits=errors=0;recipientAccount=8;}
int main(){using namespace Area52::Wallet;
for(uint32 target:{0u,7u,8u}){reset();recipientAccount=target;Player p;auto*m=new Mail;assert(HandleWalletCollateralMail(&p,m,true));assert(commits==1&&removed==1&&notifications==1);assert(request.PhysicalDebit==(target==7?0:5));assert(request.Intent==(target==7?ReserveIntent::Spend:target==0?ReserveIntent::Deletion:ReserveIntent::Transfer));assert(published==(target?1:0));}
reset();{Player p;auto*m=new Mail;assert(HandleWalletCollateralMail(&p,m,false));assert(request.Intent==ReserveIntent::Deletion&&request.PhysicalDebit==5&&deleted==1&&!published);}
for(int f=0;f<6;++f){reset();Player p;auto*m=new Mail;if(f==0)prepare=false;if(f==1)append=false;if(f==2)stageOk=false;if(f==3)guard=false;if(f==4)commitResult=1;if(f==5)commitResult=2;assert(HandleWalletCollateralMail(&p,m,true));assert(!published&&!removed&&!notifications&&errors==1);if(f>=2)assert(p.recovery&&p.session.kicked);delete p.item;delete m;}
reset();shared=false;{Player p;auto*m=new Mail;assert(!HandleWalletCollateralMail(&p,m,true));assert(!commits);delete p.item;delete m;}
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory);(p/'test.cpp').write_text(source);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual collateral mail helper: foreign Transfer, same-account preservation, deletion/missing sender, no claim credit, deferred publication and failed/uncertain receipt recovery')

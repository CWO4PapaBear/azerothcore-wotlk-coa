#pragma once
#include <cassert>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>
inline bool area52=true,databaseReady=false,markerAvailable=true,migrated=false,requested=false;
inline unsigned queries=0,catalogLoads=0,preparations=0,refreshes=0,errors=0;
namespace AscensionFreePick{inline bool Enabled(){return area52;}template<class T>bool Applies(T*){return area52;}}
struct Config{template<class T>T GetOption(char const*,T){return T(requested);}};inline Config config;inline auto*sConfigMgr=&config;
struct Field{template<class T>T Get(){return T(migrated);}};
struct Rows{Field field;Field*Fetch(){return &field;}};
struct Database{Rows row;Rows*Query(char const*sql,unsigned realm){assert(databaseReady);assert(realm==52);assert(std::string(sql).find("area52_account_wallet_migration")!=std::string::npos);++queries;return markerAvailable?&row:nullptr;}};inline Database database;inline auto&CharacterDatabase=database;
struct Realm{struct{unsigned Realm=52;}Id;};inline Realm realm;
#define LOG_ERROR(...) do{++errors;}while(false)
struct WorldScript{WorldScript(char const*){}virtual~WorldScript()=default;virtual void OnStartup(){}virtual void OnAfterConfigLoad(bool){}};
namespace Area52::Wallet{
inline bool LoadCurrencyCatalog(){++catalogLoads;return true;}
struct PendingState{};struct Checkout{};struct Mutation{unsigned Currency,Debit,Credit;};enum class CheckoutResult{Legacy,Ready,Rejected,Unavailable};enum class QueueResult{Legacy,Ready,Rejected};
inline CheckoutResult prepareResult=CheckoutResult::Ready;
inline CheckoutResult PrepareSettlement(unsigned,unsigned,std::vector<Mutation>const&,Checkout&){++preparations;return prepareResult;}
}
struct Session{bool bot=false;bool IsBot(){return bot;}unsigned GetAccountId(){return 7;}};
struct Player{Session session;std::shared_ptr<Area52::Wallet::PendingState>state;Session*GetSession(){return &session;}auto&GetAccountWalletState(){return state;}};
namespace Area52::Wallet{inline void Project(Player&,Checkout const&){}inline bool RefreshNativeCurrencies(Player&){++refreshes;return true;}}

namespace Area52::Wallet {inline bool goldProjectionReady=true;inline unsigned goldProjections=0;inline bool RefreshGoldProjection(Player&){++goldProjections;return goldProjectionReady;}}

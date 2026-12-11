#include <functional>
#pragma once
#include "Area52WalletPending.h"
#include "Transaction.h"
#include <array>
#include <cassert>
#include <map>
#include <set>
#include <tuple>

constexpr std::uint32_t PLAYER_FIELD_COINAGE = 0;
constexpr std::uint32_t MAX_MONEY_AMOUNT = 2147483647;
constexpr int CONFIG_TRIAL_MONEY_CAP = 0;
constexpr int ACHIEVEMENT_CRITERIA_TYPE_HIGHEST_GOLD_VALUE_OWNED = 99;
constexpr int EQUIP_ERR_TOO_MUCH_GOLD = 1;
constexpr int EQUIP_ERR_NOT_ENOUGH_MONEY = 2;
constexpr int CHAR_SEL_A52_WALLET_BALANCES_SYNC = 1;

class Player;
struct WorldSession
{
    std::uint32_t Account = 0;
    bool Bot = false;
    bool Trial = false;
    Player* Owner = nullptr;
    int Kicks = 0;
    int Notifications = 0;
    std::uint32_t GetAccountId() const { return Account; }
    bool IsBot() const { return Bot; }
    bool IsTrialAccount() const { return Trial; }
    Player* GetPlayer() const { return Owner; }
    void KickPlayer(char const*) { ++Kicks; }
};

struct Player
{
    WorldSession Session;
    std::shared_ptr<Area52::Wallet::PendingState> State;
    bool Recovery = false;
    bool Applicable = true;
    bool SkipSave = false;
    bool SaveSucceeds = true;
    bool SaveAcknowledged = true;
    std::uint32_t Gold = 0;
    int Saves = 0;
    int Errors = 0;
    int GoldAchievements = 0;
    std::vector<std::uint32_t> GoldEvents;
    std::vector<std::uint32_t> AchievementGold;
    std::function<void(Player&, std::uint32_t)> OnMoneyChanged;
    void MoneyChanged(std::uint32_t value)
    {
        GoldEvents.push_back(value);
        if (OnMoneyChanged)
        {
            auto callback = OnMoneyChanged;
            callback(*this, value);
        }
    }
    void UpdateAchievementCriteria(int criterion)
    {
        assert(criterion == ACHIEVEMENT_CRITERIA_TYPE_HIGHEST_GOLD_VALUE_OWNED && Gold <= MAX_MONEY_AMOUNT);
        AchievementGold.push_back(Gold);
        ++GoldAchievements;
    }
    explicit Player(std::uint32_t account) { Session.Account = account; Session.Owner = this; }
    WorldSession* GetSession() const { return const_cast<WorldSession*>(&Session); }
    auto& GetAccountWalletState() { return State; }
    auto const& GetAccountWalletState() const { return State; }
    bool RequiresWalletRecovery() const { return Recovery; }
    void RequireWalletRecovery() { Recovery = true; }
    void SetUInt32Value(std::uint32_t field, std::uint32_t value) { assert(field == 0); Gold = value; }
    std::uint32_t GetUInt32Value(std::uint32_t field) const { assert(field == 0); return Gold; }
    void SendEquipError(int, void*, void*) { ++Errors; }
    void SaveToDB(bool, bool);
};

struct Config
{
    bool Enabled = true;
    template<class T> T GetOption(char const*, T) { return T(Enabled); }
};
inline Config ConfigValue;
inline Config* sConfigMgr = &ConfigValue;
namespace Area52::Wallet {inline bool RuntimeReady(){return true;} inline bool RuntimeEnabled(){return ConfigValue.Enabled;}}
struct World
{
    std::uint32_t TrialCap = 0;
    auto getIntConfig(int) const { return TrialCap; }
};
inline World WorldValue;
inline World* sWorld = &WorldValue;
struct Realm { struct { std::uint32_t Realm = 52; } Id; };
inline Realm realm;
struct Sessions
{
    std::map<std::uint32_t, WorldSession*> Values;
    WorldSession* FindSession(std::uint32_t account)
    {
        auto found = Values.find(account);
        return found == Values.end() ? nullptr : found->second;
    }
};
inline Sessions SessionsValue;
inline Sessions* sWorldSessionMgr = &SessionsValue;
namespace AscensionFreePick
{
inline bool Applies(Player const* player) { return player && player->Applicable; }
}

struct Field
{
    std::uint64_t Value = 0;
    template<class T> T Get() const { return T(Value); }
};
struct Rows
{
    std::vector<std::array<Field, 3>> Values;
    std::size_t Position = 0;
    Field* Fetch() { return Values[Position].data(); }
    bool NextRow() { return ++Position < Values.size(); }
};
struct Statement
{
    std::uint32_t Realm = 0, Account = 0;
    void SetData(int index, std::uint32_t value) { (index == 0 ? Realm : Account) = value; }
};
struct Database
{
    Statement Next;
    Statement* GetPreparedStatement(int) { Next = {}; return &Next; }
    std::shared_ptr<Rows> Query(Statement* statement);
};
inline Database CharacterDatabase;

namespace Fixture
{
using namespace Area52::Wallet;
using Identity = std::pair<std::uint32_t, std::uint32_t>;
inline std::map<Identity, BalanceSnapshot> Balances;
inline std::map<std::tuple<std::uint32_t, std::uint32_t, std::string>, std::vector<Mutation>> Receipts;
inline std::map<void*, std::vector<Checkout>> Appended;
inline std::map<Identity, int> SavedPlayers;
inline std::map<void*, Identity> PlayerSaves;
inline std::set<std::uint32_t> SharedItems{975001, 777, 778};
inline bool RejectAppend = false;
inline bool ReceiptUnavailable = false;
inline bool QueryUnavailable = false;
inline unsigned Operations = 0;
inline unsigned Commits = 0;

inline CharacterDatabaseTransaction Begin()
{
    auto transaction = std::make_shared<Transaction<CharacterDatabaseConnection>>();
    Appended[transaction.get()] = {};
    PlayerSaves.erase(transaction.get());
    return transaction;
}

inline bool Commit(CharacterDatabaseTransaction const& transaction, bool success = true, bool acknowledged = true)
{
    success = success && transaction->IsValid();
    auto next = Balances;
    auto receipts = Receipts;
    for (auto const& checkout : Appended[transaction.get()])
    {
        auto& balances = next[{checkout.Realm, checkout.Account}];
        auto key = std::make_tuple(checkout.Realm, checkout.Account, checkout.Operation);
        if (receipts.count(key))
            success = false;
        std::vector<Mutation> receipt;
        for (auto const& row : checkout.Plan.Rows)
        {
            auto before = balances.count(row.Change.Currency) ? balances.at(row.Change.Currency) : Balance{0, 0};
            if (before != row.Before)
                success = false;
            balances[row.Change.Currency] = row.After;
            receipt.push_back(row.Change);
        }
        receipts[key] = std::move(receipt);
    }
    if (success)
    {
        Balances = std::move(next);
        Receipts = std::move(receipts);
        if (PlayerSaves.count(transaction.get()))
            ++SavedPlayers[PlayerSaves.at(transaction.get())];
    }
    ++Commits;
    transaction->Complete(success && acknowledged);
    return success;
}

inline void Reset()
{
    Balances.clear(); Receipts.clear(); Appended.clear(); PlayerSaves.clear(); SavedPlayers.clear();
    SharedItems = {975001, 777, 778};
    RejectAppend = ReceiptUnavailable = QueryUnavailable = false;
    realm.Id.Realm = 52;
    ConfigValue.Enabled = true;
    WorldValue.TrialCap = 0;
    SessionsValue.Values.clear();
    Operations = Commits = 0;
}

inline void Seed(std::uint32_t account, Amount gold, std::uint32_t realmId = 52)
{
    Balances[{realmId, account}] = {{0, {gold, 0}}, {777, {10, 0}}, {778, {20, 0}}, {975001, {30, 0}}};
}
inline Amount Value(std::uint32_t account, std::uint32_t currency = 0, std::uint32_t realmId = 52)
{
    return Balances.at({realmId, account}).at(currency).Value;
}
}

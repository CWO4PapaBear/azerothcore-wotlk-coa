#include <algorithm>
#include <array>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <functional>
#include <future>
#include <iostream>
#include <map>
#include <memory>
#include <mutex>
#include <string>
#include <unordered_set>
#include <utility>
#include <variant>
#include <vector>
#include <unordered_map>
#include "Area52FeaturedOutfits.h"
#include "Area52DraftVanityRules.h"

using uint8 = std::uint8_t;
using uint16 = std::uint16_t;
using uint32 = std::uint32_t;
using TransactionFuture = std::future<bool>;
using namespace std::chrono_literals;

// ACTUAL_CONSTANTS
// ACTUAL_TRANSACTION_CALLBACK
// ACTUAL_INVOKE_CALLBACK
// ACTUAL_CALLBACK_PROCESSOR

enum CharacterDatabaseStatements
{
    CHAR_REP_APPEARANCE_OUTFIT,
    CHAR_DEL_APPEARANCE_OUTFIT
};

struct CharacterDatabasePreparedStatement
{
    CharacterDatabaseStatements id;
    uint32 guid = 0;
    std::string name;
    std::string appearances;

    void SetData(uint32, uint32 value) { guid = value; }
    void SetData(uint32 index, std::string const& value)
    {
        (index == 1 ? name : appearances) = value;
    }
};

struct Transaction
{
    std::unique_ptr<CharacterDatabasePreparedStatement> statement;
    void Append(CharacterDatabasePreparedStatement* value) { statement.reset(value); }
};

using CharacterDatabaseTransaction = std::shared_ptr<Transaction>;
using OutfitKey = std::pair<uint32, std::string>;
using StoredOutfits = std::map<OutfitKey, std::string>;

struct Database
{
    StoredOutfits persisted;
    uint32 queued = 0;
    uint32 transactions = 0;
    bool fail = false;
    bool hold = false;
    std::mutex mutex;
    std::condition_variable submitted;

    struct Job
    {
        CharacterDatabaseTransaction transaction;
        std::promise<bool> result;
    };
    std::deque<Job> jobs;

    void EscapeString(std::string&) { }

    template <typename... Args>
    void Execute(std::string const&, Args const&...) { ++queued; }

    CharacterDatabasePreparedStatement* GetPreparedStatement(CharacterDatabaseStatements id)
    {
        return new CharacterDatabasePreparedStatement{id, 0, {}, {}};
    }

    CharacterDatabaseTransaction BeginTransaction() { return std::make_shared<Transaction>(); }

    void CompleteNext(std::size_t index = 0)
    {
        Job job;
        {
            std::lock_guard lock(mutex);
            auto selected = jobs.begin() + index;
            job = std::move(*selected);
            jobs.erase(selected);
        }
        if (!fail)
        {
            auto const& statement = *job.transaction->statement;
            OutfitKey key{statement.guid, statement.name};
            if (statement.id == CHAR_REP_APPEARANCE_OUTFIT)
                persisted[key] = statement.appearances;
            else
                persisted.erase(key);
        }
        job.result.set_value(!fail);
    }

    TransactionCallback AsyncCommitTransaction(CharacterDatabaseTransaction const& transaction)
    {
        std::promise<bool> result;
        auto future = result.get_future();
        {
            std::lock_guard lock(mutex);
            ++transactions;
            jobs.push_back({transaction, std::move(result)});
        }
        submitted.notify_one();
        if (!hold)
            CompleteNext();
        return TransactionCallback(std::move(future));
    }
} CharacterDatabase;

struct WorldPacket
{
    uint16 opcode;
    std::vector<std::variant<std::string, uint32>> fields;
    std::size_t position = 0;

    WorldPacket(uint16 value = 0, uint32 = 0) : opcode(value) { }
    uint16 GetOpcode() const { return opcode; }

    WorldPacket& operator<<(char const* value) { fields.emplace_back(std::string(value)); return *this; }
    WorldPacket& operator<<(std::string const& value) { fields.emplace_back(value); return *this; }
    WorldPacket& operator<<(uint32 value) { fields.emplace_back(value); return *this; }

    template <typename T>
    WorldPacket& operator>>(T& value)
    {
        value = std::get<T>(fields.at(position++));
        return *this;
    }
};

struct Player;

struct WorldSession
{
    Player* player = nullptr;
    std::string response;
    StoredOutfits persistedAtResponse;
    std::map<std::string, std::vector<uint32>> outfitCollection;
    uint32 outfitCollectionPackets = 0;
    AsyncCallbackProcessor<TransactionCallback> callbacks;

    Player* GetPlayer() const { return player; }
    uint32 account = 1;
    uint32 GetAccountId() const { return account; }
    TransactionCallback& AddTransactionCallback(TransactionCallback&& callback)
    {
        return callbacks.AddCallback(std::move(callback));
    }

    void SendPacket(WorldPacket const* packet)
    {
        if (packet->GetOpcode() == SMSG_APPEARANCE_OUTFIT_INFO)
        {
            outfitCollection.clear();
            std::size_t index = 0;
            uint32 const count = std::get<uint32>(packet->fields.at(index++));
            for (uint32 i = 0; i < count; ++i)
            {
                auto const name = std::get<std::string>(packet->fields.at(index++));
                uint32 const appearances = std::get<uint32>(packet->fields.at(index++));
                auto& outfit = outfitCollection[name];
                for (uint32 j = 0; j < appearances; ++j)
                    outfit.push_back(std::get<uint32>(packet->fields.at(index++)));
            }
            ++outfitCollectionPackets;
            return;
        }
        response = std::get<std::string>(packet->fields.front());
        persistedAtResponse = CharacterDatabase.persisted;
    }
};

enum class HighGuid { Player };
struct ObjectGuid
{
    uint32 value = 0;
    template<HighGuid> static ObjectGuid Create(uint32 id) { return {id}; }
    uint32 GetCounter() const { return value; }
    bool operator==(ObjectGuid const&) const = default;
};

struct Player
{
    ObjectGuid guid{1};
    WorldSession session;

    Player() { session.player = this; }

    ObjectGuid GetGUID() const { return guid; }
    WorldSession* GetSession() { return &session; }
    Player* GetPet() { return nullptr; }
};

std::map<uint32, Player*> ConnectedPlayers;
namespace ObjectAccessor
{
Player* FindConnectedPlayer(ObjectGuid guid)
{
    auto found = ConnectedPlayers.find(guid.GetCounter());
    return found == ConnectedPlayers.end() ? nullptr : found->second;
}
}
namespace AscensionFreePick { bool Applies(Player*) { return true; } }

// ACTUAL_COLLECTION_STATE
// ACTUAL_PROGRESS_EVENT

struct ScriptMgr
{
    void OnPlayerCoAProgress(Player*, CoAProgressEvent, uint32) { }
} scriptMgr;

ScriptMgr* sScriptMgr = &scriptMgr;

std::shared_ptr<PlayerCollectionState> NewState()
{
    auto state = std::make_shared<PlayerCollectionState>();
    state->AccountId = 1;
    state->CollectedAppearances = {42, 99};
    return state;
}

bool ReceivesClientRequests(Player*) { return true; }

struct CollectionService
{
    std::mutex _stateMutex;
    std::unordered_map<uint32, std::shared_ptr<PlayerCollectionState>> _playerStates;
    std::unordered_map<uint32, std::shared_ptr<PlayerCollectionState>> _loginStates;
    std::mutex _packetMutex;
    std::map<uint32, std::deque<WorldPacket>> _pendingPackets;
    std::mutex _outfitMutex;
    std::unordered_set<uint32> _pendingOutfitCommits;
    AsyncCallbackProcessor<TransactionCallback> _outfitCallbacks;
    // ACTUAL_GET_STATE
    // ACTUAL_RECONCILE
    void PumpVanityCatalog() { }
    void SynchronizeDraftVanity(Player*) { }
    void GrantCompletedHeirloomCaches(Player*, PlayerCollectionState&) { }
    void RefreshIncarnation(Player*) { }
    static std::size_t ExpectedReplies(WorldPacket const&) { return 1; }
    void ProcessPendingAppearanceAdds(Player*, uint32) { }
    void ProcessPendingCompanionSpells(Player*, uint32) { }
    void ProcessCompanionLoot(Player*, uint32, bool = false) { }
    void RefreshCosmetics(Player*, PlayerCollectionState&) { }
    void RefreshIncarnationSpell(Player*) { }
    void HandleClientPacket(Player* player, WorldPacket& packet)
    {
        if (packet.GetOpcode() == CMSG_SAVE_APPEARANCE_OUTFIT)
            HandleSaveOutfit(player, packet);
        else if (packet.GetOpcode() == CMSG_DELETE_APPEARANCE_OUTFIT)
            HandleDeleteOutfit(player, packet);
    }

    // ACTUAL_SEND_RESULT
    // ACTUAL_SEND_COLLECTION
    // ACTUAL_VALID_NAME
    // ACTUAL_SAVE
    // ACTUAL_DELETE
    // ACTUAL_TAKE_CLIENT_PACKETS
    // ACTUAL_UPDATE
    // ACTUAL_PENDING_OUTFIT
    // ACTUAL_PROCESS_OUTFITS
};

void Require(bool condition, char const* message)
{
    if (!condition)
    {
        std::cerr << "FAIL: " << message << '\n';
        std::exit(1);
    }
}

int main()
{
    CollectionService service;
    Player first, alternate, other;
    first.guid.value = 11; alternate.guid.value = 12; other.guid.value = 21;
    other.session.account = 2;
    ConnectedPlayers = {{11, &first}, {12, &alternate}, {21, &other}};
    auto firstState = NewState(); auto alternateState = NewState(); auto otherState = NewState();
    otherState->AccountId = 2;
    service._playerStates = {{11, firstState}, {12, alternateState}, {21, otherState}};
    auto preparing = NewState(); service._loginStates[13] = preparing;
    CharacterDatabase.hold = true;
    auto save = [&](Player& player, std::string name, std::vector<uint32> ids)
    {
        WorldPacket packet(CMSG_SAVE_APPEARANCE_OUTFIT);
        packet << name << uint32(ids.size());
        for (auto id : ids) packet << id;
        service.HandleSaveOutfit(&player, packet);
    };
    auto erase = [&](Player& player, std::string name)
    {
        WorldPacket packet(CMSG_DELETE_APPEARANCE_OUTFIT); packet << name;
        service.HandleDeleteOutfit(&player, packet);
    };
    auto finish = [&]() { CharacterDatabase.CompleteNext(); service.ProcessOutfitCallbacks(); };
    save(first, "Knight's armor", {42, 0, 99});
    Require(first.session.response.empty() && !firstState->Outfits.contains("Knight's armor"), "no early ack or cache mutation");
    Require(service.HasPendingOutfitCommit(1) && !service.HasPendingOutfitCommit(2), "pending gate is account scoped");
    finish();
    Require(first.session.response == "SAVE_APPEARANCE_OUTFIT_OK", "save acknowledges after commit");
    Require(first.session.persistedAtResponse.at({1,"Knight's armor"}) == "42 0 99", "account write is durable before acknowledgement");
    Require(firstState->Outfits == alternateState->Outfits && preparing->Outfits == firstState->Outfits, "online and preloaded alts reconcile");
    Require(otherState->Outfits.empty() && other.session.outfitCollectionPackets == 0, "other account is isolated");
    Require(alternate.session.outfitCollection == firstState->Outfits && first.session.outfitCollectionPackets == 0, "notify alts; preserve requester's native acknowledgement path");
    auto original = firstState->Outfits;
    CharacterDatabase.fail = true; save(alternate, "Knight's armor", {99}); finish();
    Require(alternate.session.response == "SAVE_APPEARANCE_OUTFIT_UNKNOWN" && firstState->Outfits == original && preparing->Outfits == original, "failed replacement preserves every cache");
    erase(first, "Knight's armor"); finish();
    Require(firstState->Outfits == original && CharacterDatabase.persisted.contains({1,"Knight's armor"}), "failed delete preserves committed outfit");
    CharacterDatabase.fail = false;
    first.session.response.clear(); save(first, "Reconnect", {42});
    auto discarded = firstState; firstState = NewState(); firstState->Outfits = original; service._playerStates[11] = firstState;
    finish();
    Require(first.session.response.empty() && firstState->Outfits.contains("Reconnect") && !discarded->Outfits.contains("Reconnect"), "reconnect updates fresh cache without stale acknowledgement");
    first.session.response.clear(); save(first, "Logout", {99}); service._playerStates.erase(11); ConnectedPlayers.erase(11); finish();
    Require(first.session.response.empty() && alternateState->Outfits.contains("Logout") && preparing->Outfits.contains("Logout"), "source logout cannot abandon other account caches");
    service._playerStates[11] = firstState; firstState->Outfits = alternateState->Outfits; ConnectedPlayers[11] = &first;
    WorldPacket deletion(CMSG_DELETE_APPEARANCE_OUTFIT); deletion << "Knight's armor";
    service._pendingPackets[1].push_back(deletion); service.OnPlayerUpdate(&first, 1);
    WorldPacket replacement(CMSG_SAVE_APPEARANCE_OUTFIT); replacement << "Knight's armor" << uint32(1) << uint32(99);
    service._pendingPackets[1].push_back(replacement); service.OnPlayerUpdate(&alternate, 1);
    Require(CharacterDatabase.jobs.size() == 1 && service._pendingPackets[1].size() == 1, "alternate character waits for account's old commit");
    finish(); service.OnPlayerUpdate(&alternate, 1); finish();
    Require(CharacterDatabase.persisted.at({1,"Knight's armor"}) == "99" && firstState->Outfits.at("Knight's armor") == std::vector<uint32>{99}, "older delete cannot erase newer alternate save");
    auto commits = CharacterDatabase.transactions;
    save(first, "Unowned", {4000000000}); save(first, "", {42});
    Require(CharacterDatabase.transactions == commits, "ownership and name checks remain authoritative");
    alternateState->CollectedAppearances.erase(42);
    save(first, "Owned by first", {42}); finish();
    Require(alternateState->Outfits.contains("Owned by first") && !alternateState->CollectedAppearances.contains(42), "sharing an outfit grants no appearances");
    std::string preset = Area52Build::ArchetypeOutfitName(73);
    firstState->ArchetypeOutfits[preset] = {42}; alternateState->ArchetypeOutfits[preset] = {99};
    erase(first, preset); finish();
    Require(CharacterDatabase.persisted.at({1,preset}).empty() && alternateState->Outfits.at(preset).empty(), "preset deletion marker is account wide");
    CharacterDatabase.fail = true; save(first, "Failure releases", {42}); finish(); CharacterDatabase.fail = false;
    Require(!service.HasPendingOutfitCommit(1), "failed commit releases account gate");
    save(first, "Destroyed", {42}); service._playerStates.clear(); service._loginStates.clear(); ConnectedPlayers.clear(); finish();
    Require(!service.HasPendingOutfitCommit(1) && service._outfitCallbacks.Empty() && CharacterDatabase.persisted.contains({1,"Destroyed"}), "session destruction still drains durable callback");
    std::cout << "PASS: account save/delete, ownership, delayed/failing commit, source logout, reconnect, preloaded login, account isolation, alternate request ordering and shared preset tombstones\n";
}

#include "Area52WalletRuntime.h"
#include "Area52WalletCurrencyCatalog.h"
#include "Area52WalletSnapshot.h"
#include "Area52WalletPending.h"
#include "AscensionFreePick.h"
#include "Player.h"
#include "Realm.h"
#include "ScriptMgr.h"
#include "WorldSession.h"
#include <chrono>
#include <map>
#include <mutex>

namespace
{
class Area52WalletWorld final : public WorldScript
{
public:
    Area52WalletWorld() : WorldScript("Area52WalletWorld") { }
    void OnAfterConfigLoad(bool reload) override
    {
        if (reload)
        {
            Area52::Wallet::ReloadRuntime();
            if (Area52::Wallet::RuntimeReady())
                Area52::Wallet::LoadCurrencyCatalog();
        }
    }
    void OnStartup() override
    {
        Area52::Wallet::InitializeRuntime();
        if (Area52::Wallet::RuntimeReady())
            Area52::Wallet::LoadCurrencyCatalog();
    }
};

class Area52WalletPlayer final : public PlayerScript
{
public:
    Area52WalletPlayer() : PlayerScript("Area52WalletPlayer",
        {PLAYERHOOK_CAN_PLAYER_USE_PRIVATE_CHAT, PLAYERHOOK_ON_LOGOUT, PLAYERHOOK_ON_UPDATE}) { }

    bool OnPlayerCanUseChat(Player* player, uint32 type, uint32 language, std::string& message,
        Player* receiver) override
    {
        if (type != CHAT_MSG_WHISPER || language != LANG_ADDON || !message.starts_with("A52WALLET\t"))
            return true;
        if (receiver != player)
            return false;
        auto payload = message.substr(10);
        if (!payload.starts_with("GET|"))
            return false;
        auto token = payload.substr(4);
        if (!Area52::Wallet::ValidSnapshotToken(token))
            return false;
        if (!Area52::Wallet::CanPublishSnapshot(*player))
        {
            Area52::Wallet::PublishWalletUnavailable(*player->GetSession());
            return false;
        }
        {
            std::lock_guard lock(_lock);
            auto now = std::chrono::steady_clock::now();
            auto& next = _nextRequest[player->GetSession()->GetAccountId()];
            if (now < next)
                return false;
            next = now + std::chrono::milliseconds(200);
        }
        if (!Area52::Wallet::FlushPending(*player))
            return false;
        Area52::Wallet::PublishSnapshot(*player->GetSession(), realm.Id.Realm, std::move(token));
        return false;
    }

    void OnPlayerUpdate(Player* player, uint32) override
    {
        auto state = player->GetAccountWalletState();
        if (!state || !Area52::Wallet::ResolvePending(*player, false))
            return;
        if (!state->Changes.empty())
            player->SaveToDB(false, false);
    }

    void OnPlayerLogout(Player* player) override
    {
        std::lock_guard lock(_lock);
        _nextRequest.erase(player->GetSession()->GetAccountId());
    }

private:
    std::mutex _lock;
    std::map<std::uint32_t, std::chrono::steady_clock::time_point> _nextRequest;
};
}

void AddArea52WalletScripts()
{
    new Area52WalletWorld();
    new Area52WalletPlayer();
}

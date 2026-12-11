#include "Area52WalletRuntime.h"
#include "AscensionFreePick.h"
#include "Config.h"
#include "DatabaseEnv.h"
#include "Log.h"
#include "QueryResult.h"
#include "Realm.h"
#include "World.h"
#include <atomic>

namespace Area52::Wallet
{
namespace
{
enum class Mode { Unready, Disabled, Enabled, Blocked };
std::atomic<Mode> Current{Mode::Unready};

void Configure(bool reload)
{
    auto const previous = Current.load();
    if (reload && previous == Mode::Unready)
        return;
    if (reload && previous == Mode::Blocked)
    {
        LOG_ERROR("server.worldserver", "Account wallet blocked startup requires a restart after correction");
        return;
    }
    if (!AscensionFreePick::Enabled())
    {
        Current = Mode::Disabled;
        return;
    }
    bool const requested = sConfigMgr->GetOption<bool>("Area52.AccountWallet.Enable", false);
    if (reload && previous != Mode::Enabled && requested)
    {
        LOG_ERROR("server.worldserver", "Account wallet enable requires a restart; previous routing remains authoritative");
        return;
    }
    if (reload && previous == Mode::Enabled && !requested)
    {
        LOG_ERROR("server.worldserver", "Account wallet disable refused during reload; enabled routing remains authoritative");
        return;
    }
    auto rows = CharacterDatabase.Query("SELECT EXISTS(SELECT 1 FROM area52_account_wallet_migration "
        "WHERE realm_id={} LIMIT 1)", realm.Id.Realm);
    if (!rows)
    {
        if (!reload || previous != Mode::Enabled)
            Current = Mode::Blocked;
        LOG_ERROR("server.worldserver", "Account wallet runtime validation failed; no legacy fallback is permitted");
        return;
    }
    if (!requested && rows->Fetch()[0].Get<bool>())
    {
        Current = Mode::Blocked;
        LOG_ERROR("server.worldserver", "Account wallet disabled configuration refused for a migrated realm; login and wallet operations blocked");
        return;
    }
    Current = requested ? Mode::Enabled : Mode::Disabled;
}
}

bool RuntimeReady()
{
    if (!AscensionFreePick::Enabled())
        return true;
    auto const state = Current.load();
    return state == Mode::Disabled || state == Mode::Enabled;
}

bool RuntimeEnabled()
{
    return AscensionFreePick::Enabled() && Current.load() == Mode::Enabled;
}

void InitializeRuntime()
{
    Configure(false);
}

void ReloadRuntime()
{
    Configure(true);
}
}

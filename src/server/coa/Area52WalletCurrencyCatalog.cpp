#include "Area52WalletCurrencyCatalog.h"
#include "Area52WalletConsolidation.h"
#include "DatabaseEnv.h"
#include "QueryResult.h"
#include <mutex>
#include <set>

namespace Area52::Wallet
{
namespace
{
std::mutex CatalogMutex;
std::set<std::uint32_t> TaggedItems;
bool Ready = false;
}

bool LoadCurrencyCatalog()
{
    auto result = WorldDatabase.Query("SELECT CAST(0 AS UNSIGNED) AS entry UNION ALL "
        "SELECT CAST(entry AS UNSIGNED) FROM item_template WHERE (BagFamily & 8192)<>0 "
        "OR entry IN (97751,1297306)");
    std::set<std::uint32_t> items;
    if (result)
        do
        {
            auto item = static_cast<std::uint32_t>(result->Fetch()[0].Get<std::uint64_t>());
            if (item && !IsCharacterSpecific(item))
                items.insert(item);
        } while (result->NextRow());
    std::lock_guard lock(CatalogMutex);
    Ready = bool(result);
    TaggedItems = std::move(items);
    return Ready;
}

bool CurrencyCatalogReady()
{
    std::lock_guard lock(CatalogMutex);
    return Ready;
}

bool IsSharedItemCurrency(std::uint32_t item)
{
    std::lock_guard lock(CatalogMutex);
    return Ready && TaggedItems.contains(item);
}
}

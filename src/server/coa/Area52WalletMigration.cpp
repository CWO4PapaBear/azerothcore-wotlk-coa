#include "Area52WalletRuntime.h"
#include "Area52WalletCurrencyCatalog.h"
#include "Area52WalletMigration.h"
#include "Area52WalletDatabase.h"
#include "DatabaseEnv.h"
#include "ObjectMgr.h"
#include "QueryResult.h"
#include "WorldSession.h"
#include <ctime>
#include <memory>

namespace Area52::Wallet
{
namespace
{
struct SourceRow
{
    LegacySource Source;
    std::uint32_t Character;
    std::string Snapshot;
};

bool SharedCurrency(std::uint32_t item)
{
    if (IsCharacterSpecific(item))
        return false;
    return IsSharedItemCurrency(item);
}

void ReadCompletion(WorldSession& session, std::uint32_t realm,
    std::function<void(std::optional<bool>)> callback)
{
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_MIGRATION);
    statement->SetData(0, realm);
    statement->SetData(1, session.GetAccountId());
    session.GetQueryProcessor().AddCallback(CharacterDatabase.AsyncQuery(statement).WithPreparedCallback(
        [callback = std::move(callback)](PreparedQueryResult rows)
        {
            if (!rows)
                callback(std::nullopt);
            else
                callback(rows->Fetch()[0].Get<std::uint64_t>() != 0);
        }));
}

void CommitMigration(WorldSession& session, std::uint32_t realm, BalanceSnapshot balances,
    std::vector<SourceRow> const& rows, MigrationCallback callback)
{
    auto account = session.GetAccountId();
    std::vector<LegacySource> sources;
    std::map<std::uint32_t, Amount> amounts;
    for (auto const& [currency, balance] : balances)
        amounts.emplace(currency, balance.Value);
    for (auto const& row : rows)
        sources.push_back(row.Source);
    ConsolidationPlan consolidation;
    if (PlanFirstLogin(realm, account, false, amounts, sources, consolidation) != PlanResult::Ready)
    {
        callback(false);
        return;
    }
    std::vector<Mutation> credits;
    for (auto const& [currency, amount] : consolidation.Balances)
        if (amount != amounts[currency])
            credits.push_back({currency, 0, amount - amounts[currency]});
    OperationPlan operation;
    if (!credits.empty() && PlanOperation(balances, credits, {}, operation) != OperationResult::Ready)
    {
        callback(false);
        return;
    }
    auto transaction = CharacterDatabase.BeginTransaction();
    auto* marker = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_WALLET_MIGRATION);
    marker->SetData(0, realm);
    marker->SetData(1, account);
    marker->SetData(2, account);
    marker->SetData(3, account);
    transaction->Append(marker);
    auto* reserve = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_BOUND_RESERVE_IMPORT);
    reserve->SetData(0, realm);
    reserve->SetData(1, account);
    reserve->SetData(2, account);
    transaction->Append(reserve);
    for (auto const& row : rows)
    {
        auto kind = JournalKind(row.Source.Kind);
        CharacterDatabaseStatements journalId = CHAR_INS_A52_WALLET_GOLD_SOURCE;
        CharacterDatabaseStatements clearId = CHAR_CLR_A52_WALLET_GOLD_SOURCE;
        if (kind == SourceKind::HonorPoints)
        {
            journalId = CHAR_INS_A52_WALLET_HONOR_SOURCE;
            clearId = CHAR_CLR_A52_WALLET_HONOR_SOURCE;
        }
        else if (kind == SourceKind::ArenaPoints)
        {
            journalId = CHAR_INS_A52_WALLET_ARENA_SOURCE;
            clearId = CHAR_CLR_A52_WALLET_ARENA_SOURCE;
        }
        else if (kind == SourceKind::InventoryCurrency)
        {
            journalId = CHAR_INS_A52_WALLET_ITEM_SOURCE;
            clearId = CHAR_CLR_A52_WALLET_ITEM_SOURCE;
        }
        auto* journal = CharacterDatabase.GetPreparedStatement(journalId);
        journal->SetData(0, realm);
        journal->SetData(1, static_cast<std::uint8_t>(kind));
        journal->SetData(2, row.Source.Identity);
        journal->SetData(3, account);
        journal->SetData(4, row.Character);
        journal->SetData(5, row.Source.Currency);
        journal->SetData(6, row.Source.Count);
        journal->SetData(7, row.Snapshot);
        journal->SetData(8, row.Source.Identity);
        journal->SetData(9, row.Source.Count);
        journal->SetData(10, account);
        journal->SetData(11, account);
        if (kind == SourceKind::InventoryCurrency)
        {
            journal->SetData(12, row.Character);
            journal->SetData(13, row.Source.Currency);
            journal->SetData(14, row.Snapshot);
        }
        transaction->Append(journal);
        auto* clear = CharacterDatabase.GetPreparedStatement(clearId);
        clear->SetData(0, row.Source.Identity);
        transaction->Append(clear);
    }
    if (!credits.empty() && !AppendOperation(transaction, realm, account,
        "a5200000000000000000000000000001", operation, std::uint64_t(std::time(nullptr))))
    {
        callback(false);
        return;
    }
    session.AddTransactionCallback(CharacterDatabase.AsyncCommitTransaction(transaction)).AfterComplete(
        [&session, realm, callback = std::move(callback)](bool)
        {
            ReadCompletion(session, realm, [callback](std::optional<bool> complete)
            {
                callback(complete.value_or(false));
            });
        });
}
}

void PrepareFirstLogin(WorldSession& session, std::uint32_t realm, MigrationCallback callback)
{
    if (!RuntimeReady() || !RuntimeEnabled() || !CurrencyCatalogReady() || !realm || !session.GetAccountId() || session.GetPlayer())
    {
        callback(false);
        return;
    }
    ReadCompletion(session, realm, [&session, realm, callback](std::optional<bool> complete)
    {
        if (!complete)
        {
            callback(false);
            return;
        }
        if (*complete)
        {
            callback(true);
            return;
        }
        LoadBalances(session, realm, [&session, realm, callback](std::optional<BalanceSnapshot> balances)
        {
            if (!balances)
            {
                callback(false);
                return;
            }
            auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_LEGACY);
            for (std::uint8_t i = 0; i < 8; ++i)
                statement->SetData(i, session.GetAccountId());
            session.GetQueryProcessor().AddCallback(CharacterDatabase.AsyncQuery(statement).WithPreparedCallback(
                [&session, realm, callback, balances = std::move(*balances)](PreparedQueryResult result)
                {
                    if (!result)
                    {
                        callback(false);
                        return;
                    }
                    std::vector<SourceRow> rows;
                    do
                    {
                        auto* fields = result->Fetch();
                        if (fields[0].Get<std::uint64_t>())
                            continue;
                        auto kind = static_cast<SourceKind>(fields[1].Get<std::uint64_t>());
                        auto item = static_cast<std::uint32_t>(fields[4].Get<std::uint64_t>());
                        if (kind == SourceKind::InventoryCurrency && !SharedCurrency(item))
                            continue;
                        rows.push_back({{kind, fields[2].Get<std::uint64_t>(), realm, session.GetAccountId(), item,
                            fields[5].Get<std::uint64_t>()}, static_cast<std::uint32_t>(fields[3].Get<std::uint64_t>()),
                            fields[6].Get<std::string>()});
                    } while (result->NextRow());
                    CommitMigration(session, realm, std::move(balances), rows, callback);
                }));
        });
    });
}
}

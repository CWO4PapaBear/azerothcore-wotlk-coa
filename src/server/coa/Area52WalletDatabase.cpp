#include "Area52WalletDatabase.h"
#include "DatabaseEnv.h"
#include "QueryCallback.h"
#include "QueryResult.h"
#include "WorldSession.h"

namespace Area52::Wallet
{
bool ValidOperationId(std::string_view operation)
{
    return operation.size() == 32 && operation.find_first_not_of("0123456789abcdef") == std::string_view::npos;
}

void LoadBalances(WorldSession& session, std::uint32_t realm, LoadCallback callback)
{
    if (!realm || !session.GetAccountId())
    {
        callback(std::nullopt);
        return;
    }
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_BALANCES);
    statement->SetData(0, realm);
    statement->SetData(1, session.GetAccountId());
    session.GetQueryProcessor().AddCallback(CharacterDatabase.AsyncQuery(statement).WithPreparedCallback(
        [callback = std::move(callback)](PreparedQueryResult rows)
        {
            if (!rows)
            {
                callback(std::nullopt);
                return;
            }
            BalanceSnapshot balances;
            do
            {
                auto* fields = rows->Fetch();
                if (!fields[0].Get<std::uint64_t>())
                    balances.emplace(static_cast<std::uint32_t>(fields[1].Get<std::uint64_t>()),
                        Balance{fields[2].Get<std::uint64_t>(), fields[3].Get<std::uint64_t>()});
            } while (rows->NextRow());
            callback(std::move(balances));
        }));
}

void LoadReceipt(WorldSession& session, std::uint32_t realm, std::string const& operation,
    ReceiptCallback callback)
{
    if (!realm || !session.GetAccountId() || !ValidOperationId(operation))
    {
        callback(std::nullopt);
        return;
    }
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_RECEIPT);
    statement->SetData(0, realm);
    statement->SetData(1, session.GetAccountId());
    statement->SetData(2, operation);
    session.GetQueryProcessor().AddCallback(CharacterDatabase.AsyncQuery(statement).WithPreparedCallback(
        [callback = std::move(callback)](PreparedQueryResult rows)
        {
            if (!rows)
            {
                callback(std::nullopt);
                return;
            }
            std::vector<Mutation> receipt;
            do
            {
                auto* fields = rows->Fetch();
                if (!fields[0].Get<std::uint64_t>())
                    receipt.push_back({static_cast<std::uint32_t>(fields[1].Get<std::uint64_t>()),
                        fields[2].Get<std::uint64_t>(),
                        fields[3].Get<std::uint64_t>()});
            } while (rows->NextRow());
            callback(std::move(receipt));
        }));
}

bool AppendOperation(CharacterDatabaseTransaction const& transaction, std::uint32_t realm,
    std::uint32_t account, std::string const& operation, OperationPlan const& plan, std::uint64_t timestamp)
{
    if (!transaction || !realm || !account || !ValidOperationId(operation) || plan.Rows.empty())
        return false;
    BalanceSnapshot balances;
    std::vector<Mutation> request;
    for (auto const& row : plan.Rows)
    {
        if (!balances.emplace(row.Change.Currency, row.Before).second)
            return false;
        request.push_back(row.Change);
    }
    OperationPlan checked;
    if (PlanOperation(balances, request, {}, checked) != OperationResult::Ready || checked.Rows != plan.Rows)
        return false;
    for (auto const& row : plan.Rows)
    {
        auto const& change = row.Change;
        auto* ensure = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_WALLET_BALANCE);
        ensure->SetData(0, realm);
        ensure->SetData(1, account);
        ensure->SetData(2, change.Currency);
        transaction->Append(ensure);
        auto* record = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_WALLET_OPERATION);
        record->SetData(0, realm);
        record->SetData(1, account);
        record->SetData(2, operation);
        record->SetData(3, change.Currency);
        record->SetData(4, change.Debit);
        record->SetData(5, change.Credit);
        record->SetData(6, change.Debit);
        record->SetData(7, change.Credit);
        record->SetData(8, realm);
        record->SetData(9, account);
        record->SetData(10, change.Currency);
        record->SetData(11, row.Before.Revision);
        record->SetData(12, change.Debit);
        record->SetData(13, change.Debit);
        record->SetData(14, change.Credit);
        record->SetData(15, timestamp);
        transaction->Append(record);
        auto* apply = CharacterDatabase.GetPreparedStatement(CHAR_UPD_A52_WALLET_BALANCE);
        apply->SetData(0, realm);
        apply->SetData(1, account);
        apply->SetData(2, change.Currency);
        apply->SetData(3, operation);
        transaction->Append(apply);
    }
    return true;
}
}

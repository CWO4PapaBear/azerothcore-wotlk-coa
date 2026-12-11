#include "Area52WalletSettlement.h"
#include "Area52WalletBoundReserveDatabase.h"
#include "Area52WalletPurchase.h"
#include "Area52WalletSnapshot.h"
#include "DatabaseEnv.h"
#include "WorldSession.h"
#include <ctime>

namespace Area52::Wallet
{
void Purchase(WorldSession& session, std::uint32_t realm, std::string operation,
    std::vector<Mutation> request, AppendDelivery delivery, PurchaseCallback callback, ReserveRequest reserve)
{
    std::map<std::uint32_t, Mutation> validated;
    if (!realm || !session.GetAccountId() || !ValidOperationId(operation) || !delivery ||
        !IndexMutations(request, validated))
    {
        callback(PurchaseResult::Rejected);
        return;
    }
    LoadReceipt(session, realm, operation,
        [&session, realm, operation, request, delivery, callback, reserve](std::optional<std::vector<Mutation>> receipt)
        {
            if (!receipt)
            {
                callback(PurchaseResult::Unresolved);
                return;
            }
            if (!receipt->empty())
            {
                OperationPlan ignored;
                if (PlanOperation({}, request, *receipt, ignored) != OperationResult::AlreadyCommitted)
                    callback(PurchaseResult::Rejected);
                else
                    callback(MatchBoundReserveReplay(realm, session.GetAccountId(), operation, request, reserve) ?
                        PurchaseResult::AlreadyCommitted : PurchaseResult::Unresolved);
                return;
            }
            LoadBalances(session, realm,
                [&session, realm, operation, request, delivery, callback, reserve](std::optional<BalanceSnapshot> balances)
                {
                    if (!balances)
                    {
                        callback(PurchaseResult::Unresolved);
                        return;
                    }
                    Checkout checkout;
                    if (PrepareSettlement(realm, session.GetAccountId(), request, checkout, reserve) != CheckoutResult::Ready)
                    {
                        callback(PurchaseResult::Rejected);
                        return;
                    }
                    checkout.Operation = operation;
                    auto transaction = CharacterDatabase.BeginTransaction();
                    if (!AppendCheckout(transaction, checkout) || !delivery(transaction))
                    {
                        callback(PurchaseResult::Rejected);
                        return;
                    }
                    session.AddTransactionCallback(CharacterDatabase.AsyncCommitTransaction(transaction)).AfterComplete(
                        [&session, realm, operation, request, callback, checkout](bool committed)
                        {
                            LoadReceipt(session, realm, operation,
                                [&session, request, callback, committed, checkout](std::optional<std::vector<Mutation>> receipt)
                                {
                                    if (!receipt)
                                    {
                                        callback(PurchaseResult::Unresolved);
                                        return;
                                    }
                                    OperationPlan ignored;
                                    if (!receipt->empty() && PlanOperation({}, request, *receipt, ignored) ==
                                        OperationResult::AlreadyCommitted && MatchBoundReserveReceipt(checkout))
                                    {
                                        NotifyWalletChanged(session);
                                        callback(PurchaseResult::Committed);
                                    }
                                    else
                                        callback(committed || !receipt->empty() ? PurchaseResult::Unresolved : PurchaseResult::Rejected);
                                });
                        });
                });
        });
}
}

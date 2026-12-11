#ifndef AREA52_WALLET_RESERVE_SEQUENCE_H
#define AREA52_WALLET_RESERVE_SEQUENCE_H

#include "Area52WalletBoundReserve.h"
#include "Area52WalletOperation.h"

namespace Area52::Wallet
{
struct ReserveStep
{
    ReserveIntent Intent = ReserveIntent::Spend;
    Amount WalletDebit = 0;
    Amount WalletCredit = 0;
    Amount BoundCredit = 0;
    Amount PhysicalDebit = 0;
    Amount PhysicalCredit = 0;
    bool operator==(ReserveStep const&) const = default;
};

struct ReserveSequencePlan
{
    BoundReservePlan Reserve;
    Mutation Wallet{BazaarToken, 0, 0};
    std::vector<ReserveStep> Steps;
    bool operator==(ReserveSequencePlan const&) const = default;
};

inline bool PlanBoundReserveSequence(Amount wallet, Amount physical, Amount reserve, Amount revision,
    std::vector<ReserveStep> const& steps, bool enforced, ReserveSequencePlan& output)
{
    if (steps.empty() || revision == MaximumBalance)
        return false;
    Amount initialHeld;
    if (Apply(wallet, 0, physical, initialHeld) != Result::Success)
        return false;
    Amount currentWallet = wallet;
    Amount currentPhysical = physical;
    Amount currentReserve = reserve;
    Amount consumed = 0;
    Amount boundCredits = 0;
    for (auto const& step : steps)
    {
        if ((step.Intent != ReserveIntent::Spend && step.Intent != ReserveIntent::Transfer &&
             step.Intent != ReserveIntent::Deletion) ||
            (!step.WalletDebit && !step.WalletCredit && !step.PhysicalDebit && !step.PhysicalCredit))
            return false;
        BoundReservePlan single;
        if (!PlanBoundReserve(currentWallet, currentPhysical, currentReserve, revision,
                step.WalletDebit, step.WalletCredit,
                {step.Intent, step.BoundCredit, step.PhysicalDebit, step.PhysicalCredit}, enforced, single) ||
            Apply(currentWallet, step.WalletDebit, step.WalletCredit, currentWallet) != Result::Success ||
            Apply(currentPhysical, step.PhysicalDebit, step.PhysicalCredit, currentPhysical) != Result::Success ||
            Apply(consumed, 0, single.Consumed, consumed) != Result::Success ||
            Apply(boundCredits, 0, single.BoundCredit, boundCredits) != Result::Success)
            return false;
        currentReserve = single.After;
    }
    ReserveSequencePlan candidate;
    candidate.Wallet = {BazaarToken, wallet > currentWallet ? wallet - currentWallet : 0,
        currentWallet > wallet ? currentWallet - wallet : 0};
    candidate.Reserve = {true, enforced, reserve, revision, initialHeld, currentReserve, consumed,
        boundCredits, ReserveIntent::Spend, wallet,
        physical > currentPhysical ? physical - currentPhysical : 0,
        currentPhysical > physical ? currentPhysical - physical : 0};
    candidate.Steps = steps;
    output = std::move(candidate);
    return true;
}

inline bool ValidateBoundReserveSequence(ReserveSequencePlan const& plan)
{
    if (!plan.Reserve.Active || plan.Reserve.Held < plan.Reserve.WalletBefore)
        return false;
    ReserveSequencePlan checked;
    return PlanBoundReserveSequence(plan.Reserve.WalletBefore,
        plan.Reserve.Held - plan.Reserve.WalletBefore, plan.Reserve.Before, plan.Reserve.Revision,
        plan.Steps, plan.Reserve.Enforced, checked) && checked == plan;
}
}

#endif

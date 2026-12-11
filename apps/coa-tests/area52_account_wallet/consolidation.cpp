#include "Area52WalletConsolidation.h"
#include <cassert>

int main()
{
    using namespace Area52::Wallet;
    std::vector<LegacySource> sources{
        {SourceKind::CharacterGold, 1, 52, 7, 0, 2147483646},
        {SourceKind::CharacterGold, 2, 52, 7, 0, 2147483646},
        {SourceKind::InventoryCurrency, 1, 52, 7, 975001, 50},
        {SourceKind::BankCurrency, 2, 52, 7, 975001, 25},
        {SourceKind::InventoryCurrency, 3, 52, 7, 1297306, 2},
        {SourceKind::InventoryCurrency, 4, 52, 7, 383080, 99},
        {SourceKind::InventoryCurrency, 5, 52, 7, 383081, 99},
        {SourceKind::MailAttachment, 6, 52, 7, 975001, 100},
        {SourceKind::AuctionEscrow, 7, 52, 7, 0, 500}
    };
    ConsolidationPlan plan;
    assert(PlanFirstLogin(52, 7, false, {{975001, 10}}, sources, plan) == PlanResult::Ready);
    assert(plan.Balances.at(0) == 4294967292ULL);
    assert(plan.Balances.at(975001) == 85);
    assert(plan.Balances.at(1297306) == 2);
    assert(!plan.Balances.contains(383080) && !plan.Balances.contains(383081));
    assert(plan.Sources.size() == 5);
    auto const expected = plan.Balances;
    assert(PlanFirstLogin(52, 7, true, expected, sources, plan) == PlanResult::AlreadyComplete);
    assert(plan.Balances == expected);
    assert(PlanFirstLogin(53, 7, false, {}, sources, plan) == PlanResult::WrongOwner);
    assert(PlanFirstLogin(52, 8, false, {}, sources, plan) == PlanResult::WrongOwner);
    assert(plan.Balances == expected);
    sources.push_back({SourceKind::BankCurrency, 1, 52, 7, 975001, 50});
    assert(PlanFirstLogin(52, 7, false, {}, sources, plan) == PlanResult::DuplicateSource);
    sources.pop_back();
    assert(PlanFirstLogin(52, 7, false, {{975001, MaximumBalance}}, sources, plan) == PlanResult::Overflow);
    assert(plan.Balances == expected);
    sources[0].Currency = 975001;
    assert(PlanFirstLogin(52, 7, false, {}, sources, plan) == PlanResult::InvalidSource);
    sources = {{static_cast<SourceKind>(255), 9, 52, 7, 975001, 10}};
    assert(PlanFirstLogin(52, 7, false, {}, sources, plan) == PlanResult::InvalidSource);
    assert(PlanFirstLogin(0, 0, false, {}, {}, plan) == PlanResult::InvalidSource);
    assert(plan.Balances == expected);
    assert(JournalKind(SourceKind::BankCurrency) == JournalKind(SourceKind::InventoryCurrency));
    assert(JournalKind(SourceKind::CharacterGold) != JournalKind(SourceKind::InventoryCurrency));
}

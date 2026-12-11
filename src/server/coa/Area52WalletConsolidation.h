#ifndef AREA52_WALLET_CONSOLIDATION_H
#define AREA52_WALLET_CONSOLIDATION_H

#include "Area52WalletAmount.h"
#include <map>
#include <set>
#include <utility>
#include <vector>

namespace Area52::Wallet
{
enum class SourceKind : std::uint8_t
{
    CharacterGold,
    InventoryCurrency,
    BankCurrency,
    MailAttachment,
    AuctionEscrow,
    HonorPoints,
    ArenaPoints
};

struct LegacySource
{
    SourceKind Kind;
    std::uint64_t Identity;
    std::uint32_t Realm;
    std::uint32_t Account;
    std::uint32_t Currency;
    Amount Count;
};

struct ConsolidationPlan
{
    std::map<std::uint32_t, Amount> Balances;
    std::vector<LegacySource> Sources;
};

enum class PlanResult
{
    Ready,
    AlreadyComplete,
    WrongOwner,
    DuplicateSource,
    Overflow,
    InvalidSource
};

inline bool IsCharacterSpecific(std::uint32_t currency)
{
    return currency == 383080 || currency == 383081;
}

inline SourceKind JournalKind(SourceKind kind)
{
    return kind == SourceKind::BankCurrency ? SourceKind::InventoryCurrency : kind;
}

inline PlanResult PlanFirstLogin(std::uint32_t realm, std::uint32_t account, bool complete,
    std::map<std::uint32_t, Amount> const& balances, std::vector<LegacySource> const& sources,
    ConsolidationPlan& output)
{
    if (!realm || !account)
        return PlanResult::InvalidSource;
    if (complete)
        return PlanResult::AlreadyComplete;
    ConsolidationPlan candidate{balances, {}};
    std::set<std::pair<SourceKind, std::uint64_t>> identities;
    for (auto const& source : sources)
    {
        if (source.Kind != SourceKind::CharacterGold && source.Kind != SourceKind::InventoryCurrency &&
            source.Kind != SourceKind::BankCurrency && source.Kind != SourceKind::MailAttachment &&
            source.Kind != SourceKind::AuctionEscrow && source.Kind != SourceKind::HonorPoints &&
            source.Kind != SourceKind::ArenaPoints)
            return PlanResult::InvalidSource;
        if (source.Realm != realm || source.Account != account)
            return PlanResult::WrongOwner;
        if (source.Kind == SourceKind::MailAttachment || source.Kind == SourceKind::AuctionEscrow)
            continue;
        if (IsCharacterSpecific(source.Currency))
            continue;
        bool const gold = source.Kind == SourceKind::CharacterGold;
        if (!source.Identity || gold != (source.Currency == 0))
            return PlanResult::InvalidSource;
        if ((source.Kind == SourceKind::HonorPoints && source.Currency != 43308) ||
            (source.Kind == SourceKind::ArenaPoints && source.Currency != 43307))
            return PlanResult::InvalidSource;
        if (!identities.emplace(JournalKind(source.Kind), source.Identity).second)
            return PlanResult::DuplicateSource;
        auto& balance = candidate.Balances[source.Currency];
        if (Apply(balance, 0, source.Count, balance) != Result::Success)
            return PlanResult::Overflow;
        candidate.Sources.push_back(source);
    }
    output = std::move(candidate);
    return PlanResult::Ready;
}
}

#endif

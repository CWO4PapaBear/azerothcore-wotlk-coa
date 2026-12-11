#ifndef AREA52_WALLET_AMOUNT_H
#define AREA52_WALLET_AMOUNT_H

#include <charconv>
#include <cstdint>
#include <initializer_list>
#include <limits>
#include <string>
#include <string_view>
#include <system_error>

namespace Area52::Wallet
{
using Amount = std::uint64_t;
inline constexpr Amount MaximumBalance = std::numeric_limits<Amount>::max();

enum class Result
{
    Success,
    InsufficientFunds,
    Overflow
};

inline bool Parse(std::string_view text, Amount& output)
{
    if (text.empty() || (text.size() > 1 && text.front() == '0'))
        return false;
    for (char digit : text)
        if (digit < '0' || digit > '9')
            return false;
    Amount parsed = 0;
    auto const result = std::from_chars(text.data(), text.data() + text.size(), parsed);
    if (result.ec != std::errc{} || result.ptr != text.data() + text.size())
        return false;
    output = parsed;
    return true;
}

inline std::string Format(Amount amount)
{
    return std::to_string(amount);
}

inline Result Apply(Amount balance, Amount debit, Amount credit, Amount& output)
{
    if (debit > balance)
        return Result::InsufficientFunds;
    Amount const remainder = balance - debit;
    if (credit > MaximumBalance - remainder)
        return Result::Overflow;
    output = remainder + credit;
    return Result::Success;
}

inline Result Consolidate(std::initializer_list<Amount> sources, Amount& output)
{
    Amount total = 0;
    for (Amount source : sources)
        if (Apply(total, 0, source, total) != Result::Success)
            return Result::Overflow;
    output = total;
    return Result::Success;
}

inline std::uint32_t LegacyDisplay(Amount balance, std::uint32_t cap)
{
    return balance > cap ? cap : static_cast<std::uint32_t>(balance);
}

inline std::string FormatGold(Amount copper)
{
    return Format(copper / 10000) + "g " + Format((copper / 100) % 100) + "s " + Format(copper % 100) + "c";
}
}

#endif

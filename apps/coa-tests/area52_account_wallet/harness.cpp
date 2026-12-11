#include "Area52WalletAmount.h"
#include <cassert>
#include <limits>
#include <string>

int main()
{
    using namespace Area52::Wallet;
    static_assert(MaximumBalance == std::numeric_limits<std::uint64_t>::max());
    Amount value = 0;
    assert(Parse("18446744073709551615", value));
    assert(value == MaximumBalance);
    assert(Format(value) == "18446744073709551615");
    assert(!Parse("18446744073709551616", value));
    assert(value == MaximumBalance);
    assert(!Parse("-1", value));
    assert(!Parse("1.0", value));
    assert(!Parse("1e3", value));
    assert(!Parse(" 12", value));
    assert(!Parse("", value));
    assert(!Parse("01", value));
    assert(Parse("9007199254740993", value));
    assert(Format(value) == "9007199254740993");
    Amount result = 77;
    assert(Apply(100, 101, 0, result) == Result::InsufficientFunds && result == 77);
    assert(Apply(MaximumBalance, 0, 1, result) == Result::Overflow && result == 77);
    assert(Apply(MaximumBalance, 10, 10, result) == Result::Success && result == MaximumBalance);
    assert(Apply(0, 0, MaximumBalance, result) == Result::Success && result == MaximumBalance);
    assert(Apply(MaximumBalance, MaximumBalance, 0, result) == Result::Success && result == 0);
    assert(Apply(0, 0, 0, result) == Result::Success && result == 0);
    Amount total = 999;
    assert(Consolidate({2147483646, 2147483646, 975001}, total) == Result::Success);
    assert(total == 4295942293ULL);
    assert(Consolidate({MaximumBalance, 1}, total) == Result::Overflow && total == 4295942293ULL);
    assert(Consolidate({}, total) == Result::Success && total == 0);
    assert(LegacyDisplay(MaximumBalance, 2147483646) == 2147483646);
    assert(LegacyDisplay(123, 2147483646) == 123);
    assert(FormatGold(MaximumBalance) == "1844674407370955g 16s 15c");
}

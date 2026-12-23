#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <list>
using int32 = std::int32_t;
using SpellEffIndex = unsigned;
constexpr unsigned SPELL_MISS_NONE = 0;
struct TargetInfo { unsigned effectMask, missCondition; };
PRODUCTION
int main()
{
    for (int amount : {0, 200, 2500, 9999})
        for (unsigned count : {1u, 2u, 5u, 17u})
        {
            std::list<TargetInfo> targets(count, {1, 0});
            int const each = Area52ShadowCrashSharedDamage(targets, 0, amount);
            assert(each == amount / int(count));
            assert(each * int(count) <= amount);
            assert(amount - each * int(count) < int(count));
            targets.push_back({1, 1}); targets.push_back({2, 0});
            assert(Area52ShadowCrashSharedDamage(targets, 0, amount) == each);
        }
    assert(Area52ShadowCrashSharedDamage({}, 0, 2500) == 0);
    assert(Area52ShadowCrashSharedDamage({{1, 1}, {2, 0}}, 0, 2500) == 0);
    std::puts("PASS production complete-amount sharing: zero/base/scaled payloads, 1/2/5/17 targets, hit/effect filtering, integer remainder, no-target guard. Routing asserts after outgoing scaling and before victim modifiers; complete damage engine is a separate gate.");
}

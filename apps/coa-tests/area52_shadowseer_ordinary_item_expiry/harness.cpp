#include <array>
#include <cassert>
#include <cstdint>
using uint32 = std::uint32_t;
constexpr uint32 MINUTE = 60;
constexpr uint32 ITEM_FLAG_CONJURED = @FLAG@;
constexpr uint32 ITEM_REMOVED = 3;
#define LOG_DEBUG(...)
struct ItemTemplate
{
    uint32 flags;
    bool HasFlag(uint32 flag) const { return (flags & flag) != 0; }
};
struct Transaction { uint32 order = 0, guid = 0; };
struct Item
{
    uint32 state = 0;
    static void DeleteFromInventoryDB(Transaction& trans, uint32 guid)
    { assert(trans.order == 0); trans.order = 1; trans.guid = guid; }
    void FSetState(uint32 next) { assert(next == ITEM_REMOVED); state = next; }
    void SaveToDB(Transaction& trans)
    { assert(trans.order == 1 && state == ITEM_REMOVED); trans.order = 2; }
};
Item* LoadExpiry(ItemTemplate const* proto, uint32 timeDiff, Item* item,
    uint32 itemGuid, Transaction& trans)
{
    bool remove = false;
@EXPIRE@
@CLEANUP@
    return item;
}
int main()
{
    std::array<std::array<uint32, 2>, 13> items = {{@ROWS@}};
    for (auto [entry, flags] : items)
    {
        bool const soulstone = entry == 5232 || entry == 16892 || entry == 16893 || entry == 16895 ||
            entry == 16896 || entry == 22116 || entry == 36895;
        assert(bool(flags & ITEM_FLAG_CONJURED) == soulstone);
        for (uint32 seconds : {0u, 899u, 900u, 901u, 1800u, 86400u})
        {
            ItemTemplate proto{flags}; Item item; Transaction trans;
            Item* result = LoadExpiry(&proto, seconds, &item, entry, trans);
            if (seconds > 900 && (flags & ITEM_FLAG_CONJURED))
                assert(!result && trans.order == 2 && trans.guid == entry && item.state == ITEM_REMOVED);
            else
                assert(result == &item && trans.order == 0 && item.state == 0);
            proto.flags &= ~ITEM_FLAG_CONJURED; item.state = 0; trans = {};
            result = LoadExpiry(&proto, seconds, &item, entry, trans);
            assert(result == &item && trans.order == 0 && item.state == 0);
        }
    }
}

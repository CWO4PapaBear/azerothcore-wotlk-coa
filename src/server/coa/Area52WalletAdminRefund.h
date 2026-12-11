#ifndef AREA52_WALLET_ADMIN_REFUND_H
#define AREA52_WALLET_ADMIN_REFUND_H
#include "ObjectGuid.h"
class Player;
struct ItemExtendedCostEntry;
namespace Area52::Wallet
{
enum class AdminRefundResult { Legacy, Committed, Rejected, MissingBoundMetadata };
AdminRefundResult RefundAdministrativeItem(Player* player, ObjectGuid owner, std::uint32_t item,
    ItemExtendedCostEntry const& cost);
}
#endif

#ifndef PLAYERBOTS_COA_ARENA_COMPATIBILITY_H
#define PLAYERBOTS_COA_ARENA_COMPATIBILITY_H

#include "Battleground.h"

namespace CoaArenaCompatibility
{
template <typename Type>
constexpr unsigned SoloType()
{
    if constexpr (requires { Type::ARENA_TYPE_1v1; })
        return static_cast<unsigned>(Type::ARENA_TYPE_1v1);
    else
        return 255;
}

constexpr unsigned Solo = SoloType<ArenaType>();
constexpr bool HasSolo = Solo != 255;
}

#endif

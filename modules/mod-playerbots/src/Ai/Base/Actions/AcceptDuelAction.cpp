/*
 * This file is part of the mod-playerbots module for AzerothCore. See AUTHORS file for Copyright
 * information; released under GNU GPL v2 license, redistribute/modify under version 2 of the License,
 * or (at your option) any later version.
 */

#include "AcceptDuelAction.h"
#include "Event.h"
#include "Playerbots.h"
#include "CoaDungeonPool.h"
#include "Group.h"
#include "LFGMgr.h"
#include "Map.h"

bool AcceptDuelAction::Execute(Event event)
{
    WorldPacket p(event.getPacket());

    ObjectGuid flagGuid;
    p >> flagGuid;
    ObjectGuid playerGuid;
    p >> playerGuid;

    if (CoaDungeonPool::IsPilot(bot))
    {
        Player* master = botAI->GetMaster();
        Group* group = bot->GetGroup();
        if (!master || master->GetGUID() != playerGuid || !group || group != master->GetGroup() ||
            !master->IsInWorld() || !bot->FindMap() || bot->FindMap()->Instanceable() ||
            CoaDungeonPool::Busy(bot->GetGUID()) ||
            sLFGMgr->GetState(bot->GetGUID()) != lfg::LFG_STATE_NONE ||
            sLFGMgr->GetState(master->GetGUID()) != lfg::LFG_STATE_NONE ||
            sLFGMgr->GetState(group->GetGUID()) != lfg::LFG_STATE_NONE)
        {
            WorldPacket packet(CMSG_DUEL_CANCELLED, 8);
            packet << flagGuid;
            bot->GetSession()->HandleDuelCancelledOpcode(packet);
            return false;
        }
    }

    // Do not auto duel with low health
    if ((!botAI->HasGameClientMaster() ||
        (botAI->GetMaster() && botAI->GetMaster()->GetGUID() != playerGuid)) &&
        AI_VALUE2(uint8, "health", "self target") < 90)
    {
        WorldPacket packet(CMSG_DUEL_CANCELLED, 8);
        packet << flagGuid;
        bot->GetSession()->HandleDuelCancelledOpcode(packet);
        return false;
    }

    WorldPacket packet(CMSG_DUEL_ACCEPTED, 8);
    packet << flagGuid;
    bot->GetSession()->HandleDuelAcceptedOpcode(packet);

    botAI->ResetStrategies();
    return true;
}

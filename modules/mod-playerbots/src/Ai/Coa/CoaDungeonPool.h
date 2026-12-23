#ifndef PLAYERBOTS_COA_DUNGEON_POOL_H
#define PLAYERBOTS_COA_DUNGEON_POOL_H
#include "ObjectGuid.h"
#include <set>
#include <mutex>
class Player;
namespace Area52PilotProfiles { struct Profile; }
namespace CoaDungeonPool
{
void Update(uint32 diff);
std::recursive_mutex& ClaimsLock();
bool Busy(ObjectGuid guid);
bool CanMatch(std::set<ObjectGuid> const& queues);
bool IsPilot(Player* bot);
bool EnsureEquipment(Player* bot);
bool RecruitAvailable(Player* bot, Player* master, unsigned role);
Area52PilotProfiles::Profile const* ProfileFor(Player const* bot);
bool PrepareRecruit(Player* bot, Player* master, unsigned role);
bool ReadyForRole(Player* bot, unsigned role);
bool RecruiterAvailable(Player* master);
}
#endif

#ifndef AREA52_BOT_FEATURED_BUILD_H
#define AREA52_BOT_FEATURED_BUILD_H
#include <cstdint>
#include <string>
#include <utility>
class Player;
struct CoaLegendaryClass;
using CoaFeaturedRevision = std::pair<std::uint64_t,std::uint32_t>;
CoaFeaturedRevision CurrentCoaFeaturedRevision(unsigned archetype);
bool ApplyCoaFeaturedRevision(Player*, CoaLegendaryClass const&, CoaFeaturedRevision, std::string&);
bool PartyBotNeedsProgress(Player const*, std::uint32_t leaderLevel);
bool AdvanceCoaPartyBot(Player* bot, std::uint32_t level, std::string& error);
#endif


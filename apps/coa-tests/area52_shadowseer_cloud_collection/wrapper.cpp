namespace Area52Locust{void Synchronize(Player*){}}
namespace Area52MasterShadows{void Synchronize(Player*){}}
namespace Area52Arcanist{void Synchronize(Player*){}}
#include "AscensionMysticSpellGrants.h"
using Grant=AscensionMysticEnchant::SpellGrant;
auto const& SpellGrants=AscensionMysticEnchant::SpellGrants;
auto const& RetiredSpellGrants=AscensionMysticEnchant::RetiredSpellGrants;
struct SpellInfo{uint32 SpellLevel=1;};
struct Manager{SpellInfo info;SpellInfo const* GetSpellInfo(uint32 id){info.SpellLevel=id>=954475&&id<=954481?15+10*(id-954475):1;return &info;}uint32 GetNextSpellInChain(uint32 id){return id==954052?954475:id>=954475&&id<954481?id+1:0;}}manager;Manager* sSpellMgr=&manager;
bool GrantsActive(Player* p,uint32 id){return p->area&&p->investment&&std::find(p->slots.begin(),p->slots.end(),id)!=p->slots.end();}
bool GrantRequirementMet(Player* p,uint32 required){return !required||p->HasSpell(required)|| (required==30283&&p->HasSpell(30413));}
bool GrantRankDue(bool first,bool known,uint32 level,uint32 playerLevel){return (first||known)&&level<=playerLevel;}
void SetGrantedSpell(Player* p,uint32,uint32 spell,bool enabled){if(enabled)p->known.insert(spell);else p->known.erase(spell);}
void RefreshEpicReplacements(Player* p){p->replacementsReady=true;}
namespace AscensionFreePick{void SynchronizeSharedTalentBuffs(Player* p){assert(p->CustomData.state.Loaded&&p->replacementsReady);++p->sharedCalls;p->replacementsReady=false;}}

namespace Area52BeastAndBlade{void Synchronize(Player*){}}
namespace Area52ThunderSlam{void Synchronize(Player*){}}
namespace Area52StormMystics{void Synchronize(Player*){}}
namespace Area52UnrelentingWrath{void Synchronize(Player*){}}
namespace Area52BeastCleave{void Synchronize(Player*){}}
namespace Area52HunterEpics{void Synchronize(Player*){}}
namespace Area52PetMystics{void Synchronize(Player*){}}
namespace Area52Carnage{void Synchronize(Player*){}}
namespace Area52Ursoc{void Synchronize(Player*){}}

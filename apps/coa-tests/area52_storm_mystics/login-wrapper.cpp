namespace Area52MasterShadows{void Synchronize(Player*){}}
namespace Area52Arcanist{void Synchronize(Player*){}}
namespace Area52Locust{void Synchronize(Player*){}}
namespace Area52ThunderSlam{void Synchronize(Player*){}}
namespace Area52StormMystics{void Synchronize(Player* p){assert(p->CustomData.state.Loaded&&p->replacementsReady);++p->stormCalls;}}
struct Grant{uint32 Enchant,Spell,Requires,Replaces;};
std::array<Grant,0> SpellGrants{};
std::array<Grant,0> RetiredSpellGrants{};
struct SpellInfo{uint32 SpellLevel=1;};
struct Manager{SpellInfo info;SpellInfo const* GetSpellInfo(uint32){return &info;}uint32 GetNextSpellInChain(uint32){return 0;}}manager;Manager* sSpellMgr=&manager;
bool GrantsActive(Player* p,uint32 id){return p->area&&p->investment&&std::find(p->slots.begin(),p->slots.end(),id)!=p->slots.end();}
template<class F>bool ExactGrantPrerequisiteMet(Grant const& grant,F f){return !grant.Requires||f(grant.Requires);}
bool GrantRequirementMet(Player* p,uint32 required){return !required||p->HasSpell(required);}
bool GrantRankDue(bool first,bool known,uint32 level,uint32 playerLevel){return (first||known)&&level<=playerLevel;}
void SetGrantedSpell(Player* p,uint32,uint32 spell,bool enabled){if(enabled)p->known.insert(spell);else p->known.erase(spell);}
void RefreshEpicReplacements(Player* p){p->replacementsReady=true;}
namespace Area52BeastAndBlade {void Synchronize(Player*){}}
namespace Area52UnrelentingWrath {void Synchronize(Player*){}}
namespace Area52BeastCleave {void Synchronize(Player*){}}
namespace Area52HunterEpics {void Synchronize(Player*){}}
namespace Area52PetMystics {void Synchronize(Player*){}}
namespace AscensionFreePick{void SynchronizeSharedTalentBuffs(Player* p){assert(p->CustomData.state.Loaded&&p->replacementsReady&&p->stormCalls==p->sharedCalls+1);++p->sharedCalls;p->replacementsReady=false;}}

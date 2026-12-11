#include "Area52DraftVanityRules.h"
#include "Area52FeaturedCosmeticRewards.h"
#include "Area52FeaturedPets.h"
#include <array>
#include <cassert>
#include <optional>
using uint32 = std::uint32_t;
namespace Area52Build {
struct DraftVanityContext { bool Ready=true; uint32 Build=4, Revision=8, Pet=0, Archetype=0; bool ExplicitCosmetics=true; };
}
namespace Area52DraftPets {
constexpr int Key=1;
struct Lease {
 bool Loaded=true, Busy=false, Permanent=false, ClaimPending=false, Missing=false, Revoked=false;
 uint32 Number=0, Entry=0, Build=4, Revision=8, RequestedBuild=0, RequestedRevision=0;
 std::optional<uint32> RequestedEntry;
};
}
struct Player {
 Area52Build::DraftVanityContext context;
 struct {Area52DraftPets::Lease lease; template<class T> T* Get(int){return &lease;}} CustomData;
 bool IsInCombat(){return false;} bool IsAlive(){return true;} bool GetTemporaryUnsummonedPetNumber(){return false;}
 bool GetCharmGUID(){return false;} bool CanTameExoticPets(){return true;}
};
namespace Area52Build {DraftVanityContext GetDraftVanityContext(Player* p){return p->context;}}
bool Area52DraftOffersBeast(Player*,uint32 entry){return entry==24747 || entry==35189;}
struct Creature {bool IsTameable(bool)const{return true;}};
struct Store { Creature c;Creature* GetCreatureTemplate(uint32 entry){return entry?&c:nullptr;}} store;
auto* sObjectMgr=&store;
PET_METHODS
int main(){
 using namespace Area52Build;
 FeaturedCosmeticItems items{};
 bool explicitSix=false;
 assert(ReadFeaturedCosmetics("###AREA52_FEATURED_COSMETICS\n2:1,2,3,4,5,6",items,&explicitSix) && explicitSix && items[5]==6);
 assert(ReadFeaturedCosmetics("###AREA52_FEATURED_COSMETICS\n1:1,2,3",items,&explicitSix) && !explicitSix && !items[5]);
 assert(ReadFeaturedCosmetics("###AREA52_FEATURED_AURA\n1:0\n###AREA52_FEATURED_COSMETICS\n2:0,0,0,0,0,0",items,&explicitSix) && explicitSix);
 for(auto bad:{"2:1,2,3,4,5,1","2:1,2,3","2:0,0,0,0,0,0,0","2:1,2,3,4,5,4294967296"})
  assert(!ReadFeaturedCosmetics(std::string("###AREA52_FEATURED_COSMETICS\n")+bad,items,&explicitSix));
 DraftVanityLease rewards;
 std::array<uint32,70> active{};
 std::set<uint32> owned{88}, six{1,2,3,4,5,6};
 active[17]=88;
 assert(rewards.Synchronize(4,8,{},active,owned,six));
 for(auto id:six)assert(rewards.Contains(id) && !owned.contains(id));
 assert(!rewards.Synchronize(4,8,{},active,owned,six));
 rewards.Previous[17]=88;active[17]=6;
 assert(rewards.PersistentAppearance(17,6,owned)==88);
 DraftVanityLease login;
 assert(login.Synchronize(4,8,{},active,owned,six));
 for(auto id:six)assert(login.Contains(id));
 assert(rewards.Synchronize(9,1,{},active,owned,{7,8}));
 assert(active[17]==88 && !rewards.Contains(6) && rewards.Contains(7));
 rewards.Previous[18]=0;active[18]=7;owned.insert(7);
 assert(rewards.Synchronize(0,0,{},active,owned));
 assert(active[18]==7 && owned.contains(88) && !rewards.Contains(7));
 Player p;auto& lease=p.CustomData.lease;uint32 number=0,entry=0;
 assert(Area52DraftPetRewardReady(&p,4,8,number,entry) && !number && !entry);
 lease.Build=0;lease.Revision=0;assert(SelectArea52DraftBeast(&p,24747) && ActiveArea52DraftBeast(&p)==24747);assert(SelectArea52DraftBeast(&p,0) && !ActiveArea52DraftBeast(&p));lease.Build=4;lease.Revision=8;assert(SelectArea52DraftBeast(&p,24747));
 assert(Area52DraftPetRewardReady(&p,4,8,number,entry) && !number && entry==24747);
 lease.Number=123;lease.Entry=24747;
 assert(Area52DraftPetRewardReady(&p,4,8,number,entry) && number==123 && entry==24747);
 assert(SelectArea52DraftBeast(&p,35189));
 assert(!Area52DraftPetRewardReady(&p,4,8,number,entry));
 lease.Entry=35189;lease.Number=124;
 assert(Area52DraftPetRewardReady(&p,4,8,number,entry) && number==124 && entry==35189);
 SetArea52DraftPetClaimPending(&p,true);
 assert(!SelectArea52DraftBeast(&p,0) && !Area52DraftPetRewardReady(&p,4,8,number,entry));
 SetArea52DraftPetClaimPending(&p,false);
 lease.RequestedEntry.reset();lease.RequestedBuild=lease.RequestedRevision=0;
 assert(ActiveArea52DraftBeast(&p)==35189);
 DraftVanityLease reconnect;std::array<uint32,70> persisted{};persisted[33]=88;
 reconnect.Synchronize(4,8,{},persisted,owned,{50304,333});
 assert(reconnect.RestoreSelection(33,50304,persisted,owned) && persisted[33]==50304);
 auto shirtOnly=persisted;shirtOnly[6]=333;
 assert(shirtOnly[33]==50304 && !reconnect.RestoreSelection(33,50304,persisted,owned));
 assert(reconnect.PersistentAppearance(33,50304,owned)==88 && ActiveArea52DraftBeast(&p)==35189);
 assert(SelectArea52DraftBeast(&p,0) && !Area52DraftPetRewardReady(&p,4,8,number,entry));
 lease.Number=0;lease.Entry=0;lease.Revoked=true;assert(!Area52DraftPetRewardReady(&p,4,8,number,entry));
 lease.Revoked=false;assert(Area52DraftPetRewardReady(&p,4,8,number,entry) && !number && !entry);
 lease.Loaded=false;assert(!Area52DraftPetRewardReady(&p,4,8,number,entry));
 lease.Loaded=true;p.context.ExplicitCosmetics=false;p.context.Archetype=84;p.context.Pet=UINT32_MAX;
 assert(Area52DraftPetRewardReady(&p,4,8,number,entry) && !number && entry==24747);
 lease.Number=21;lease.Entry=24747;assert(Area52DraftPetRewardReady(&p,4,8,number,entry));
}

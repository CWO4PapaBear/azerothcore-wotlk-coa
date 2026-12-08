#include <array>
#include <set>
#include <optional>
#include <vector>
#include <cstdint>
#include <algorithm>
#include <memory>
#include <cassert>
#include <cstdio>
using uint32=std::uint32_t;
enum PetType { SUMMON_PET, HUNTER_PET };
constexpr int PET_SAVE_AS_DELETED=-1;
struct Transaction { std::set<uint32> deleted; };
using Tx=std::shared_ptr<Transaction>;
struct Database {
 bool success=true;int commits=0;std::set<uint32> rows;
 Tx BeginTransaction(){return std::make_shared<Transaction>();}
 struct Future { bool value;bool get(){return value;} };struct Result { Future m_future; };
 Result AsyncCommitTransaction(Tx tx){++commits;if(success)for(auto id:tx->deleted)rows.erase(id);return {{success}};}
} CharacterDatabase;
struct Pet {
 uint32 id=1,entry=1;PetType type=HUNTER_PET;bool loading=false,alive=true;
 bool isBeingLoaded(){return loading;}uint32 GetEntry(){return entry;}PetType getPetType(){return type;}
 Pet* GetCharmInfo(){return this;}uint32 GetPetNumber(){return id;}
 static void DeleteFromDB(uint32 id,Tx tx){tx->deleted.insert(id);}
};
struct PetStable {
 struct PetInfo { uint32 PetNumber,CreatureId;PetType Type=HUNTER_PET;uint32 Health=0; };
 std::optional<PetInfo> CurrentPet;std::array<std::optional<PetInfo>,4> StabledPets;std::vector<PetInfo> UnslottedPets;
};
struct Player {
 bool area=true,world=true,combat=false,draftBusy=false;uint32 pending=0,temporary=0;Pet* active=nullptr;
 PetStable stable;std::set<uint32> known;int removals=0;
 struct Setting{uint32 value;};Setting GetPlayerSetting(char const*,int){return {pending};}
 void UpdatePlayerSetting(char const*,int,uint32 value){pending=value;}
 bool HasActiveSpell(uint32 id){return known.contains(id);}bool IsInWorld(){return world;}bool IsInCombat(){return combat;}
 PetStable* GetPetStable(){return &stable;}Pet* GetPet(){return active;}
 uint32 GetTemporaryUnsummonedPetNumber(){return temporary;}void SetTemporaryUnsummonedPetNumber(uint32 n){temporary=n;}
 void RemovePet(Pet* pet,int,bool,Tx tx){assert(!CharacterDatabase.rows.contains(pet->id));Pet::DeleteFromDB(pet->id,tx);active=nullptr;++removals;}
};
bool Area52DraftPetBusy(Player* p){return p->draftBusy;}
namespace AscensionFreePick{bool Applies(Player* p){return p&&p->area;}}
struct CreatureTemplate{uint32 type;};struct Manager{CreatureTemplate c[7]={{0},{1},{2},{3},{4},{5},{6}};CreatureTemplate const* GetCreatureTemplate(uint32 n){return n<7?&c[n]:nullptr;}} manager;auto sObjectMgr=&manager;
@DATA@
@NATIVE@
int main(){using namespace Area52DeadPet;
 for(auto const& call:AscensionTaming::FAMILY_CALLS)for(bool alive:{false,true}){
  Player p;Pet active;active.entry=call.Kind;active.alive=alive;p.active=&active;
  p.stable.CurrentPet=PetStable::PetInfo{1,call.Kind,HUNTER_PET,alive?100u:0u};
  p.stable.StabledPets[0]=PetStable::PetInfo{2,call.Kind};p.stable.UnslottedPets.push_back({3,call.Kind});
  p.stable.UnslottedPets.push_back({4,3,SUMMON_PET});p.temporary=1;
  CharacterDatabase.rows={1,2,3,4,999};p.known={call.SpellId};Queue(&p);assert(Process(&p));
  assert(p.active&&p.stable.CurrentPet&&p.stable.StabledPets[0]&&p.pending==0);
  p.known.clear();Queue(&p);p.combat=true;assert(!Process(&p));p.combat=false;
  p.draftBusy=true;assert(!Process(&p));p.draftBusy=false;
  active.loading=true;assert(!Process(&p));active.loading=false;
  CharacterDatabase.success=false;assert(!Process(&p));assert(p.pending&&p.active&&p.stable.CurrentPet&&CharacterDatabase.rows.contains(1));
  CharacterDatabase.success=true;assert(Process(&p));assert(!p.active&&!p.stable.CurrentPet&&!p.stable.StabledPets[0]);
  assert(p.stable.UnslottedPets.size()==1&&p.stable.UnslottedPets[0].Type==SUMMON_PET);
  assert(CharacterDatabase.rows==std::set<uint32>({4,999}));assert(p.temporary==0&&p.removals==1&&!p.pending);
  int commits=CharacterDatabase.commits;assert(Process(&p));assert(CharacterDatabase.commits==commits);
 }
 Player p;p.stable.CurrentPet=PetStable::PetInfo{1,1};CharacterDatabase.rows={1};
 Queue(&p);p.known={1100883};assert(Process(&p));assert(p.stable.CurrentPet);
 p.known.clear();Queue(&p);p.known={883};assert(Process(&p));assert(p.stable.CurrentPet);
 p.known.clear();Queue(&p);p.known={885};assert(Process(&p));assert(!p.stable.CurrentPet);
 Player login;login.pending=1;login.stable.StabledPets[3]=PetStable::PetInfo{8,6};CharacterDatabase.rows={8};
 assert(Process(&login));assert(!login.stable.StabledPets[3]&&CharacterDatabase.rows.empty());
 Player other;other.area=false;other.stable.CurrentPet=PetStable::PetInfo{9,1};Queue(&other);assert(!other.pending&&Process(&other)&&other.stable.CurrentPet);
 assert(Process(nullptr));
 puts("PASS extracted native pet cleanup: all five categories/call aliases, living/dead/current/dismissed/stabled, independent control, rollback regrant, saved pending login, commit failure/retry, loading/combat deferral, repeat safety, other-owner/summon/realm preservation.");
}

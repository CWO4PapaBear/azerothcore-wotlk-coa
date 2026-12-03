#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using ObjectGuid=uint32;constexpr int GAMEOBJECT_TYPE_SPELLCASTER=22;
struct Group{bool member=true;bool IsMember(uint32){return member;}};
struct Unit{bool player=true;uint32 guid=2;Group* group=nullptr;bool IsPlayer(){return player;}Unit* ToPlayer(){return this;}uint32 GetGUID(){return guid;}Group* GetGroup(){return group;}};
struct GameObjectTemplate{struct Data{uint32 spellId=0,charges=0,partyOnly=1,allowMounted=1;}spellcaster;};
struct GameObject{GameObjectTemplate info;uint32 owner=1,dispatched=0;bool exists=true;GameObjectTemplate const* GetGOInfo(){return exists?&info:nullptr;}uint32 GetOwnerGUID(){return owner;}void Use(Unit* user){uint32 spellId=0;switch(GAMEOBJECT_TYPE_SPELLCASTER){@PARTY@default:break;}dispatched=spellId;}};
int main(){for(uint32 spell:{@SPELLS@}){GameObject portal;portal.info.spellcaster.spellId=spell;Unit user;portal.Use(&user);assert(!portal.dispatched);Group party;user.group=&party;portal.Use(&user);assert(portal.dispatched==spell);portal.dispatched=0;party.member=false;portal.Use(&user);assert(!portal.dispatched);user.guid=1;user.group=nullptr;portal.Use(&user);assert(portal.dispatched==spell);portal.dispatched=0;user.player=false;portal.Use(&user);assert(!portal.dispatched);user.player=true;user.guid=2;portal.owner=0;portal.Use(&user);assert(portal.dispatched==spell);portal.dispatched=0;portal.exists=false;portal.Use(&user);assert(!portal.dispatched);}}

#include "Area52FeaturedOutfits.h"
#include "Area52FeaturedSet.h"
#include <cassert>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <limits>
#include <set>
using uint32=std::uint32_t;
constexpr unsigned INVTYPE_WEAPON=13;
struct Item {unsigned InventoryType;};
struct ObjectMgr {std::unordered_map<unsigned,Item> items;Item const* GetItemTemplate(unsigned id){auto it=items.find(id);return it==items.end()?nullptr:&it->second;}} objects;
auto* sObjectMgr=&objects;
struct AppearanceInfo {unsigned Display,PrimaryCategory,SecondaryCategory=0,TertiaryCategory=0,Source=0;};
struct Player {unsigned race=1,gender=0;bool bot=false,active=true;Player* GetSession(){return this;}bool IsBot(){return bot;}unsigned getRace(){return race;}unsigned getGender(){return gender;}};
namespace AscensionFreePick {bool Applies(Player* p){return p->active;}}
namespace Area52MysticRealm {bool enabled=true;bool UsesFreePickEngine(){return enabled;}}
struct Field {unsigned id=0;std::string wire;template<class T>T Get(){if constexpr(std::is_same_v<T,unsigned>)return id;else return wire;}};
struct Rows {std::vector<std::array<Field,2>> rows;unsigned index=0;operator bool()const{return !rows.empty();}Rows* operator->(){return this;}Field* Fetch(){return rows[index].data();}bool NextRow(){return ++index<rows.size();}};
struct Database {Rows rows;Rows Query(char const*){auto result=rows;result.index=0;return result;}} CharacterDatabase;
struct PlayerCollectionState {Area52Build::OutfitCollection ArchetypeOutfits;};
struct Collections {
 bool _clientDataLoaded=true;
 std::unordered_map<unsigned,unsigned> _itemAppearances;
 std::unordered_map<unsigned,AppearanceInfo> _appearances;
 std::vector<unsigned> _allAppearanceIds;
 std::vector<std::array<unsigned,17>> _woodworkingAppearancePatches;
 std::vector<std::array<unsigned,3>> _woodworkingItemAppearancePatches;
 PRODUCTION_REPAIR
 PRODUCTION_LOAD
};
std::vector<std::vector<unsigned>> dbc(std::string name){std::ifstream f(name,std::ios::binary);unsigned header[5];f.read((char*)header,20);assert(header[0]==0x43424457);std::vector<std::vector<unsigned>> result;for(unsigned i=0;i<header[1];++i){std::vector<unsigned> row(header[2]);f.read((char*)row.data(),header[3]);result.push_back(row);}return result;}
int main(int argc,char**argv){
 std::string path=argv[1];Collections c;
 for(auto r:dbc(path+"/data/Appearances.dbc"))c._appearances.emplace(r[0],AppearanceInfo{r[3],r[5],r[6],r[7],r[3]});
 unsigned last=0;
 for(auto r:dbc(path+"/data/ItemAppearances.dbc")){if(r[1]&&r[2])c._itemAppearances[r[1]]=r[2];last=std::max(last,r[0]);}
 std::ifstream items(path+"/item-types.tsv");unsigned id,type;while(items>>id>>type)objects.items[id]={type};
 assert(c._itemAppearances.at(90129)==179691);auto prior=c._appearances.at(179691);
 c._woodworkingItemAppearancePatches.push_back({last+10,999999,999999});c.LoadArchetypeEquipmentAppearances(last);
 assert(c._woodworkingAppearancePatches.size()==1&&c._itemAppearances.at(90129)==90129);
 assert(c._appearances.at(90129).PrimaryCategory==9&&c._appearances.at(179691).Source==prior.Source);
 assert(c._woodworkingItemAppearancePatches.back()[0]==last);auto count=c._woodworkingItemAppearancePatches.size();c.LoadArchetypeEquipmentAppearances(last);assert(c._woodworkingItemAppearancePatches.size()==count);
 std::ifstream saved(path+"/featured-rewards.tsv");std::string hex;while(saved>>id>>hex)CharacterDatabase.rows.rows.push_back({Field{id,{}},Field{0,hex}});
 unsigned checks=0;
 for(unsigned race:{1,2,3,4,5,6,7,8,10,11})for(unsigned gender:{0,1}){
  Player p{race,gender};PlayerCollectionState state;c.LoadArchetypeOutfits(&p,state);assert(state.ArchetypeOutfits.size()==56);
  auto const& hop=state.ArchetypeOutfits.at("Archetype: Hoplite");assert(hop[13]==c._itemAppearances.at(gender?175249:931452));assert(hop[14]==c._itemAppearances.at(gender?183606:931455));
  for(unsigned archetype:{6,12,19,129})assert(state.ArchetypeOutfits.at(Area52Build::ArchetypeOutfitName(archetype))[1]!=0);
  Area52Build::OutfitCollection personal;auto full=Area52Build::AvailableOutfits(personal,state.ArchetypeOutfits);assert(full==state.ArchetypeOutfits);
  for(unsigned i=0;i<100;++i)personal["Saved "+std::to_string(i)]={1};assert(Area52Build::AvailableOutfits(personal,state.ArchetypeOutfits).size()==156);
  personal["Archetype: Hoplite"]={};assert(Area52Build::AvailableOutfits(personal,state.ArchetypeOutfits).size()==155);assert(Area52Build::PersonalOutfitCount(personal)==100);
  ++checks;
 }
 Player p;PlayerCollectionState state;p.bot=true;c.LoadArchetypeOutfits(&p,state);assert(state.ArchetypeOutfits.empty());p.bot=false;p.active=false;c.LoadArchetypeOutfits(&p,state);assert(state.ArchetypeOutfits.empty());p.active=true;c._clientDataLoaded=false;c.LoadArchetypeOutfits(&p,state);assert(state.ArchetypeOutfits.empty());
 c._clientDataLoaded=true;CharacterDatabase.rows.rows.clear();c.LoadArchetypeOutfits(&p,state);assert(state.ArchetypeOutfits.size()==56);
 std::cout<<"PASS all56 default/saved outfits x "<<checks<<" race/gender combinations; shields/helmets; native mapping patches; account capacity/tombstones; cold/realm/bot gates\n";
}

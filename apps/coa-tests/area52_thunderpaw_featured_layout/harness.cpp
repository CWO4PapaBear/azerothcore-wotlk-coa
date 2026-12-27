#include <cassert>
#include <map>
#include <set>
#include <string>
#include <vector>
#include "AscensionMysticEnchantCatalog.h"
namespace Area52Build{struct Enchant{std::uint32_t Id,Stacks;};}
namespace AscensionMysticEnchant{Catalog Data;std::map<std::uint32_t,std::uint32_t>Connected;
@NATIVE@
}
int main(int argc,char**argv)
{
 assert(argc==2);using namespace AscensionMysticEnchant;assert(LoadCatalog(Data,argv[1]));
 std::vector<Area52Build::Enchant> selected={@SELECTED@};Connected={@LIMITS@};
 assert(ValidFeaturedEnchantLayout(selected));auto original=selected;
 unsigned epic=0,legendary=0;for(auto row:selected){auto q=Data.BySpell.at(row.Id).Quality;if(q==4)epic+=row.Stacks;if(q==5)legendary+=row.Stacks;}
 assert(epic==3&&legendary==1);
 selected[0].Stacks=0;assert(!ValidFeaturedEnchantLayout(selected));selected=original;
 selected[0].Stacks=18;assert(!ValidFeaturedEnchantLayout(selected));selected=original;
 selected.push_back(selected[0]);assert(!ValidFeaturedEnchantLayout(selected));selected=original;
 selected[0].Id=99999999;assert(!ValidFeaturedEnchantLayout(selected));selected=original;
 auto saved=Connected;Connected.erase(selected[0].Id);assert(!ValidFeaturedEnchantLayout(selected));Connected=saved;
 auto quality=Data.BySpell.at(selected[0].Id).Quality;Data.BySpell.at(selected[0].Id).Quality=5;assert(!ValidFeaturedEnchantLayout(selected));Data.BySpell.at(selected[0].Id).Quality=quality;
 assert(ValidFeaturedEnchantLayout(selected));
}

#include <cassert>
#include <boost/property_tree/json_parser.hpp>
#include "Area52MysticTestAccess.h"
int main(int argc,char**argv)
{
 assert(argc==2);using namespace AscensionMysticEnchant;boost::property_tree::ptree report;boost::property_tree::read_json(argv[1],report);
 std::set<std::uint32_t> selected={@SELECTED@};auto supported=[&](std::uint32_t id){return selected.contains(id);};
 auto access=VerifiedTestAccess(report,supported);assert(access==selected);
 auto altered=report;for(auto&child:altered.get_child("entries"))if(child.second.get<std::string>("kind")=="mystic"&&selected.contains(child.second.get<unsigned>("id")))child.second.put("status","Verified");
 assert(VerifiedTestAccess(altered,supported).empty());assert(VerifiedTestAccess(report,[](unsigned){return false;}).empty());
 auto excluded=ParseTestAccessExcludedAccounts("42");std::set<unsigned>permanent{999};AddVerifiedTestAccess(permanent,access,excluded,42);assert(permanent==std::set<unsigned>{999});AddVerifiedTestAccess(permanent,access,excluded,43);assert(permanent.size()==10&&permanent.contains(999));
 bool rejected=false;altered=report;altered.put("schema",2);try{VerifiedTestAccess(altered,supported);}catch(std::runtime_error const&){rejected=true;}assert(rejected);
 altered=report;for(auto const&child:report.get_child("entries"))if(child.second.get<std::string>("kind")=="mystic"){altered.get_child("entries").push_back({"",child.second});break;}
 rejected=false;try{VerifiedTestAccess(altered,supported);}catch(std::runtime_error const&){rejected=true;}assert(rejected);
}

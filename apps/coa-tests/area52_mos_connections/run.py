from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 native=(ROOT/'src/server/coa/Area52MasterShadows.inc').read_text();catalog=(ROOT/'src/server/coa/AscensionMysticEnchantCatalog.cpp').read_text()
 wire=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
 prefix=wire[wire.index('void LoadConnections()'):wire.index('    std::map<std::uint32_t, SpellNode> graph;',wire.index('void LoadConnections()'))]
 branch=extract(wire,'        if (spell == Area52MasterShadows::Pestilence')
 startup=extract(wire[wire.index('class MysticWorld'):],'void OnStartup(').replace(' override','')
 code='''#include <array>
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <string>
#include <vector>
#include "Area52MasterShadowsRules.h"
using uint32=std::uint32_t;
struct Manager{std::set<unsigned>spells,procs,bonus;void*GetSpellInfo(unsigned id){return spells.contains(id)?this:nullptr;}void*GetSpellProcEntry(unsigned id){return procs.contains(id)?this:nullptr;}void*GetSpellBonusData(unsigned id){return bonus.contains(id)?this:nullptr;}}mgr;Manager*sSpellMgr=&mgr;
unsigned created=0,destroyed=0;struct AuraScript{std::string name="aura_area52_master_shadows";AuraScript(){++created;}~AuraScript(){++destroyed;}std::string*_GetScriptName(){return &name;}};
struct Scripts{bool bound=false,wrong=false;void CreateAuraScripts(unsigned,std::list<AuraScript*>&out){if(bound){auto*s=new AuraScript;if(wrong)s->name="wrong_handler";out.push_back(s);}}}scripts;Scripts*sScriptMgr=&scripts;
@GATE@
struct Entry{unsigned Level=1,Quality=2;};struct Catalog{std::map<unsigned,Entry>BySpell;};using Slots=std::array<unsigned,20>;unsigned SlotCapacity(unsigned){return 5;}
@SLOTS@
bool enabled=false,catalogReady=false,Active=false;Catalog Data;std::map<unsigned,unsigned>Connected;std::set<unsigned>TestAccess;namespace AscensionFreePick{bool Enabled(){return enabled;}}struct Config{template<class T>T GetOption(char const*,T){return true;}}config;Config*sConfigMgr=&config;std::string GetClientDBCPath(char const*s){return s;}bool LoadCatalog(Catalog&,std::string const&){return catalogReady;}void RefreshTestAccess(){}
@LOAD@
@START@
int main(){using namespace Area52MasterShadows;for(unsigned id:{Pestilence,ShadowStrikes,Master}){mgr={};scripts={};assert(!HasArea52MasterShadowsHandlers(id));mgr.spells={PestilenceSpread,172,997103,ShadowTrance,ShadowBuff,NightfallFirst,NightfallLast,Apprentice,MasterBuff,DarkIntent,MasterCrit};mgr.procs.insert(id);mgr.bonus.insert(DarkIntent);assert(!HasArea52MasterShadowsHandlers(id));scripts.bound=true;assert(HasArea52MasterShadowsHandlers(id));assert(HasArea52MasterShadowsHandlers(id));scripts.wrong=true;assert(!HasArea52MasterShadowsHandlers(id));scripts.wrong=false;mgr.procs.clear();assert(!HasArea52MasterShadowsHandlers(id));mgr.procs.insert(id);unsigned child=id==Pestilence?PestilenceSpread:id==ShadowStrikes?ShadowBuff:DarkIntent;mgr.spells.erase(child);assert(!HasArea52MasterShadowsHandlers(id));mgr.spells.insert(child);if(id==Master){mgr.bonus.clear();assert(!HasArea52MasterShadowsHandlers(id));}}assert(created==destroyed);assert(!HasArea52MasterShadowsHandlers(1));
OnStartup();assert(!Active&&Connected.empty());enabled=true;OnStartup();assert(!Active&&Connected.empty());catalogReady=true;mgr.spells={PestilenceSpread,172,997103,ShadowTrance,ShadowBuff,NightfallFirst,NightfallLast,Apprentice,MasterBuff,DarkIntent,MasterCrit};mgr.procs={Pestilence,ShadowStrikes,Master};mgr.bonus={DarkIntent};scripts.bound=false;OnStartup();assert(Active&&Connected.empty());scripts.bound=true;OnStartup();assert(Connected.size()==3);OnStartup();assert(Connected.size()==3);scripts.bound=false;OnStartup();assert(Connected.empty());scripts.bound=true;enabled=false;OnStartup();assert(!Active&&Connected.empty());enabled=true;OnStartup();assert(Connected.size()==3);

Catalog catalog;std::set<unsigned>owned;std::map<unsigned,unsigned>limits{{81182,1},{918094,3},{918427,3},{931124,3},{931234,1},{965303,1},{979723,3},{979750,1},{980046,1}};for(auto [id,limit]:limits){catalog.BySpell[id]={};owned.insert(id);Slots slots{};for(unsigned n=0;n<=limit+1;++n){slots.fill(0);for(unsigned i=0;i<n;++i)slots[i]=id;assert(ValidateSlots(catalog,slots,80,owned,limits)==(n<=limit));}slots.fill(0);slots[0]=id;owned.erase(id);assert(!ValidateSlots(catalog,slots,80,owned,limits));owned.insert(id);auto copy=limits;copy.erase(id);assert(!ValidateSlots(catalog,slots,80,owned,copy));}}
'''.replace('@GATE@',extract(native,'bool HasArea52MasterShadowsHandlers(')).replace('@SLOTS@',extract(catalog,'bool ValidateSlots(')).replace('@LOAD@',prefix+'for(unsigned spell:{81182u,979750u,980046u}){'+branch+'}Active=true;}').replace('@START@',startup)
 wire=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text();assert wire.index('if (HasArea52MasterShadowsHandlers(spell))')<wire.index('if (!ResolveNative(spell, graph))')
 world=(ROOT/'src/server/game/World/World.cpp').read_text();main=(ROOT/'src/server/apps/worldserver/Main.cpp').read_text();assert world.index('LoadSpellProcs()')<world.index('ValidateSpellScripts()');assert world.index('LoadSpellScriptNames()')<world.index('ValidateSpellScripts()');assert main.index('sWorld->SetInitialWorldSettings()')<main.index('sScriptMgr->OnStartup()')
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-I'+str(ROOT/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS actual MysticWorld OnStartup +LoadConnections guard/branch clears earlystate and refreshes postbinding readiness/reload/repeated/disabled, realWorld initializationorder checked; actual production connection gate: unready/missingproc/binding/helper/bonus reject, ready/repeated accept, constructed scripts destroyed. ActualValidateSlots all9 zero/max/excesscopies, unknownownership anddisconnectedreject. Syntheticquality isolatesstacklimit; actualsavedcatalogquality/slots separatelyqualified.')
if __name__=='__main__':main()

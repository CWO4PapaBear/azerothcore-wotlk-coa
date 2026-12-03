from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();a=s.index('bool BuffSourcesReady(');b=s.index('bool HasIndependentGrant(Player const* player,',a)
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <string>
#include <vector>
#include <set>
struct State{bool Loaded=true,DraftResolved=true;};struct Setting{unsigned value;};
struct Player{State state;bool present=true,valid=true,investment=true;std::vector<unsigned>slots;std::set<unsigned>grants;std::vector<Setting>owners;std::vector<Setting>build{{0},{0},{0},{0},{1}},progress{{0},{0},{0}};struct Custom{Player*p;template<class T>T const*Get(char const*)const{return p->present?&p->state:nullptr;}}CustomData{this};Setting GetPlayerSetting(std::string const&key,int)const{return {key=="core.area52.active_build"?1u:0u};}int GetLevel()const{return 80;}std::vector<Setting>const*FindPlayerSettings(std::string const&key)const{if(key=="core.area52.active_build")return &build;if(key=="core.area52.draft_progress")return &progress;return owners.empty()?nullptr:&owners;}};
char const*StateKey="state";bool Active=true;struct Catalog{std::map<unsigned,int>BySpell{{955163,1}};}Data;
auto ReadSlots(Player const*p){return p->slots;}bool ValidateOwnedSlots(State const&,std::vector<unsigned>const&,int){return true;}bool InvestmentMet(Player const*p,int,bool){return p->investment;}bool GrantsActive(Player const*p,unsigned id){return p->grants.contains(id);}
'''+s[a:b]+r'''
int main(){Player p;assert(BuffSourcesReady(&p));assert(!CanRetainBuffSource(&p,955163));p.slots={955163};assert(CanRetainBuffSource(&p,955163));p.investment=false;assert(!CanRetainBuffSource(&p,955163));p.investment=true;p.slots.clear();assert(CanRetainBuffSource(&p,11213));p.owners={{1},{955163}};assert(!CanRetainBuffSource(&p,12536));p.grants.insert(955163);assert(CanRetainBuffSource(&p,12536));p.grants.clear();p.owners[0].value=2;assert(CanRetainBuffSource(&p,12536));p.state.Loaded=false;assert(!BuffSourcesReady(&p));assert(CanRetainBuffSource(&p,955163));p.state.Loaded=true;p.state.DraftResolved=false;assert(!BuffSourcesReady(&p));assert(CanRetainBuffSource(&p,955163));p.state.DraftResolved=true;p.present=false;assert(CanRetainBuffSource(&p,955163));Active=false;assert(CanRetainBuffSource(&p,955163));}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native helper source authorization: equipped membership/investment, tracked independent grants, removed source, unready collection/draft, disabled system. Slot validation and existing GrantsActive APIs are adapters with separate engine evidence.')

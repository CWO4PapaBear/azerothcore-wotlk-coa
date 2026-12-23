from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
p=(root/'src/server/game/Entities/Player/Player.cpp').read_text();f=(root/'src/server/coa/AscensionFreePick.cpp').read_text()
remove=block(p,'void Player::removeSpell(');remove=remove[:remove.index('    // xinef: this is used for talents')]+ '}\n'
restore=block(p,'void Player::_learnSpell(');a=restore.index('    if (uint32 nextSpell');b=restore.index('    // xinef: if we learn new spell',a);restore=restore[a:b]
rows=json.loads(Path(__file__).with_name('rank-chains.json').read_text());assert len(rows)==42
catalog=','.join('{'+','.join(str(r['spell']) for r in e['chain'])+'}' for e in rows)
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
#include <cstdio>
using uint32=std::uint32_t;using uint8=std::uint8_t;
constexpr unsigned PLAYERSPELL_UNCHANGED=0,PLAYERSPELL_CHANGED=1,PLAYERSPELL_REMOVED=2,PLAYERSPELL_NEW=3,PLAYERSPELL_TEMPORARY=4,SPEC_MASK_ALL=255;
struct State{unsigned State=0,specMask=1;bool IsInSpec(unsigned spec)const{return specMask&(1u<<spec);}};using PlayerSpellMap=std::map<uint32,State*>;
using SpellsRequiringSpellMap=std::multimap<uint32,uint32>;using SpellsRequiringSpellMapBounds=std::pair<SpellsRequiringSpellMap::const_iterator,SpellsRequiringSpellMap::const_iterator>;
struct Manager{std::map<uint32,uint32> next,first;SpellsRequiringSpellMap requiresMap;uint32 GetNextSpellInChain(uint32 s){return next[s];}uint32 GetFirstSpellInChain(uint32 s){return first[s];}bool IsAdditionalTalentSpell(uint32){return false;}auto GetSpellsRequiringSpellBounds(uint32){return SpellsRequiringSpellMapBounds{requiresMap.end(),requiresMap.end()};}}manager;auto* sSpellMgr=&manager;
void* GetTalentSpellPos(uint32){return nullptr;}uint32 GetTalentSpellCost(uint32){return 0;}
struct Player{bool active=true;uint32 m_activeSpec=0;PlayerSpellMap m_spells;std::set<uint32> approved;
 ~Player(){for(auto [id,state]:m_spells)delete state;}
 bool HasSpell(uint32 s){auto it=m_spells.find(s);return it!=m_spells.end()&&it->second->State!=PLAYERSPELL_REMOVED&&it->second->IsInSpec(m_activeSpec);}
 uint32 GetLevel()const{return 80;}void learnSpell(uint32,bool=false);void removeSpell(uint32,uint8,bool);
};
namespace AscensionFreePick{
std::set<uint32> ClassSpells;std::vector<uint32> SpecializationSpells;struct Group{uint32 Parent;std::vector<uint32> Children;};std::vector<Group> LinkedSpellGroups;
bool Applies(Player const* p){return p&&p->active;}bool IsTalentRank(Player const*,uint32){return false;}uint32 LinkedSpellRequiredLevel(uint32){return 0;}bool RacialSpell(Player const*,uint32){return false;}
std::set<uint32> AuthorizedTalentSpells(Player const* p){return p->approved;}std::set<uint32> KnownEntries(Player const* p){return p->approved;}std::set<uint32> SelectedSpells(std::set<uint32> p){return p;}
struct SpellLearningScope{static bool Allows(Player const* p,uint32 s){return p->approved.contains(s);}};
@AUTH@
}
@REMOVE@
void Player::learnSpell(uint32 spellId,bool temporary){
 if(HasSpell(spellId))return;
 bool owned=m_spells.contains(spellId)&&m_spells[spellId]->State!=PLAYERSPELL_REMOVED;
 if(!AscensionFreePick::CanLearnSpell(this,spellId,temporary,owned))return;
 if(!m_spells.contains(spellId))m_spells[spellId]=new State;
 m_spells[spellId]->State=PLAYERSPELL_UNCHANGED;m_spells[spellId]->specMask|=1u<<m_activeSpec;
 @RESTORE@
}
void saveReload(Player const& from,Player& to){to.approved=from.approved;for(auto [id,state]:from.m_spells)if(state->State!=PLAYERSPELL_REMOVED){to.m_spells[id]=new State(*state);to.m_spells[id]->State=PLAYERSPELL_UNCHANGED;}}
int main(){std::vector<std::vector<uint32>> chains={@CATALOG@};unsigned cases=0;
for(auto const& ranks:chains){manager.next.clear();manager.first.clear();AscensionFreePick::ClassSpells={ranks.begin(),ranks.end()};for(unsigned i=0;i<ranks.size();++i){manager.first[ranks[i]]=ranks.front();manager.next[ranks[i]]=i+1<ranks.size()?ranks[i+1]:0;}
 for(unsigned n=1;n<=ranks.size();++n){Player p;p.approved={ranks.begin(),ranks.end()};for(auto id:ranks)p.learnSpell(id);for(auto id:ranks)assert(p.HasSpell(id));p.approved.clear();p.removeSpell(ranks.front(),SPEC_MASK_ALL,false);for(auto id:ranks){assert(!p.HasSpell(id));assert(!p.m_spells.contains(id)||p.m_spells[id]->State==PLAYERSPELL_REMOVED);}Player loaded;saveReload(p,loaded);assert(loaded.m_spells.empty());loaded.approved={ranks.begin(),ranks.begin()+n};for(unsigned i=0;i<n;++i)loaded.learnSpell(ranks[i]);for(unsigned i=0;i<ranks.size();++i)assert(loaded.HasSpell(ranks[i])==(i<n));for(unsigned cycle=0;cycle<2;++cycle){loaded.removeSpell(ranks.front(),SPEC_MASK_ALL,false);for(unsigned i=0;i<n;++i)loaded.learnSpell(ranks[i]);for(unsigned i=0;i<ranks.size();++i)assert(loaded.HasSpell(ranks[i])==(i<n));}++cases;}
 Player other;other.approved={ranks.begin(),ranks.end()};for(auto id:ranks){other.learnSpell(id);other.m_spells[id]->specMask=3;}other.removeSpell(ranks.front(),1,false);for(auto id:ranks){assert(other.m_spells[id]->specMask==2&&other.m_spells[id]->State!=PLAYERSPELL_REMOVED);}Player saved;saveReload(other,saved);saved.m_activeSpec=1;for(auto id:ranks)assert(saved.HasSpell(id));
 Player grant;grant.approved={ranks.back()};grant.learnSpell(ranks.back());assert(grant.HasSpell(ranks.back()));assert(AscensionFreePick::CanLearnSpell(&grant,ranks.back(),false,true));
 Player unowned;assert(!AscensionFreePick::CanLearnSpell(&unowned,ranks.front(),false,false));unowned.active=false;assert(AscensionFreePick::CanLearnSpell(&unowned,ranks.front(),false,false));
}
std::printf("PASS42 original Shadowseer ability chains, %u lower-rank cycles: native recursive removal/state deletion, reload without removed historical ranks, native restoration, preserved other-spec bits and independent authorization.\n",cases);
}
'''.replace('@AUTH@',block(f,'bool CanLearnSpell(')).replace('@REMOVE@',remove).replace('@RESTORE@',restore).replace('@CATALOG@',catalog)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('Scope: exact native removal prefix through record state handling, CanLearnSpell and historical next-rank recursion; Player storage/SQL serialization/active aura cleanup and talent-based dependencies are adapters. Actual rank levels covered by ability-login suite; grant revocation is not asserted to remove independently owned spells.')

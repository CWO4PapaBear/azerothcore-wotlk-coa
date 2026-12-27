from pathlib import Path
import re,subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def statement(s,key):
 a=s.index(key);return s[a:s.index(';',a)+1]
f=(root/'src/server/coa/AscensionFreePick.cpp').read_text();w=(root/'src/server/coa/AscensionWildcard.cpp').read_text();c=(root/'src/server/coa/AscensionCompat.cpp').read_text()
learn=c[c.index('  void OnPlayerLearnSpell(Player *player, uint32 spellId)'):];forget=c[c.index('  void OnPlayerForgotSpell(Player *player, uint32 spellId)'):]
login=c[c.index('  void OnPlayerLogin(Player *player) override'):]
constants=''
for name in ['AUTO_SHOT_ENTRY_SPELL','AUTO_SHOT_SPELL','TAME_BEAST_ENTRY_SPELL','CAT_FORM_SPELL','BEAR_FORM_SPELL']:
 match=re.search(r'constexpr uint32 '+name+r' = (\d+);',w);assert match;constants+=match.group(0)+'\n'
code=r'''
#include "AscensionFreePickLinkedSpells.h"
#include "Area52CompanionTraining.h"
#include <cassert>
#include <algorithm>
#include <array>
#include <map>
#include <set>
#include <string>
#include <vector>
using uint32=unsigned;
constexpr unsigned SPEC_MASK_ALL=255,SKILL_RUNEFORGING=1;
struct Player;void Learned(Player*,unsigned);void Forgotten(Player*,unsigned);
struct Session{bool logout=false;bool PlayerLogout(){return logout;}};
struct Setting{unsigned value=0;};struct Player{bool applies=true,inworld=true,realm=true,wild=false,reverse=false;unsigned level=80,learns=0,removes=0,saves=0,depth=0,maxdepth=0;Session session;std::set<unsigned>spells;std::map<std::string,Setting>settings;bool HasSpell(unsigned id)const{return spells.contains(id);}bool IsInWorld(){return inworld;}Session*GetSession(){return &session;}unsigned GetLevel(){return level;}Setting GetPlayerSetting(std::string const&s,unsigned){return settings[s];}void UpdatePlayerSetting(std::string const&s,unsigned,unsigned v){settings[s].value=v;}void learnSpell(unsigned id){if(spells.insert(id).second){++learns;assert(++depth<500);maxdepth=std::max(depth,maxdepth);Learned(this,id);--depth;}}void removeSpell(unsigned id,unsigned,bool){if(spells.erase(id)){++removes;assert(++depth<500);Forgotten(this,id);--depth;}}bool HasSkill(unsigned){return false;}void LearnDefaultSkill(unsigned,unsigned){}void SetSkill(unsigned,unsigned,unsigned,unsigned){}void SaveToDB(bool,bool){++saves;}};
struct SpellInfo{unsigned BaseLevel=0,SpellLevel=0;};struct Manager{SpellInfo info;SpellInfo const*GetSpellInfo(unsigned id){return id?&info:nullptr;}}manager;auto*sSpellMgr=&manager;
namespace AscensionFreePick{struct Entry{std::vector<unsigned>Spells;};struct KnownEntry{unsigned EntryId,Rank;};struct Catalog{std::map<unsigned,Entry>Entries;}Data;std::set<unsigned>ClassSpells;std::map<Player*,std::vector<KnownEntry>>selections;auto KnownEntries(Player*p){return selections[p];}bool Applies(Player const*p){return p&&p->applies;}bool SynchronizeTalentRanks(Player*){return false;}struct SpellLearningScope{SpellLearningScope(Player*,std::set<unsigned>const&){}};
@LEVEL@
@PARENT@
@SYNC@
}
namespace Wildcard{bool IsRealmHero(Player const*p){return p->realm;}bool IsWildcardHero(Player const*p){return p->wild;}
@CONSTANTS@
@ENTRYSTRUCT@;
@ENTRIES@;
struct LoadedState{std::set<unsigned>RankRoots;std::map<unsigned,std::vector<unsigned>>RankLadders;}Loaded;
void RememberTrainedRank(Player*,unsigned){}void RestoreTrainedRanks(Player*,unsigned){}void GiveStartingKit(Player*){}void GiveDiceOfDestiny(Player*){}void LearnFirstSpecialization(Player*){}void GiveSpecializationCache(Player*){}void SendLoginState(Player*){}
@GRANT@
void RaiseTalentsToFullRank(Player*){}
struct Script{@LEARN@ @FORGET@ @LOGIN@}script;
}
void CompatLearn(Player*player,unsigned spellId){@COMPATLEARN@}
void CompatForgot(Player*player,unsigned spellId){@COMPATFORGET@}
void CompatLogin(Player*player){@COMPATLOGIN@}
void Learned(Player*p,unsigned id){if(p->reverse){CompatLearn(p,id);Wildcard::script.OnPlayerLearnSpell(p,id);}else{Wildcard::script.OnPlayerLearnSpell(p,id);CompatLearn(p,id);}}
void Forgotten(Player*p,unsigned id){if(p->reverse){CompatForgot(p,id);Wildcard::script.OnPlayerForgotSpell(p,id);}else{Wildcard::script.OnPlayerForgotSpell(p,id);CompatForgot(p,id);}}
void Select(Player&p,unsigned parent){AscensionFreePick::Data.Entries[parent]={{parent}};AscensionFreePick::selections[&p]={{parent,1}};p.learnSpell(parent);}
void Unselect(Player&p,unsigned parent){AscensionFreePick::selections[&p].clear();p.removeSpell(parent,255,false);}
unsigned Ownership(Player&p,unsigned child){return p.GetPlayerSetting("core.freepick.companion."+std::to_string(child),0).value;}
int main(){using namespace AscensionFreePick;bool feral=false;for(auto const&g:LinkedSpellGroups){ClassSpells.insert(g.Parent);feral|=g.Parent==49377;for(unsigned child:g.Children)if(child)assert(!IsLinkedSpellParent(child));}assert(feral);
for(bool reverse:{false,true})for(auto const&g:LinkedSpellGroups){std::vector<unsigned>children;for(unsigned child:g.Children)if(child)children.push_back(child);for(unsigned mode:{0u,1u,2u,3u}){Player p;p.reverse=reverse;if(mode)for(unsigned child:children){p.spells.insert(child);if(mode==1||mode==2)p.UpdatePlayerSetting("core.freepick.companion."+std::to_string(child),0,mode);}Select(p,g.Parent);for(unsigned child:children){assert(p.HasSpell(child));assert(Ownership(p,child)==(mode==2||mode==3?2u:1u));}auto learned=p.learns;Wildcard::GrantEntrySpells(&p);assert(!SynchronizeLinkedSpells(&p)&&p.learns==learned);Unselect(p,g.Parent);for(unsigned child:children)assert(p.HasSpell(child)==(mode==2||mode==3));auto removed=p.removes;Wildcard::script.OnPlayerForgotSpell(&p,g.Parent);assert(!SynchronizeLinkedSpells(&p)&&p.removes==removed);Select(p,g.Parent);for(unsigned child:children)assert(p.HasSpell(child));assert(p.maxdepth<100);selections.erase(&p);}}
for(bool reverse:{false,true}){Player p;p.reverse=reverse;p.inworld=false;Select(p,49377);assert(!p.HasSpell(16979)&&!p.HasSpell(49376));Wildcard::script.OnPlayerLogin(&p);assert(!p.HasSpell(16979));p.inworld=true;if(reverse){CompatLogin(&p);Wildcard::script.OnPlayerLogin(&p);}else{Wildcard::script.OnPlayerLogin(&p);CompatLogin(&p);}assert(p.HasSpell(16979)&&p.HasSpell(49376)&&Ownership(p,16979)==1);auto n=p.learns;CompatLogin(&p);Wildcard::script.OnPlayerLogin(&p);assert(p.learns==n);p.session.logout=true;Unselect(p,49377);assert(p.HasSpell(16979));p.session.logout=false;assert(SynchronizeLinkedSpells(&p)&&!p.HasSpell(16979));selections.erase(&p);}
Player other;other.applies=false;other.learnSpell(49377);assert(other.HasSpell(16979)&&other.HasSpell(49376));other.removeSpell(49377,255,false);assert(!other.HasSpell(16979)&&!other.HasSpell(49376));Player unlinked;unlinked.learnSpell(850073);assert(unlinked.HasSpell(939300));unlinked.removeSpell(850073,255,false);assert(!unlinked.HasSpell(939300));Player multiple;selections[&multiple]={{5487,1},{33917,1},{49377,1}};Data.Entries[5487]={{5487}};Data.Entries[33917]={{33917}};Data.Entries[49377]={{49377}};multiple.learnSpell(5487);multiple.learnSpell(33917);multiple.learnSpell(49377);assert(multiple.HasSpell(779)&&multiple.HasSpell(33878)&&multiple.HasSpell(16979));multiple.spells.erase(49376);assert(SynchronizeLinkedSpells(&multiple)&&multiple.HasSpell(49376));assert(!SynchronizeLinkedSpells(&multiple));}
'''
for k,v in [('LEVEL',block(f,'std::uint32_t LinkedSpellRequiredLevel(')),('PARENT',block(f,'bool IsLinkedSpellParent(')),('SYNC',block(f,'bool SynchronizeLinkedSpells(')),('CONSTANTS',constants),('ENTRYSTRUCT',block(w,'struct EntrySpells')),('ENTRIES',block(w,'constexpr std::array<EntrySpells, 86> ENTRY_SPELLS')),('GRANT',block(w,'void GrantEntrySpells(')),('LEARN',block(w,'void OnPlayerLearnSpell(').replace(' override','')),('FORGET',block(w,'void OnPlayerForgotSpell(').replace(' override','')),('LOGIN',block(w,'void OnPlayerLogin(').replace(' override','')),('COMPATLEARN',statement(learn,'    if (AscensionFreePick::IsLinkedSpellParent(spellId))')),('COMPATFORGET',statement(forget,'    if (AscensionFreePick::IsLinkedSpellParent(spellId))')),('COMPATLOGIN',statement(login,'      if (AscensionFreePick::SynchronizeLinkedSpells(player))'))]:code=code.replace('@'+k+'@',v)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Wildcard Grant/Learn/Forgot/Login +native shared IsLinkedParent/SynchronizeLinkedSpells/levelgate and actual Compat callbackbranches: everylinkedgroup, bothscriptorders, source0missing/known+1/2, repeatedremove/relearn, multigroup, lateinworld/login/logoutdeferral, missingchildrestore, nonArea52/unlinkedWildcard. Storage/realmeligibility/rankauthorization/SpellLearningScope are adapters; no DBcommit or gameplayclaim.')

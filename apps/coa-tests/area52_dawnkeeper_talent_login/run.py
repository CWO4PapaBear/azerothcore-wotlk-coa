from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
native=(root/'src/server/coa/AscensionFreePick.cpp').read_text();player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();storage=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text();settings=(root/'src/server/game/Entities/Player/PlayerSettings.cpp').read_text();entries=[r for r in json.loads((scope/'queue.json').read_text()) if r['kind']=='talent'];records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for id in records:setup.append('manager.info['+id+']={'+id+'};')
for entry in entries:
 ranks=entry['all_ranks'];setup.append('Data.Entries['+str(entry['id'])+'].Spells={'+','.join(map(str,ranks))+'};')
 for i,id in enumerate(ranks):setup.append('manager.first['+str(id)+']='+str(ranks[0])+';manager.next['+str(id)+']='+str(ranks[i+1] if i+1<len(ranks) else 0)+';TalentSpells.insert('+str(id)+');ClassSpells.insert('+str(id)+');')
base=(root/'apps/coa-tests/area52_dawnkeeper_talent_lifecycle/shield_lifecycle.cpp').read_text().split('int main(){')[0];a=base.index('void select(Player&');base=base[:a]
base=base.replace('#include <iostream>','#include <iostream>\n#include <array>\n#include <charconv>\n#include <memory>\n#include <optional>\n#include <sstream>\n#include <string_view>\n#include <type_traits>')
base=base.replace('using uint32=std::uint32_t;','using uint32=std::uint32_t;using uint8=std::uint8_t;\n@SUPPORT@')
base=base.replace('std::map<unsigned,unsigned> next;','std::map<unsigned,unsigned> next,first;')
base=base.replace('std::set<unsigned> approved,auras,activeGrants;','std::map<std::string,PlayerSettingVector>m_charSettingsMap;\n void _LoadCharacterSettings(PreparedQueryResult);void _LoadSpells(PreparedQueryResult);PlayerSettingVector const*FindPlayerSettings(std::string const&)const;\n unsigned getClass()const{return CLASS_HERO;}void LearnDefaultSkills(){}void LearnCustomSpells(){}void restoreLogin(Holder const&);void addSpell(unsigned id,uint8,bool){learnSpell(id);}\n std::set<unsigned> approved,auras,activeGrants;')
base=base.replace('if(manager.next.contains(id))for(auto [rank,next]:manager.next)auras.erase(rank);','if(manager.first.contains(id))for(auto [rank,first]:manager.first)if(first==manager.first.at(id))auras.erase(rank);')
old='std::set<unsigned> KnownEntries(Player const* p){return p->approved;}\nstd::set<unsigned> SelectedSpells(std::set<unsigned> s){return s;}';assert old in base
declarations='''constexpr char SelectionSetting[]="core.ascension_freepick_entries";
struct KnownEntry{unsigned EntryId,Rank,ChosenRank=0;bool Extra=false;unsigned Order=0;};
struct Entry{std::vector<unsigned>Spells;};struct Catalog{std::map<unsigned,Entry>Entries;}Data;
bool Enabled(){return true;}std::vector<KnownEntry>KnownEntries(Player const*);std::set<unsigned>SelectedSpells(std::vector<KnownEntry>const&);
'''
base=base.replace(old,declarations)
base=base.replace('struct SpellLearningScope {static bool Allows','struct SpellLearningScope {SpellLearningScope(Player*,std::set<unsigned>const&){}static bool Allows')
functions='\n'.join(block(native,key) for key in ['std::vector<KnownEntry> KnownEntries(','std::set<std::uint32_t> SelectedSpells(','bool IsTalentRank(','std::set<std::uint32_t> AuthorizedTalentSpells(','bool CanLearnSpell(','static bool SynchronizeStewardTalentHelpers(','static bool SynchronizeThreatCapstones(','bool SynchronizeTalentRanks('])
restore=block(player,'void Player::_learnSpell(');a=restore.index('    if (uint32 nextSpell');restore=restore[a:restore.index('    // xinef: if we learn new spell',a)]
removal=player[player.index('    if (itr->second->specMask == 0 && (AscensionFreePick::'):];removal=removal[:removal.index('\n    {')].strip()[4:-1]
support=r'''
struct PlayerSetting{uint32 value=0;PlayerSetting()=default;PlayerSetting(uint32 v):value(v){}};using PlayerSettingVector=std::vector<PlayerSetting>;
struct Field{std::string text;template<class T>T Get(){if constexpr(std::is_same_v<T,std::string>)return text;else return static_cast<T>(std::stoul(text));}};
struct Result{std::vector<std::array<Field,2>>rows;unsigned index=0;Field*Fetch(){return rows.at(index).data();}bool NextRow(){return ++index<rows.size();}};using PreparedQueryResult=std::shared_ptr<Result>;
constexpr unsigned CONFIG_PLAYER_SETTINGS_ENABLED=1,CLASS_HERO=10,PLAYER_LOGIN_QUERY_LOAD_CHARACTER_SETTINGS=1,PLAYER_LOGIN_QUERY_LOAD_SPELLS=2;
struct World{bool enabled=true;bool getBoolConfig(unsigned){return enabled;}}world,*sWorld=&world;
struct Holder{PreparedQueryResult settings,spells;PreparedQueryResult GetPreparedResult(unsigned key)const{return key==1?settings:spells;}};
namespace Acore{std::vector<std::string_view>Tokenize(std::string const&data,char sep,bool){std::vector<std::string_view>out;std::string_view s=data;while(!s.empty()){auto i=s.find(sep);out.push_back(s.substr(0,i));if(i==s.npos)break;s.remove_prefix(i+1);}return out;}template<class T>std::optional<T>StringTo(std::string_view text){T n{};auto[p,e]=std::from_chars(text.data(),text.data()+text.size(),n);if(e!=std::errc{}||p!=text.data()+text.size())return {};return n;}}
namespace PlayerSettingsStore{@PARSE@ @SERIALIZE@}
'''.replace('@PARSE@',block(settings,'PlayerSettingVector ParseSettingsData(')).replace('@SERIALIZE@',block(settings,'std::string SerializeSettingsData('))
base=base.replace('@SUPPORT@',support).replace('FUNCTIONS',functions).replace('REMOVAL',removal).replace('RESTORE',restore)
load=block(storage,'bool Player::LoadFromDB(');a=load.index('    bool const earlyFreePickSettings');b=load.index('    _LoadTalents(',a);order=load[a:b];assert order.index('_LoadCharacterSettings')<order.index('_LoadSpells')
compat=(root/'src/server/coa/AscensionCompat.cpp').read_text();login=block(compat,'void OnPlayerLogin(Player *player) override');assert 'AscensionFreePick::SynchronizeLinkedSpells(player)' in login
linked=block(native,'bool SynchronizeLinkedSpells(');assert 'bool changed = SynchronizeTalentRanks(player);' in linked
base+='\n'+block(settings,'void Player::_LoadCharacterSettings(')+'\n'+block(settings,'PlayerSettingVector const* Player::FindPlayerSettings(')+'\n'+block(storage,'void Player::_LoadSpells(')+'\nvoid Player::restoreLogin(Holder const&holder){'+order+'}\n'
base+=r'''
PreparedQueryResult settingsRow(std::string const&text){auto r=std::make_shared<Result>();r->rows.push_back({Field{"core.ascension_freepick_entries"},Field{text}});r->rows.push_back({Field{"optional.preferences"},Field{"12 34"}});return r;}
PreparedQueryResult spellsRow(std::vector<unsigned>const&ranks){auto r=std::make_shared<Result>();for(unsigned id:ranks)r->rows.push_back({Field{std::to_string(id)},Field{"1"}});return r;}
void check(Player const&p,std::vector<unsigned>const&ranks,unsigned n){for(unsigned i=0;i<ranks.size();++i){assert(p.HasSpell(ranks[i])==(i<n));assert(p.HasAura(ranks[i])==(n&&i==n-1));}}
int main(){using namespace AscensionFreePick;@SETUP@
 unsigned cases=0;
 for(auto const&[entry,data]:Data.Entries){auto const&ranks=data.Spells;for(unsigned n=1;n<=ranks.size();++n){
  std::string raw=std::to_string(entry*10+n)+" ";Player p;p.inWorld=false;assert(!CanLearnSpell(&p,ranks[0],false,false));Holder holder{settingsRow(raw),spellsRow(ranks)};p.restoreLogin(holder);assert(KnownEntries(&p).size()==1);assert(PlayerSettingsStore::SerializeSettingsData(*p.FindPlayerSettings(SelectionSetting))==raw);p.inWorld=true;SynchronizeTalentRanks(&p);check(p,ranks,n);assert(!SynchronizeTalentRanks(&p));p.auras.clear();assert(SynchronizeTalentRanks(&p));check(p,ranks,n);assert(!SynchronizeTalentRanks(&p));
  Player missing;missing.inWorld=false;missing.restoreLogin({settingsRow(raw),nullptr});assert(missing.auras.empty());missing.inWorld=true;assert(SynchronizeTalentRanks(&missing));check(missing,ranks,n);assert(!SynchronizeTalentRanks(&missing));
  p._LoadCharacterSettings(settingsRow(std::to_string(entry*10+1)+" "));SynchronizeTalentRanks(&p);check(p,ranks,1);p._LoadCharacterSettings(settingsRow("9999991 0 "+std::to_string(entry*10+9)+" "));assert(KnownEntries(&p).empty());SynchronizeTalentRanks(&p);check(p,ranks,0);++cases;
 }}
 std::string combined;std::vector<unsigned>saved;for(auto const&[entry,data]:Data.Entries){combined+=std::to_string(entry*10+data.Spells.size())+" ";saved.insert(saved.end(),data.Spells.begin(),data.Spells.end());}
 Player all;all.inWorld=false;world.enabled=false;all.restoreLogin({settingsRow(combined),spellsRow(saved)});assert(!all.FindPlayerSettings("optional.preferences"));assert(KnownEntries(&all).size()==23);all.inWorld=true;SynchronizeTalentRanks(&all);for(auto const&[entry,data]:Data.Entries)check(all,data.Spells,data.Spells.size());assert(!SynchronizeTalentRanks(&all));all.auras.clear();assert(SynchronizeTalentRanks(&all));assert(!SynchronizeTalentRanks(&all));assert(PlayerSettingsStore::SerializeSettingsData(*all.FindPlayerSettings(SelectionSetting))==combined);
 all._LoadCharacterSettings(nullptr);assert(KnownEntries(&all).empty());assert(SynchronizeTalentRanks(&all));for(auto const&[entry,data]:Data.Entries)check(all,data.Spells,0);
 std::cout<<"PASS actual saved setting parse/load/reader/selection +native spell loader in real early-settings ordering; all23talents everyrank and combined, missing records/auras, stale higher and invalid ranks, repeated restoration, core settings retained when preferences disabled; cases="<<cases<<std::endl;
}
'''.replace('@SETUP@','\n'.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(base);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('LIMIT DB rows, token/unsigned conversion, Player add/learn/passive application and unrelated services adapted. Actual native settings Parse/Serialize/Load/Find, KnownEntries/SelectedSpells, CanLearnSpell/AuthorizedTalentSpells/SynchronizeTalentRanks/_LoadSpells and LoadFromDB early-settings fragment execute. Post-login caller-to-linked-to-talent wiring traced. Effect magnitude and async mystic ordering qualified separately; no gameplay execution.')

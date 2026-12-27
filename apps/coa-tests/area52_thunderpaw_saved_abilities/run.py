from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3]
scope=Path(os.environ['THUNDERPAW_SCOPE'])
def function(text,signature):
    start=text.index(signature)
    end=text.index('{',start)+1
    depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}')
        end+=1
    return text[start:end]
freepick=(root/'src/server/coa/AscensionFreePick.cpp').read_text()
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
settings=(root/'src/server/game/Entities/Player/PlayerSettings.cpp').read_text()
storage=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text()
compat=(root/'src/server/coa/AscensionCompat.cpp').read_text()
early=storage.index('bool const earlyFreePickSettings')
assert storage.index('_LoadCharacterSettings(',early)<storage.index('_LoadSpells(',early)
login=compat[compat.index('  void OnPlayerLogin(Player *player) override {'):]
login=login[:login.index('\n  void OnPlayerLevelChanged')]
assert 'AscensionFreePick::SynchronizeLinkedSpells(player)' in login
linked=function(freepick,'bool SynchronizeLinkedSpells(')
assert 'bool changed = SynchronizeTalentRanks(player);' in linked
base=(root/'apps/coa-tests/area52_storm_giant_talent_lifecycle/shield_lifecycle.cpp').read_text().split('int main(){')[0]
base=base.replace('#include <iostream>','#include <iostream>\n#include <array>\n#include <charconv>\n#include <memory>\n#include <optional>\n#include <sstream>\n#include <string_view>\n#include <type_traits>\n#include <utility>')
prefix=Path(__file__).with_name('settings-prefix.cpp').read_text()
convert=(root/'src/common/Utilities/StringConvert.h').read_text()
integral='template <typename T>\n'+function(convert,'struct For<T, std::enable_if_t<std::is_integral_v<T>')+';'
wrapper='template <typename Result, typename... Params>\n'+function(convert,'Optional<Result> StringTo(')
tokenize=function((root/'src/common/Utilities/Tokenize.cpp').read_text(),'std::vector<std::string_view> Acore::Tokenize(')
prefix=prefix.replace('@INTEGRAL@',integral).replace('@WRAPPER@',wrapper).replace('@TOKENIZE@',tokenize)
prefix+='\nnamespace PlayerSettingsStore {\n'+function(settings,'PlayerSettingVector ParseSettingsData(')+'\n'+function(settings,'std::string SerializeSettingsData(')+'\n}\n'
base=base.replace('struct SpellInfo {',prefix+'\nstruct SpellInfo {',1)
base=base.replace('std::map<unsigned,unsigned> next;', 'std::map<unsigned,unsigned> next,roots;')
base=base.replace(' bool HasSpell(unsigned id) const', ' std::map<std::string,PlayerSettingVector> m_charSettingsMap;\n PlayerSettingVector const* FindPlayerSettings(std::string const&) const;\n void _LoadCharacterSettings(PreparedQueryResult);\n bool HasSpell(unsigned id) const',1)
base=base.replace('struct Player {', 'struct Player {Session session;bool sessionAvailable=true;Session* GetSession(){return sessionAvailable?&session:nullptr;}')
base=base.replace('if (manager.next.contains(id))for(auto [rank,next]:manager.next)auras.erase(rank);','if(manager.next.contains(id))for(auto [rank,next]:manager.next)if(manager.roots.at(rank)==manager.roots.at(id))auras.erase(rank);')
base=base.replace('namespace AscensionMysticEnchant {',function(settings,'void Player::_LoadCharacterSettings(')+'\n'+function(settings,'PlayerSettingVector const* Player::FindPlayerSettings(')+'\nnamespace AscensionMysticEnchant {',1)
old='std::set<unsigned> KnownEntries(Player const* p){return p->approved;}\nstd::set<unsigned> SelectedSpells(std::set<unsigned> s){return s;}\nvoid ExpandGrantedSpells(std::set<unsigned>&,bool) {}'
assert old in base
new='struct KnownEntry {uint32 EntryId,Rank,ChosenRank;bool Extra;uint32 Order;};\nstruct Entry {std::vector<uint32> Spells;};\nstruct Catalog {std::map<uint32,Entry> Entries;} Data;\nconstexpr char SelectionSetting[]="core.ascension_freepick_entries";\nvoid ExpandGrantedSpells(std::set<unsigned>&,bool) {}\n'
new+=function(freepick,'std::vector<KnownEntry> KnownEntries(')+'\n'+function(freepick,'std::set<std::uint32_t> SelectedSpells(')
base=base.replace(old,new)
header=(root/'src/server/coa/AscensionFreePick.h').read_text()
rules=(root/'src/server/coa/AscensionFreePickRules.cpp').read_text()
oldscope='struct SpellLearningScope {static bool Allows(Player const* p,unsigned s){return p->approved.contains(s);}};'
assert oldscope in base
scope_native=function(header,'class SpellLearningScope')+';\n'
scope_native+=rules[rules.index('thread_local SpellLearningScope'):rules.index('\nnamespace\n{')]
base=base.replace(oldscope,scope_native)

functions='\n'.join(function(freepick,name) for name in ['bool IsTalentRank(', 'std::set<std::uint32_t> AuthorizedTalentSpells(', 'bool CanLearnSpell(', 'bool RestoreSelectedAbilitiesForLogin(', 'static bool SynchronizeStewardTalentHelpers(', 'static bool SynchronizeThreatCapstones(', 'bool SynchronizeTalentRanks('])
restore=function(player,'void Player::_learnSpell(')
start=restore.index('    if (uint32 nextSpell')
restore=restore[start:restore.index('    // xinef: if we learn new spell',start)]
removal=player[player.index('    if (itr->second->specMask == 0 && (AscensionFreePick::'):]
removal=removal[:removal.index('\n    {')].strip()[4:-1]
base=base.replace('FUNCTIONS',functions).replace('REMOVAL',removal).replace('RESTORE',restore)
entries=[item for item in json.loads((scope/'queue.json').read_text()) if item['kind']=='ability']
assert len(entries)==46
catalog=[]
for item in entries:
    ranks=item['all_ranks']
    catalog.append('{'+str(item['id'])+',{'+','.join(map(str,item['ca']['ranks']))+'},{'+','.join(map(str,ranks))+'}}')
main=Path(__file__).with_name('main.cpp').read_text().replace('@CATALOG@',','.join(catalog))
code=base+'\n'+main
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS all46ability selected-root restore from native SQL settings parser/reader before map entry: repeat, missing/removed roots, null session/not-loading/in-world/other-realm guards, optional-preferences disabled, parser roundtrip, unknown settings and unselected talent exclusion. Unpurchased higher ranks are not granted; unrelated spells persist. Native learning guard/scope execute; Player/session/SQL and linked dependency expansion remain adapters. Native hook ordering is source evidence, effect behavior and purchased-rank persistence are separate gates.')

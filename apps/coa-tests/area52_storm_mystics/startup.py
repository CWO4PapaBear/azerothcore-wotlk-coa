from pathlib import Path
import json
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
task = Path(__file__).resolve().parent

def extract(text, signature):
    start = text.index(signature)
    end = text.index('{', start) + 1
    depth = 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]

wire = (root / 'src/server/coa/AscensionMysticEnchant.cpp').read_text()
catalog = (root / 'src/server/coa/AscensionMysticEnchantCatalog.cpp').read_text()
load = extract(wire, 'void LoadConnections()')
prefix = load[:load.index('    std::map<std::uint32_t, SpellNode> graph;')]
branch = extract(load, '        if (spell == Area52StormMystics::Discharge ||')
startup = extract(wire[wire.index('class MysticWorld'):], 'void OnStartup()').replace(' override', '')
code = (task / 'storm_harness.cpp').read_text().split('int main()')[0]
code = code.replace('@NATIVE@', (root / 'src/server/coa/Area52StormMystics.inc').read_text())
code = code.replace('namespace AscensionFreePick {', 'namespace AscensionFreePick {bool enabled=false;bool Enabled(){return enabled;}')
rows = json.loads((task / 'records.json').read_text())
rows.update(json.loads((task / 'dependencies.json').read_text()))
init = []
for key, row in rows.items():
    fields = row['fields']
    init.append(f'{{auto& info=manager.rows[{key}];info.Id={key};')
    for slot in range(3):
        init.append(f'info.Effects[{slot}].Effect={fields[71+slot]};info.Effects[{slot}].ApplyAuraName={fields[95+slot]};info.Effects[{slot}].TriggerSpell={fields[116+slot]};')
    init.append('}')
code = code.replace('@RECORDS@', '\n'.join(init))
code += '''
namespace Area52TrickClient {void InitializeCatalog(){}}
namespace Area52TrickShots {void RefreshMetadata(){}}
bool Active=false,catalogReady=false,configured=true;
std::map<uint32,uint32> Connected;
std::set<uint32> TestAccess;
struct DataType {} Data;
struct Config {template<class T>T GetOption(char const*,T){return configured;}} config;
Config* sConfigMgr=&config;
char const* GetClientDBCPath(char const* path){return path;}
bool LoadCatalog(DataType&,char const*){return catalogReady;}
void RefreshTestAccess(){}
struct SpellNode {bool Supported=false;std::set<uint32> Dependencies;};
'''
code += extract(catalog, 'bool ResolveNative(') + '\n'
code += prefix + ' for(uint32 spell:{954035u,954218u,982875u}){' + branch + '}Active=true;}\n' + startup
code += '''
int main()
{
    std::map<uint32,SpellNode> original={{954035,{false,{954036}}},{954036,{true,{}}}};
    assert(!ResolveNative(954035,original));
    OnStartup();assert(!Active&&Connected.empty());
    AscensionFreePick::enabled=true;OnStartup();assert(!Active&&Connected.empty());
    catalogReady=true;OnStartup();assert(Active&&Connected.empty());
    records();OnStartup();assert(Connected.empty());
    area52_storm_mystic_metadata metadata;
    Area52MysticRealm::enabled=false;
    for(auto& [id,info]:manager.rows){metadata.OnLoadSpellCustomAttr(&info);(void)id;}
    OnStartup();assert(Connected.empty());
    Area52MysticRealm::enabled=true;
    for(auto& [id,info]:manager.rows){metadata.OnLoadSpellCustomAttr(&info);(void)id;}
    OnStartup();assert(Connected.size()==3);
    OnStartup();assert(Connected.size()==3);
    manager.admission=false;OnStartup();assert(!Connected.contains(954035)&&Connected.size()==2);
    manager.admission=true;scripts.bound=false;OnStartup();assert(!Connected.contains(954035)&&Connected.size()==2);
    scripts.bound=true;OnStartup();assert(Connected.size()==3);
    for(uint32 dependency:{324u,6343u,46968u,26364u,1464u,23922u,53600u,954037u,954618u})
    {
        auto saved=manager.rows.at(dependency);manager.rows.erase(dependency);OnStartup();
        if(dependency==324||dependency==6343||dependency==46968)assert(!Connected.contains(954218));
        if(dependency==324||dependency==26364||dependency==1464||dependency==23922||dependency==53600)assert(!Connected.contains(982875));
        if(dependency==954037||dependency==954618)assert(!Connected.contains(954035));
        manager.rows[dependency]=saved;OnStartup();assert(Connected.size()==3);
    }
    catalogReady=false;OnStartup();assert(!Active&&Connected.empty());
    catalogReady=true;OnStartup();assert(Connected.size()==3);
    configured=false;OnStartup();assert(!Active&&Connected.empty());
    configured=true;AscensionFreePick::enabled=false;OnStartup();assert(!Active&&Connected.empty());
    AscensionFreePick::enabled=true;OnStartup();assert(Connected.size()==3);
}
'''
world = (root / 'src/server/game/World/World.cpp').read_text()
main = (root / 'src/server/apps/worldserver/Main.cpp').read_text()
assert main.index('sWorld->SetInitialWorldSettings()') < main.index('sScriptMgr->OnStartup()')
assert world.index('sSpellMgr->LoadSpellInfoCustomAttributes();') < world.index('sSpellMgr->LoadSpellProcs();') < world.index('sObjectMgr->LoadSpellScriptNames();') < world.index('sObjectMgr->ValidateSpellScripts();')
assert 'new area52_storm_mystic_casts();' in wire
assert 'new area52_storm_mystic_metadata();' in wire
assert 'RegisterSpellScript(spell_area52_supercharged);' in wire
assert load.index('HasArea52StormMysticHandlers') < load.index('if (!ResolveNative(spell, graph))')
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'startup.cpp').write_text(code)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', str(path / 'startup.cpp'), '-o', str(path / 'startup')], check=True)
    subprocess.run([str(path / 'startup')], check=True)
print('PASS actual MysticWorld OnStartup, LoadConnections readiness prefix/three selected admission branches, ResolveNative and production metadata/handler readiness: cold catalog/config, missing metadata/binding/proc/dependencies, repeat/reload and other-realm isolation. Readers, other catalog branches, ScriptMgr binding and proc storage are adapters; world startup ordering is source evidence, not an executed worldserver.')


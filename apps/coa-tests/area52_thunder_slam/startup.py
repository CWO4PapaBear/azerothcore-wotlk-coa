from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
task=Path(__file__).resolve().parent
def extract(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
wire=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
catalog=(root/'src/server/coa/AscensionMysticEnchantCatalog.cpp').read_text()
load=extract(wire,'void LoadConnections()')
prefix=load[:load.index('    std::map<std::uint32_t, SpellNode> graph;')]
branch=extract(load,'        if (spell == Area52ThunderSlam::Enchant)')
startup=extract(wire[wire.index('class MysticWorld'):],'void OnStartup()').replace(' override','')
code=(task/'harness.cpp').read_text().split('int main()')[0]
code=code.replace('@NATIVE@',(root/'src/server/coa/Area52ThunderSlam.inc').read_text()).replace('@LIFECYCLE@','').replace('@AIR@',(root/'src/server/coa/Area52AirAscendance.inc').read_text())
code=code.replace('namespace AscensionFreePick {','namespace AscensionFreePick { bool enabled=false; bool Enabled(){return enabled;}')
code+='''
namespace Area52TrickClient {void InitializeCatalog(){}}
namespace Area52TrickShots {void RefreshMetadata(){}}
bool Active=false,catalogReady=false,configured=true;
std::map<uint32,uint32> Connected;
std::set<uint32> TestAccess;
struct DataType {} Data;
struct Config { template<class T>T GetOption(char const*,T) { return configured; } } config;
Config* sConfigMgr=&config;
char const* GetClientDBCPath(char const* path) { return path; }
bool LoadCatalog(DataType&,char const*) { return catalogReady; }
void RefreshTestAccess() { }
struct SpellNode { bool Supported=false; std::set<uint32> Dependencies; };
'''
code+=extract(catalog,'bool ResolveNative(')+'\n'
code+=prefix+' for(uint32 spell:{978236u}) { '+branch+' } Active=true;}\n'+startup
records=json.loads((task/'records.json').read_text())
init='\n'.join('manager.rows['+str(id)+'].Id='+str(id)+';' for id in [978236, 978822, 978816, 978821, 909012, 983771, 978826, 978992, 978993, 978994, 978995, 978996, 978997, 978998, 978823, 979073, 979074, 979075, 979076, 979077, 979078, 979079, 978840, 979913, 979914, 979915, 979916, 979917, 979918, 979919])
code+='''
int main()
{
    std::map<uint32,SpellNode> original={{978236,{false,{978816}}},{978816,{true,{}}}};
    assert(!ResolveNative(978236,original));
    OnStartup();assert(!Active&&Connected.empty());
    catalogReady=true;OnStartup();assert(!Active&&Connected.empty());
    AscensionFreePick::enabled=true;OnStartup();assert(Active&&Connected.empty());
    INIT
    area52_thunder_slam_metadata metadata;
    for(auto& [id,info]:manager.rows) { metadata.OnLoadSpellCustomAttr(&info);(void)id; }
    OnStartup();assert(Connected.empty());
    for(uint32 id:Area52ThunderSlam::SlamRanks)manager.bonuses[id]={.15f,.15f};
    manager.bonuses[978840]={.13f,.13f};
    OnStartup();assert(Connected.contains(978236));
    OnStartup();assert(Connected.size()==1);
    manager.bonuses.erase(978840);OnStartup();assert(Connected.empty());
    configured=false;OnStartup();assert(!Active&&Connected.empty());
}
'''.replace('INIT',init)
world=(root/'src/server/game/World/World.cpp').read_text()
main=(root/'src/server/apps/worldserver/Main.cpp').read_text()
assert 'sSpellMgr->LoadSpellBonuses();' in world
assert main.index('sWorld->SetInitialWorldSettings()')<main.index('sScriptMgr->OnStartup()')
assert 'new area52_thunder_slam_casts();' in wire and 'new area52_thunder_slam_metadata();' in wire
assert load.index('HasArea52ThunderSlamHandlers')<load.index('if (!ResolveNative(spell, graph))')
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory);(path/'startup.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'startup.cpp'),'-o',str(path/'startup')],check=True)
    subprocess.run([str(path/'startup')],check=True)
print('PASS actual MysticWorld startup callback, LoadConnections readiness prefix/Thunder admission branch, ResolveNative and handler qualification: unready, missing metadata/SQL, ready, repeat, missing coefficient and disabled configuration. File readers, other catalog branches and native world startup are adapted; production call order is separately traced.')

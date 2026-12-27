from pathlib import Path
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3]
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
shaman=(root/'src/server/coa/AscensionHeroShaman.cpp').read_text()
config=function(shaman[shaman.index('class area52_wind_configuration'):],'    void OnAfterConfigLoad(').replace(' override','')
metadata=function((root/'src/server/coa/Area52WindTalents.inc').read_text(),'void ConfigureArea52WindTalents(')
main=(root/'src/server/apps/worldserver/Main.cpp').read_text()
assert main.index('sScriptMgr->Initialize();')<main.index('sWorld->SetInitialWorldSettings();')
world=(root/'src/server/game/World/World.cpp').read_text()
load=function(world,'void World::LoadConfigSettings(')
assert 'sScriptMgr->OnAfterConfigLoad(reload);' in load
initial=function(world,'void World::SetInitialWorldSettings(')
sequence=['LoadConfigSettings();','sSpellMgr->LoadSpellInfoStore();','sSpellMgr->LoadSpellInfoCorrections();','sSpellMgr->LoadSpellInfoCustomAttributes();','sSpellMgr->LoadSpellProcs();','sObjectMgr->LoadSpellScriptNames();']
positions=[initial.index(item) for item in sequence];assert positions==sorted(positions)
assert 'new area52_wind_configuration();' in shaman
assert 'new area52_wind_metadata();' in shaman
assert 'ConfigureArea52WindTalents(info);' in shaman
for name in ['aura_area52_lightning_mastery_generation','aura_area52_raw_power']:
    assert 'RegisterSpellScript('+name+');' in shaman
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONFIG@',config).replace('@METADATA@',metadata)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS cold-start config callback and native metadata execute before catalog/player readiness; enabled/disabled/class-model/realm-type transitions and all six corrected IDs. Native caller order and registrations traced. Does not execute database/DBC transport or whole world startup; SQL binding and script Validate behavior are separate gates.')

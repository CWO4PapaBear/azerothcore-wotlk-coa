from pathlib import Path
import json, subprocess, tempfile

root = Path(__file__).resolve().parents[3]
task = Path(__file__).resolve().parent
def function(text, signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]

rows = json.loads((task / 'records.json').read_text())
records = []
for key in ['978236', '978822', '978816', '978821', '909012', '983771', '978823', '979073', '979074', '979075', '979076', '979077', '979078', '979079', '978840', '979913', '979914', '979915', '979916', '979917', '979918', '979919'] + [str(n) for n in [978826,978992,978993,978994,978995,978996,978997,978998]]:
    row = rows[key]['fields']
    records.append('{ auto& i=manager.rows['+key+'];i.Id='+key+';i.StackAmount='+str(row[49])+';i.ProcCharges='+str(row[36])+';')
    for slot in range(3):
        records.append(f'i.Effects[{slot}].Effect={row[71+slot]};i.Effects[{slot}].ApplyAuraName={row[95+slot]};i.Effects[{slot}].TriggerSpell={row[116+slot]};')
    records.append('}')
native = (root / 'src/server/coa/Area52ThunderSlam.inc').read_text()
air_native = (root/'src/server/coa/Area52AirAscendance.inc').read_text()
code = (task / 'harness.cpp').read_text().replace('@NATIVE@',native).replace('@AIR@',air_native).replace('@RECORDS@','\n'.join(records))
wire=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
mystic=wire[wire.index('class MysticPlayer final'):]
events='\n'.join(function(mystic,signature).replace(' override','') for signature in ['void OnPlayerEquip(', 'void OnPlayerUnequip(', 'void OnPlayerUpdate('])
code=code.replace('@LIFECYCLE@',events)
code=code.replace('@NATIVE@',native).replace('@AIR@',air_native)
code=code.replace(events, 'namespace Area52Carnage {void Synchronize(Player*) {}}\nnamespace Area52Ursoc {void Synchronize(Player*) {}}\n'+events)
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Air Ascendance/Thunder Slam combined cast in both handler orders, isolated cooldowns and no duplicate charges; production Thunder Slam hooks and metadata with captured records: four charges, once-per-cast spend, requirements, owned PvE/PvP Thunder Clap, 13% admission, persistent five-stack Veins, cooldown, replacement identity adapter and lifecycle cleanup. Engine cast/aura/damage dispatch, native coefficients and grants require separate qualification.')

def extract(text, signature):
    start=text.index(signature)
    end=text.index('{',start)+1
    depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}')
        end+=1
    return text[start:end]

wire=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
native='\n'.join([extract(wire,'void SetGrantedSpell('),extract(player,'std::vector<uint32> Player::GetSpellInteractionOrigins('),extract(player,'bool Player::MatchesSpellInteraction(')])
native=native.replace('bool announce)','bool announce = false)')
native+='\n'+extract(wire,'bool GrantRequirementMet(')
sync=extract(wire,'void Synchronize(Player* player)')
start=sync.index('    for (auto const& grant : SpellGrants)')
end=sync.index('    for (auto const& retired : RetiredSpellGrants)',start)
native+='\nvoid Reconcile(Player* player) { State* state=&stateValue;\n'+sync[start:end]+'\n}\n'
restore=wire[wire.index('void RestoreArea52MysticSpellsForLogin('):]
start=restore.index('    for (auto const& grant : SpellGrants)')
end=restore.index('    constexpr std::array',start)
native+='\nvoid Restore(Player* player) { std::array<uint32,1> slots={978236};\n'+restore[start:end]+'\n}\n'
levels='\n'.join('manager.info['+key+'].SpellLevel='+str(rows[key]['fields'][39])+';' for key in ['978823','978826','978992','978993','978994','978995','978996','978997','978998'])
eligibility=levels+r'''
    for(auto const& grant:SpellGrants)
    {
        if(grant.Enchant!=978236) continue;
        for(uint32 level:{1u,29u,30u,38u,46u,54u,60u,69u,74u,79u,80u})
        {
            Player fresh;fresh.level=level;
            Reconcile(&fresh);assert(!fresh.HasSpell(grant.Spell));
            fresh.learnSpell(grant.Requires,false,false,false);
            manager.roots.erase(grant.Requires);
            Reconcile(&fresh);
            bool expected=manager.info[grant.Spell].SpellLevel<=level;
            assert(fresh.HasSpell(grant.Spell)==expected);
            fresh.removeSpell(grant.Spell,3,false);
            Restore(&fresh);assert(fresh.HasSpell(grant.Spell)==expected);
            fresh.removeSpell(grant.Requires,3,false);
            Reconcile(&fresh);assert(!fresh.HasSpell(grant.Spell));
            fresh.learnSpell(grant.Requires,false,false,false);
            Reconcile(&fresh);assert(fresh.HasSpell(grant.Spell)==expected);
            fresh.owned=false;Reconcile(&fresh);assert(!fresh.HasSpell(grant.Spell));
        }
    }
'''
code=(task/'lifecycle.cpp').read_text().replace('@NATIVE@',native).replace('@AIR@',air_native).replace('@ELIGIBILITY@',eligibility)
with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS actual SetGrantedSpell and Player interaction-origin functions for nine grants: learn/remove/relearn, missing spell restoration, independent ownership, multiple grant owners, other realm/logout rejection and original Slam/Stormstrike inheritance. Database loading and grant eligibility are separate gates.')

subprocess.run(['python3','-B',str(task/'coefficients.py')],check=True)
subprocess.run(['python3','-B',str(task/'startup.py')],check=True)

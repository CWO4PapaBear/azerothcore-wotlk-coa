from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 wire=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
 catalog=(ROOT/'src/server/coa/AscensionMysticEnchantCatalog.cpp').read_text()
 prefix=wire[wire.index('void LoadConnections()'):wire.index('    std::map<std::uint32_t, SpellNode> graph;',wire.index('void LoadConnections()'))]
 branch=extract(wire,'        if (spell == Area52Locust::PoisonBomb')
 startup=extract(wire[wire.index('class MysticWorld'):],'void OnStartup(').replace(' override','')
 code=(ROOT/'apps/coa-tests/area52_locust_enchants/harness.cpp').read_text().split('int main()')[0]
 code=code.replace('@NATIVE@',(ROOT/'src/server/coa/Area52Locust.inc').read_text())
 code=code.replace('namespace AscensionFreePick{','namespace AscensionFreePick{bool enabled=false;bool Enabled(){return enabled;}')
 code+=Path(__file__).with_name('main.cpp').read_text().replace('@SLOTS@',extract(catalog,'bool ValidateSlots(')).replace('@LOAD@',prefix+'for(unsigned spell:{414023u,926174u,954044u,979113u}){'+branch+'}Active=true;}').replace('@START@',startup)
 world=(ROOT/'src/server/game/World/World.cpp').read_text();main=(ROOT/'src/server/apps/worldserver/Main.cpp').read_text()
 assert world.index('LoadSpellProcs()')<world.index('ValidateSpellScripts()')
 assert world.index('LoadSpellScriptNames()')<world.index('ValidateSpellScripts()')
 assert main.index('sWorld->SetInitialWorldSettings()')<main.index('sScriptMgr->OnStartup()')
 assert wire.index('if (HasArea52LocustHandlers(spell))')<wire.index('if (!ResolveNative(spell, graph))')
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-I'+str(ROOT/'src/server/coa'),str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
 print('PASS actual MysticWorld OnStartup -> LoadConnections prefix and Locust branch: initial disabled/unready, ready metadata and script bindings, repeated, missing binding, other realm. Actual ValidateSlots all9 copy caps and ownership/disconnection negatives. Locust954044 admits only with both required native bindings and every helper/rank; non-Locust catalog graph and data loading adapted.')
if __name__=='__main__':main()

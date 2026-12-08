from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();s=s[s.index('class aura_area52_frenzied_cleave'):]
def block(m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b].replace(' override','')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@LOAD@',block('bool Load()')).replace('@PROC@',block('void Cleave('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS production FrenziedCleave Load/Proc: own guardian pet autos only; nonzero damage; five eligible secondarytargets; hostile/LOS exclusions; actual unmitigated payload and forcedcrit forwarding; unrelatedpet/spells/flags/nocaster negatives. Spatial query/randomsample adapters; nativebinding/proc/target records separately checked.')

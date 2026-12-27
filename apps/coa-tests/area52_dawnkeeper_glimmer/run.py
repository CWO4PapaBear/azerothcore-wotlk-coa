from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=block((root/'src/server/coa/AscensionDummySystemHealing.cpp').read_text(),'class aura_area52_glimmer_of_light')
methods='\n'.join(block(source,k) for k in ['bool CheckProc(','void HandleProc(','void HandleRemove('])
records=json.loads((scope/'dependency-records.json').read_text());assert records['979203']['fields'][80]+records['979203']['fields'][74]==15
code=Path(__file__).with_name('harness.cpp').read_text().replace('@METHODS@',methods).replace('@EXCLUSIVITY@',block((root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text(),'bool Aura::IsSingleTargetWith('))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native Glimmer proc/cleanup: HolyShock mark,15% transfer/30%FoL,3target oldest cap,ownBeacon rejection/cleanup,foreignBeacon admitted,dead/hostile/othermap controls,source removal preservesforeign aura,wrongrealm/periodic/zero/foreignactor/selfrecursion denied. Aura/world/heal stores adapted; underlying native singlecast order, delivery and SQL startup gates separate.')

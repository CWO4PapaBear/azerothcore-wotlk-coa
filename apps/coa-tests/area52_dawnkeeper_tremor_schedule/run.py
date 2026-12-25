from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
r=json.loads((scope/'dependency-records.json').read_text());f=r['8145']['fields'];assert f[95]==23 and f[98]==2000 and f[116]==8146 and f[9]&512
s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();code=Path(__file__).with_name('harness.cpp').read_text().replace('@METHODS@','\n'.join(block(s,k) for k in ['void AuraEffect::CalculatePeriodic(','void AuraEffect::Update(','int32 AuraEffect::GetTotalTicks(']))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS full native Tremor periodic initialization and update: captured extra-initial-period flag produces first pulse at100ms for totem, then2sec;29,999ms lifetime yields15pulses; non-totem first pulse0ms, no-initial control2sec, removal/passive gates and refresh reset. Actual spell cast and area/dispel payload are separate gates.')

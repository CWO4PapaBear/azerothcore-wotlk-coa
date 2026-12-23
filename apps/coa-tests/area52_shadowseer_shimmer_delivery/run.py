
from pathlib import Path
import json,os,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
spell=(R/'src/server/game/Spells/Spell.cpp').read_text();effects=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();charm=(R/'src/server/game/Entities/Unit/CharmInfo.cpp').read_text()
r=json.loads((T/'dependency-records.json').read_text())['760216']['fields'];assert r[71]==29 and r[86]==1 and r[89]==55 and r[205:207]==[0,0] and r[29]==40000 and r[1]==44 and r[30]==8000
b=(T/'dbc/SpellRadius.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);radius=next(x for x in struct.iter_unpack('<I3f',b[20:20+n*z]) if x[0]==r[92]);assert radius[1:]==(20.,0.,20.)
a=spell.index('        case TARGET_DEST_CASTER_FRONT_LEAP:');b=spell.index('\n        default:',a);geometry=(R/'apps/coa-tests/area52_steward_blink/harness.cpp').read_text().replace('@LEAP@',spell[a:b]);assert '&Spell::EffectLeap,                                     // 29' in effects
native='\n'.join([block(effects,'void Spell::EffectLeap('),block(spell,'void Spell::TriggerGlobalCooldown('),block(spell,'bool Spell::HasGlobalCooldown('),block(charm,'bool GlobalCooldownMgr::HasGlobalCooldown('),block(charm,'uint32 GlobalCooldownMgr::GetGlobalCooldown('),block(charm,'uint32 GlobalCooldownMgr::AddGlobalCooldown(')])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
for name,content in [('geometry',geometry),('delivery',code)]:
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'test.cpp').write_text(content);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS Shimmer actual20yard radius and native forward-leap collision branch; full EffectLeap destination/missing/flight/mode/self controls; whole Trigger/HasGlobalCooldown and actual manager lookup/add show no new GCD and existing category133 retained, ordinary positive control1500ms. Geometry, teleport packet and clock/storage transport adapted.')

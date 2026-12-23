
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/coa/AscensionMysticEnchant.cpp').read_text();hero=(R/'src/server/coa/AscensionHeroPriest.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();effects=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();spell=(R/'src/server/game/Spells/Spell.cpp').read_text()
native=block(s,'class spell_area52_void_eruption')+';\n'+block(hero,'class aura_hero_priest_void_eruption_buff')+';\n'+block(info,'bool SpellInfo::NeedsExplicitUnitTarget(')+'\n'+block(info,'bool SpellInfo::NeedsToBeTriggeredByCaster(')
trigger=block(effects,'void Spell::EffectTriggerSpell(');normal=trigger[trigger.index('    // normal case'):];normal='void Spell::TriggerNormal(SpellEffIndex effIndex){uint32 triggered_spell_id=m_spellInfo->Effects[effIndex].TriggerSpell;'+normal
native+='\n'+normal
assert spell.index('    HandleLaunchPhase();')<spell.index('    SendSpellGo();',spell.index('    HandleLaunchPhase();'))
launch=block(spell,'void Spell::HandleLaunchPhase(');assert 'HandleEffects(nullptr, nullptr, nullptr, i, SPELL_EFFECT_HANDLE_LAUNCH);' in launch and 'DoAllEffectOnLaunchTarget(target, multiplier);' in launch and 'SPELL_EFFECT_HANDLE_LAUNCH_TARGET' in block(spell,'void Spell::DoAllEffectOnLaunchTarget(')
records=json.loads((T/'dependency-records.json').read_text());q=json.loads((T/'queue.json').read_text());roots=next(r['all_ranks'] for r in q if r['key']=='ability:1640');pain=next(r['all_ranks'] for r in q if r['all_ranks'][0]==589)
b=(T/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',b[20:20+n*z])};buff=records['760185']['fields'];extend=records['760186']['fields'];assert buff[86:89]==[1,1,1] and buff[34]==0 and extend[71]==177 and extend[110]==760185;amount=(extend[80]^0x80000000)-0x80000000+extend[74];assert amount==500
for id in roots:
 r=records[str(id)]['fields'];assert r[72]==64 and r[87]==0 and r[117]==760185
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@ROOTS@',','.join(map(str,roots))).replace('@PAIN@',','.join(map(str,pain))).replace('@DURATION@',str(durations[buff[40]])).replace('@EXTEND@',str(amount))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS full VoidEruption script Validate/Load/Landed and buff removal, actual launch-mode normal trigger tail/NeedsCaster: all8 ranks launch self-buff before hit callbacks, +500ms each0..10hits, own/foreign/missing buff, highest active SWP rank, Shadowform/Worgen ownership/form/aura/known negatives and cleanup833216. Native launch-before-hit ordering source-anchored; spell/aura transport and rank lookup adapters explicit.')

from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(source,key):
 a=source.index(key);b=source.index('{',a)+1;depth=1
 while depth:depth+=(source[b]=='{')-(source[b]=='}');b+=1
 return source[a:b]
source=(root/'src/server/coa/Area52Thunderpaw.inc').read_text()
native=block(source,'void GenerateVolatileDischarge(')
base=json.loads((scope/'source.json').read_text())['current_cloud_baseline_commit']
old=subprocess.check_output(['git','show',base+':src/server/coa/AscensionDummyFixMage.cpp'],cwd=root,text=True)
a=old.index('        if (attacker && info && damage > 0 && info->SpellFamilyName == SPELLFAMILY_DRUID &&')
b=old.index('attacker->CastSpell(attacker, VOLATILE_DISCHARGE, true);',a)+len('attacker->CastSpell(attacker, VOLATILE_DISCHARGE, true);')
legacy='void Legacy(Unit* attacker,SpellInfo const* info,uint32 damage){'+old[a:b]+'}'
spell=(root/'src/server/game/Spells/Spell.cpp').read_text()
call=block(block(spell,'void Spell::DoAllEffectOnTarget('),'            if (!damageInfo.reflected)')
assert spell.count(call)==1
hit=block(spell,'void Spell::DoAllEffectOnTarget(')
assert call in hit and hit.index('caster->DealSpellDamage(')<hit.index(call)<hit.index('m_damage = damageInfo.damage;')
assert call not in block((root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::HandlePeriodicDamageAurasTick(')
current=(root/'src/server/coa/AscensionDummyFixMage.cpp').read_text()
assert '!AscensionFreePick::Applies(attacker->ToPlayer()) && info && damage > 0' in current
records=json.loads((scope/'dependency-records.json').read_text())
ranks=next(row['all_ranks'] for row in json.loads((scope/'queue.json').read_text()) if row['root']==421)
assert records['92832']['fields'][49]==6
cases=[]
for id in ranks:
 r=records[str(id)]['fields'];cases.append('{SpellInfo info{'+str(id)+','+str(r[208])+'};Unit player,target;Legacy(&player,&info,100);assert(player.casts==0);Area52Thunderpaw::GenerateVolatileDischarge(&player,&target,&info,100);assert(player.casts==1);}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@LEGACY@',legacy).replace('@CALL@',call).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Lei Shen direct-hit generation and actual post-resolution reflected guard; all8ChainLightning ranks fail eligibility in retained legacy callback and pass new path. Per-enemy aggregate calls, 3/21/85 targets, Bear/DireBear, realm/world/collection/owned-active enchant, null/self/zero damage and reflected controls. Periodic native dispatcher has no hook. Aura cast, spending dependency, stack cap and target delivery are service adapters; actual data cap6 checked, full proc/consumption lifecycle remains separate.')

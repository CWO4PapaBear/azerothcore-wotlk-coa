from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();warlock=(root/'src/server/scripts/Spells/spell_warlock.cpp').read_text();script=(root/'src/server/game/Spells/SpellScript.cpp').read_text()
native='\n'.join(block(unit,key) for key in ['uint32 Unit::SpellHealingBonusDone(','float Unit::CalculateLevelPenalty('])
heal=block(effects,'void Spell::EffectHeal(').replace('Spell::EffectHeal','ReturnSpell::EffectHeal')
hit=block(warlock[warlock.index('class spell_warl_haunt :'):],'void HandleAfterHit(').replace('Aura* aura','SnapshotAura* aura').replace('AuraEffect* aurEff','SnapshotEffect* aurEff');remove=block(warlock[warlock.index('class spell_warl_haunt_aura :'):],'void HandleRemove(').replace('AuraEffect const* aurEff','SnapshotEffect const* aurEff').replace('Unit* caster','ReturnUnit* caster')
getter=block(script,'int32 SpellScript::GetHitDamage(')
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/game/Spells/SpellDefines.h').read_text()+(root/'src/server/game/Spells/SpellMgr.h').read_text()+(root/'src/server/game/Entities/Unit/Unit.h').read_text();names=set(re.findall(r'\b(?:SPELL_AURA|SPELLFAMILY|SPELLMOD|SPELL_ATTR[0-9]+|SPELL_EFFECT|SPELL_DAMAGE_CLASS|SPELL_SCHOOL_MASK|CLASS|PROC_EX|PROC_FLAG|AURA_STATE)_[A-Z0-9_]+\b',native+heal));names.add('SPELL_ATTR2_NO_TARGET_PER_SECOND_COST');constants=[block(defs,'enum SpellSchools')+';',block(defs,'enum SpellSchoolMask')+';']
constants.append(block((root/'src/server/game/Spells/Spell.h').read_text(),'enum SpellEffectHandleMode')+';');names.discard('SPELL_EFFECT_HANDLE_LAUNCH_TARGET')
for name in sorted(n for n in names if not n.startswith('SPELL_SCHOOL_MASK_')):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for id in [48210,1148210,15290]:
 r=records[str(id)]['fields'];assert r[71]==10 and r[213]==0 and not r[229]
 setup.append('{SpellInfo info;info.Id='+str(id)+';info.SpellFamilyName='+str(r[208])+';info.DmgClass='+str(r[213])+';info.SchoolMask='+str(r[225])+';info.Effects[0].Effect=10;RunHeal(info);}')
bonus_ids={int(line.split('\t')[0]) for line in (scope/'sql/bonus.tsv').read_text().splitlines()};assert not {48210,1148210}&bonus_ids
assert all(row.split('\t')[0] not in ['17','13'] for row in (scope/'sql/conditions.tsv').read_text().splitlines() if row.split('\t')[2] in ['48210','1148210'])
code=(Path(__file__).with_name('model.cpp').read_text()).replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native)
extras=Path(__file__).with_name('harness.cpp').read_text().replace('@HEAL@',heal).replace('@HIT@',hit).replace('@REMOVE@',remove).replace('@GETTER@',getter).replace('@CASES@',''.join(setup))
for id in [48181,59161,59163,59164]:assert records[str(id)]['fields'][72]==6 and records[str(id)]['fields'][96]==4 and records[str(id)]['fields'][81]+records[str(id)]['fields'][75]==100
util=(root/'src/common/Utilities/Util.h').read_text();percent='template<class T,class U>\n'+block(util,'inline T CalculatePct(')
code=code.replace('template<class A,class B>int CalculatePct(A a,B b){return int(a*b/100);}',percent)
spell=(root/'src/server/game/Spells/Spell.cpp').read_text();a=spell.index('void Spell::DoAllEffectOnTarget(TargetInfo* target)') if 'void Spell::DoAllEffectOnTarget(TargetInfo* target)' in spell else spell.index('    uint32 scriptDamageResult = 0;');end=spell.index('SpellMissInfo Spell::DoSpellHitOnUnit',a);section=spell[a:end];assert section.rfind('m_damage = damageInfo.damage;')<section.rfind('CallScriptAfterHitHandlers();')
code+=extras
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native GetHitDamage+HauntAfterHit100% snapshot/all4ranks, missingAura/effect/wronghook,0/1/1000/100000 uncapped return and nullcaster/originalGUID/helper selection; native finalpostmitigation m_damage assignment precedesAfterHit. Whole native EffectHeal+SpellHealingBonusDone/levelpenalty for48210/1148210, actualeffect10/noneclass/noSQLbonus0SP, source/noOriginal/dead/phase/negative and incomingmodifier adapter; no20%HP cap. SourceType10NPCspellclick condition is separate from playercast17/13. BoundSoulSiphoner absent-source branch checked separately. Actual health/packet/crit/absorb and caster lookup transport remain genericengine boundaries.')

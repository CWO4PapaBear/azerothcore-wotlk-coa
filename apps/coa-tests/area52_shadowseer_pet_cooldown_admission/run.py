from pathlib import Path
import json,os,re,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Entities/Creature/Creature.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();spell=(R/'src/server/game/Spells/Spell.cpp').read_text();native='\n'.join(block(s,k) for k in ['void Creature::_AddCreatureSpellCooldown(', 'void Creature::AddSpellCooldown(', 'uint32 Creature::GetSpellCooldown(', 'bool Creature::HasSpellCooldown('])+'\n'+block(info,'bool SpellInfo::CanBeUsedInCombat(')
branch=block(spell,'        if (reqCombat && m_caster->IsInCombat() && !m_spellInfo->CanBeUsedInCombat())') if '        if (reqCombat && m_caster->IsInCombat() && !m_spellInfo->CanBeUsedInCombat())\n        {' in spell else 'if (reqCombat && m_caster->IsInCombat() && !m_spellInfo->CanBeUsedInCombat())\n            return traceStanceCast(SPELL_FAILED_AFFECTING_COMBAT, __LINE__);'
assert branch.strip() in spell
native+='\nint Admission(Creature*m_caster,SpellInfo const*m_spellInfo,bool reqCombat){\n'+branch+'\nreturn 0;\n}'
defs=(R/'src/server/shared/SharedDefines.h').read_text();flag=int(re.search(r'\bSPELL_ATTR0_NOT_IN_COMBAT_ONLY_PEACEFUL\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)[1],0)
r=json.loads((T/'dependency-records.json').read_text());ids=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'];calls=[]
for id in [*ids,63619]:
 f=r[str(id)]['fields'];calls.append('Run('+','.join(map(str,[id,f[1],f[29],f[30],f[4]]))+');')
for id in [17767,17850,17851,17852,17853,17854,27272,47987,47988,7870]:assert r[str(id)]['fields'][4]&flag
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CASES@',''.join(calls)).replace('@PEACE@',str(flag))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS89frozenpet records whole nativeCreatureAddSpellCooldown/_Add/Get/Has: exactspell/categoryrecovery, ownermodifier/explicitprocduration/missingrecord andexpiry boundary; actualnativeCanBeUsedInCombat plus CheckCastreqCombat branch rejects9ConsumeShadowsandLesserInvisibilityincombat, permitspeace/control. Category peer store, owner modifier and packet transports adapted; fullCheckCast notexecuted.')

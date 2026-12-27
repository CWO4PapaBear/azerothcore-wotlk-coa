from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();healing=(root/'src/server/coa/AscensionDummySystemHealing.cpp').read_text();spell=(root/'src/server/game/Spells/Spell.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for first,id,rank in json.loads((scope/'ranks-effective-dawnkeeper.json').read_text()):
 r=records[str(id)]['fields'];setup.append('manager.rows['+str(id)+']={'+str(id)+','+str(first)+','+str(r[208])+','+str(r[225])+',{'+','.join(str(x)+'u' for x in r[209:212])+'}};')
native='\n'.join(block(unit,k) for k in ['bool Unit::CanCastSpellWhileMoving(','bool Unit::HasAuraTypeWithAffectMask(','bool Unit::IsMovementPreventedByCasting('])
native+='\n'+'\n'.join(block(player,k).replace('Player::','Unit::') for k in ['void Player::ApplyModToSpell(','void Player::RemoveSpellMods(','void Player::RestoreSpellMods('])
a=healing.index('        case 854149:');b=healing.index('        case 86438:',a);metadata=healing[a:b]
a=unit.index('    if (victim && victim != this && victim->HealthBelowPct(35)');b=unit.index('    return uint32(std::max(heal, 0.0f));',a);weak=unit[a:b]
defines=(root/'src/server/shared/SharedDefines.h').read_text();names=['CLASS_STARCALLER','CLASS_DEMON_HUNTER','CLASS_WITCH_DOCTOR','CLASS_TINKER','CLASS_CHRONOMANCER','SPELLFAMILY_MAGE'];constants=[]
for name in names:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defines);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@METADATA@',metadata).replace('@WEAK@',weak).replace('@SETUP@','\n'.join(setup)).replace('@CONSTANTS@','\n'.join(constants)).replace('@AFFECTED@',block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsAffected('))
assert spell.count('!m_caster->CanCastSpellWhileMoving(m_spellInfo)')>=3
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native movement allowance/affectmask/movementlock and applied-mod/restore/charge removal: Dawn313 onlyPrayer, cast/channel movement, unrelated/nohelper/endcast controls; onecharge consumed once across duplicate modifiers, failedcast restores without consumption. Exact Dawnmetadata case respects profile while catalogunready; exact lowHP35%branch across allHolyShockheals/self/threshold/Infusion/incompatible/realm controls. Unrelatedmovement capabilities, world/aura/packet/charge stores adapted; full Spell start/update callers structurally traced, actual cast lifecycle separate.')

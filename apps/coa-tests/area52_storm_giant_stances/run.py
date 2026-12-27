from pathlib import Path
import json
import re
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
stats=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text()
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
auras=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
parts={'METADATA':function((root/'src/server/coa/Area52WindTalents.inc').read_text(),'void ConfigureArea52WindTalents('),
 'TOTAL':function(unit,'int32 Unit::GetTotalAuraModifier(AuraType first,'),
 'SINGLE':function(unit,'int32 Unit::GetTotalAuraModifier(AuraType auraType, std::function'),
 'MASK':function(unit,'int32 Unit::GetTotalAuraModifierByMiscMask('),
 'CRIT':function(stats,'void Player::UpdateSpellCritChance('),
 'ALL':function(stats,'void Player::UpdateAllSpellCritChances('),
 'WEAPON':function(player,'void Player::UpdateWeaponDependentCritAuras('),
 'WEAPONS':function(player,'void Player::UpdateAllWeaponDependentCritAuras('),
 'SCHOOL':function(auras,'void AuraEffect::HandleModSpellCritChanceShool('),
 'WEAPON_HANDLER':function(auras,'void AuraEffect::HandleAuraModWeaponCritPercent('),
 'CRITPCT':function(auras,'void AuraEffect::HandleAuraModCritPct(')}
aura_defines=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
names=['SPELL_AURA_NONE','SPELL_AURA_MOD_CRIT_PCT','SPELL_AURA_MOD_SPELL_CRIT_CHANCE','SPELL_AURA_MOD_SPELL_CRIT_CHANCE_SCHOOL','SPELL_AURA_MOD_WEAPON_CRIT_PERCENT']
parts['AURA_ENUMS']='\n'.join('constexpr int '+name+'='+re.search(r'\b'+name+r'\s*=\s*(\d+)',aura_defines)[1]+';' for name in names)
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
cases=[(x,0,i+1) for i,x in enumerate([411000,411001,411002])]+[(x,1,i+1) for i,x in enumerate([16255,16302,16303,16304,16305])]+[(x,2,i+1) for i,x in enumerate([51474,51478,51479])]
cases += [(x,3,i+1) for i,x in enumerate([12163,12711,12712])]
cases += [(954842,4,5)]
groups={abs(int(line.split('\t')[1])) for line in (scope/('sql-'+os.environ['STORM_REALM'])/'groups.tsv').read_text().splitlines()}
assert not groups.intersection(x[0] for x in cases)
for sid,kind,rank in cases:
    r=records[str(sid)]['fields'];setup.append('{SpellInfo info;info.Id='+str(sid)+';')
    for i in range(3):
        bp=r[80+i];bp=bp if bp<2147483648 else bp-4294967296
        setup.append(f'info.Effects[{i}].Effect={r[71+i]};info.Effects[{i}].ApplyAuraName={r[95+i]};info.Effects[{i}].BasePoints={bp};info.Effects[{i}].MiscValue={r[110+i]};info.Effects[{i}].TriggerSpell={r[116+i]};')
    setup.append(f'check(info,{kind},{rank});'+'}')
parts['SETUP']='\n'.join(setup)
code=Path(__file__).with_name('harness.cpp').read_text()
for name,value in parts.items():code=code.replace('@'+name+'@',value)

records=json.loads((scope/'dependency-records.json').read_text());stance=records['2457']['fields'];berserk=records['2458']['fields'];passive=records['7381']['fields'];battle=records['21156']['fields']
for row in [stance,berserk,passive,battle]:
 row[80:83]=[value-(4294967296 if value>=2147483648 else 0) for value in row[80:83]]
assert stance[95:98]==[36,280,286] and stance[110]==17 and stance[81]+stance[75]==10
assert berserk[95]==36 and berserk[110]==19 and berserk[81]+berserk[75]==berserk[82]+berserk[76]==0
assert passive[71:74]==[6,6,0] and passive[95]==52 and passive[80]+passive[74]==3 and passive[81]+passive[75]==0
assert battle[80]+battle[74]==battle[81]+battle[75]==0
setup='SpellInfo berserkInfo;berserkInfo.Id=7381;'
for i in range(3):
 bp=passive[80+i]
 setup+=f'berserkInfo.Effects[{i}].Effect={passive[71+i]};berserkInfo.Effects[{i}].ApplyAuraName={passive[95+i]};berserkInfo.Effects[{i}].BasePoints={bp};berserkInfo.Effects[{i}].MiscValue={passive[110+i]};'
checks=setup+r"""
 for(int cycle=0;cycle<20;++cycle){
  Player stanced;std::vector<std::unique_ptr<AuraEffect>>effects;
  install(stanced,berserkInfo,effects);dispatch(stanced,effects,true);stanced.UpdateAllSpellCritChances();stanced.UpdateAllWeaponDependentCritAuras();for(float value:stanced.weapon)assert(value==3);for(unsigned school=1;school<7;++school)assert(stanced.crit[school]==2.5f);
  for(unsigned id:{411002u,16305u,51479u,12712u,954842u})install(stanced,finalInfo[id],effects);
  dispatch(stanced,effects,true);stanced.UpdateAllSpellCritChances();stanced.UpdateAllWeaponDependentCritAuras();for(float value:stanced.weapon)assert(value==16);for(unsigned school=1;school<7;++school)assert(stanced.crit[school]==24.5f);
  auto&stancelist=stanced.effects[SPELL_AURA_MOD_WEAPON_CRIT_PERCENT];stancelist.erase(std::remove_if(stancelist.begin(),stancelist.end(),[](AuraEffect const*effect){return effect->GetId()==7381;}),stancelist.end());
  stanced.UpdateAllWeaponDependentCritAuras();stanced.UpdateAllSpellCritChances();for(float value:stanced.weapon)assert(value==13);for(unsigned school=1;school<7;++school)assert(stanced.crit[school]==24.5f);
 }
"""
pos=code.rfind('}');code=code[:pos]+checks+code[pos:]

with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS Raze2/4/6%, ThunderingStrikes1..5%spell/attack and AstralShift1/2/3%spell critical: actual metadata, native aura aggregation, spell-sheet calculation, weapon flat aggregation and aura handlers; all schools/ranks, repeated updates, remove/reapply and Two-Handed Specialization1/2/3%all-critical; combined+22%spell/+13%weapon with ElementalBlast5%critical helper at maximum. Native aura enum IDs loaded from production definitions; no Thundering Strikes critical correction required; capstone trigger preserved. Base stat/rating and group lookup boundaries explicit; final attack resolution and capstone Agility proc separate gates.')

print('PASS pinned BattleStance10%armorpenetration/Rendcritical metadata, zero duplicated passive penetration/threat; Berserker3%weapon-only crit with no old damage-taken penalty. Native aura aggregation/stat consumers exercise20apply/remove cycles and full StormGiant maxcriticalstack coexistence:16%weapon/22%spell buffs; remove stance restores13%weapon unchanged spell. Native stance boost selection/removal/rage branch and final armor consumer require separate applicability tracing; aura installation/store adapter.')

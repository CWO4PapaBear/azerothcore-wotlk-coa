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
cases=[(id,5,rank) for rank,id in enumerate([33589,33590,33591],1)]+[(id,6,rank) for rank,id in enumerate([16942,16943,16944],1)]
groups={abs(int(line.split('\t')[1])) for line in (scope/('sql-'+os.environ['STORM_REALM'])/'groups.tsv').read_text().splitlines()}
assert not groups.intersection(x[0] for x in cases)
for sid,kind,rank in cases:
    r=records[str(sid)]['fields'];setup.append('{SpellInfo info;info.Id='+str(sid)+';')
    for i in range(3):
        bp=r[80+i];bp=bp if bp<2147483648 else bp-4294967296
        setup.append(f'info.Effects[{i}].Effect={r[71+i]};info.Effects[{i}].ApplyAuraName={r[95+i]};info.Effects[{i}].BasePoints={bp};info.Effects[{i}].MiscValue={r[110+i]};info.Effects[{i}].TriggerSpell={r[116+i]};')
    setup.append(f'check(info,{kind},{rank});'+'}')

dependency=(root/'src/server/coa/Area52Dependencies.inc').read_text()
a=dependency.index('        if (!sConfigMgr');b=dependency.index('        switch (info->Id)',a);guard=dependency[a:b]
selected=[]
for key in ['case 33589:','case 16942:']:
 if key not in dependency:continue
 a=dependency.index(key);b=dependency.index('break;',a)+len('break;');selected.append(dependency[a:b])
parts['METADATA']=r"""bool Area52WindMetadataEnabled=false;
struct Config{template<class T>T GetOption(char const*key,T){if constexpr(std::is_same_v<T,bool>)return Area52WindMetadataEnabled;else if constexpr(std::is_same_v<T,std::string>)return std::string(key)=="CoA.ClassModel"?"hero":"live";else return 1024;}}config;auto*sConfigMgr=&config;
void ConfigureArea52WindTalents(SpellInfo*info){"""+guard+'switch(info->Id){'+''.join(selected)+'default:break;}}'
for id in [16942,16943,16944]:assert records[str(id)]['fields'][12]==145

parts['SETUP']='\n'.join(setup)
code=Path(__file__).with_name('harness.cpp').read_text()
for name,value in parts.items():code=code.replace('@'+name+'@',value)
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS Raze2/4/6%, ThunderingStrikes1..5%spell/attack and AstralShift1/2/3%spell critical: actual metadata, native aura aggregation, spell-sheet calculation, weapon flat aggregation and aura handlers; all schools/ranks, repeated updates, remove/reapply and Two-Handed Specialization1/2/3%all-critical; combined+22%spell/+13%weapon with ElementalBlast5%critical helper at maximum. Native aura enum IDs loaded from production definitions; no Thundering Strikes critical correction required; capstone trigger preserved. Base stat/rating and group lookup boundaries explicit; final attack resolution and capstone Agility proc separate gates.')

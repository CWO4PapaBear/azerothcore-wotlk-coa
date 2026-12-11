from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
school=s[s.index('void Spell::EffectSchoolDMG('):];a=school.index('    if (AscensionFreePick::Applies');b=school.index('    if (unitTarget &&',a);guard=school[a:b].replace('return;','return true;')
a=s.index('                if (AscensionFreePick::Applies(m_caster->ToPlayer()) &&',s.index('void Spell::EffectWeaponDmg('));b=s.index('                break;',a);hunter=s[a:b]
a=s.index('    bool const area52FlatAfterPercent');b=s.index('    float agilityDamage',a);flat=s[a:b]
a=s.index('    // Sequence is important');b=s.index('    // prevent negative damage',a);sequence=s[a:b]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@GUARD@',guard).replace('@HUNTER@',hunter).replace('@FLAT@',flat).replace('@SEQUENCE@',sequence)
cases=[]
for row in json.loads(Path(__file__).with_name('records.json').read_text()):
 r=row['record'];signed=lambda x:x-2**32 if x>=2**31 else x
 amounts=[signed(r[80+i])+signed(r[74+i]) for i in range(3)];percent=amounts[2] if row['root']==56641 else amounts[1]
 cases.append('Run(%d,%d,{%s},{%s},%d,%d,%d);'%(r[0],row['root'],','.join(map(str,r[71:74])),','.join(map(str,amounts)),r[210],percent,amounts[1] if row['root']==56641 else amounts[0]))
code=code.replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS exact native hunter weapon fragments: allSteady/KillShot/Frenzy ranks, schoolduplicate suppression, generic slowbonus, weaponpercent before KillShotdoubleflat+40percentRAP, allnegativeotherrealm controls. Hit/armor/weaponroll are adapters; cast/resource/health admission traced separately.')

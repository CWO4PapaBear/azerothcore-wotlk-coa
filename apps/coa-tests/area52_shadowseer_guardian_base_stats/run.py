
from pathlib import Path
import json,os,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
pet=(R/'src/server/game/Entities/Pet/Pet.cpp').read_text();pd=(R/'src/server/game/Entities/Pet/PetDefines.h').read_text();shared=(R/'src/server/shared/SharedDefines.h').read_text();uh=(R/'src/server/game/Entities/Unit/Unit.h').read_text();ud=(R/'src/server/game/Entities/Unit/UnitDefines.h').read_text();update=(R/'src/server/game/Entities/Object/Updates/UpdateFields.h').read_text();ad=(R/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
defs='\n'.join([pd,shared,uh,ud]);enums=[]
for name in ['Classes','Races','Stats','SpellSchools','Powers','WeaponAttackType','PetType','NPCEntries','PetScalingSpells','UnitMods','UnitModifierFlatType','WeaponDamageRange','UnitMoveType','ClassContext','ReactStates']:
 match=re.search(r'enum '+name+r'(?:\s*:\s*\w+)?\s*\{',defs);assert match,name;enums.append(block(defs[match.start():],'enum '+name)+';')
constants=[]
for name in ['MAX_STATS','MAX_SPELL_SCHOOL']:
 match=re.search(r'#define\s+'+name+r'\s+(\d+)',shared) or re.search(r'\b'+name+r'\s*=\s*(\d+)',shared);assert match,name;constants.append('constexpr unsigned '+name+'='+match[1]+';')
for name in ['UNIT_FIELD_PETNEXTLEVELEXP','UNIT_MOD_CAST_SPEED']:
 match=re.search(r'\b'+name+r'\s*=\s*([^,\n]+)',update);assert match,name;constants.append('constexpr unsigned '+name+'='+match[1].split('//')[0].strip()+';')
enums.append(block(update,'enum EObjectFields')+';')
for name in ['UNIT_MASK_HUNTER_PET','SPELL_AURA_ADD_FLAT_MODIFIER','SPELLFAMILY_DEATHKNIGHT']:
 match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs+ad);assert match,name;constants.append('constexpr unsigned '+name+'='+match[1]+';')
native=block(pet,'bool Guardian::InitStatsForLevel(');hero=(R/'src/server/coa/AscensionHeroPets.cpp').read_text();hook=block(hero,'    void OnPlayerBeforeGuardianInitStatsForLevel(').replace(' override','');applies=block(hero,'bool Applies(Player const* player)')
rows=json.loads((T/'guardian-stats-world-current.json').read_text())['cloud']['rows'];assert rows['resistances']==[] and len(rows['levelstats'])==320;setup=[]
for row in rows['templates']:
 assert len(row)==14;id=row[0];setup.append('{auto&t=manager.templates['+str(id)+'];t.Entry='+str(id)+';t.family='+str(row[2])+';t.unit_class='+str(row[3])+';t.rank='+str(row[4])+';t.dmgschool='+str(row[5])+';t.BaseAttackTime='+str(row[6])+';t.ModHealth='+str(row[7])+'f;t.ModMana='+str(row[8])+'f;t.expansion='+str(row[11])+';}')
for row in rows['levelstats']:
 entry,level,hp,mana,armor,*rest=row;stats=rest[:5];low,high=rest[5:];setup.append('manager.levels[{'+str(entry)+','+str(level)+'}]={'+','.join(map(str,[hp,mana,armor]))+',{'+','.join(map(str,stats))+'},'+str(low)+','+str(high)+'};')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@','\n'.join(enums)).replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native).replace('@HOOK@',hook.replace('void OnPlayerBefore','void Scripts::OnPlayerBefore')).replace('@APPLIES@',applies).replace('@STOCK@',block(pd,'inline uint32 GetStockPetEntry(')).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(R/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native GuardianInitStatsForLevel and actual HeroPets pet-type hook for4summons x80levels: current320SQLrows,3permanent summoned-pet types/Shadowfiend guardian, baseHP/mana/armor/stats/weapons/school/times, inherited sourceaura IDs, noownerdespawn and legacy class/optional rank-health controls. World/config/static templates and final derived-stat/aura transport are adapters; derived stats/scaling callbacks separate.')

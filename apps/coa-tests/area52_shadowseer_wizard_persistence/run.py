from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
storage=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();inc=(root/'src/server/coa/Area52Worldforged.inc').read_text();mystic=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();epic=(root/'src/server/coa/AscensionMysticKnightEpics.cpp').read_text();db=(root/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text();schema=json.loads((scope/'wizard-character-aura-schema.json').read_text());assert len(schema['schemas'])==1 and len(schema['rows'])==17
def sql(name):
 start=db.index('PrepareStatement('+name+',');end=db.index(');',start);return ''.join(re.findall(r'"([^"\n]*)"',db[start:end]))
insert=sql('CHAR_INS_AURA');select=sql('CHAR_SEL_CHARACTER_AURAS');columns=[x.strip().casefold() for x in re.search(r'character_aura\s*\(([^)]+)\)',insert)[1].split(',')];selected=[x.strip().casefold() for x in re.search(r'SELECT (.+) FROM character_aura',select)[1].split(',')];assert len(columns)==17 and len(selected)==16 and columns[1:]==selected and selected[15]=='sourceauraspell';assert set(columns)=={row[1].casefold() for row in schema['rows']}
load=block(storage,'void Player::_LoadAuras(');offline=block(load,'            if (remaintime != -1');start=load.index('                bool const spellStealSource =');end=load.index('                aura->ApplyForTargets();',start);source=load[start:end]
definitions=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/SpellInfo.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();constants=[]
for name in ['SPELL_EFFECT_APPLY_AURA','SPELL_AURA_DUMMY','SPELL_AURA_MOD_STAT','SPELL_ATTR4_AURA_EXPIRES_OFFLINE','SPELL_ATTR0_CU_FORCE_AURA_SAVING','SPELL_ATTR0_CU_AURA_CANNOT_BE_SAVED','SPELL_ATTR0_DO_NOT_DISPLAY']:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',definitions);assert m,name;constants.append('constexpr std::uint64_t '+name+'='+m[1]+'ULL;')
functions=block(inc,'void ConfigureWorldforged(')+'\n'+block(inc,'int32 WorldforgedAmount(')+'\n'+block(inc,'void RefreshWorldforged(')+'\n'+block(inc,'class WorldforgedAuras')+';\n'+block(aura,'bool Aura::CanBeSaved(')+'\n'+block(storage,'void Player::_SaveAuras(')+'\n'+block(mystic,'bool Area52Worldforged::OwnerReady(')
level=block(epic,'    void OnPlayerLevelChanged(')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@FUNCTIONS@',functions).replace('@OFFLINE@',offline).replace('@SOURCE@',source).replace('@LEVEL@',level)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual live17columnschema/native17parameterINSERT16fieldSELECT identity; whole AuraCanBeSaved and PlayerSaveAuras logout/autosave/permanent guard, native load offlineexpiry/source restoration branches; source781504 preserved, foreign source provenance rejected while foreign aura untouched, wrongfamily removed,12/20s remaining and expiration boundaries. Whole native OwnerReady/Refresh/WorldforgedAuras and level hook: both readiness orders, missingstate,1..3copies/reduction/level,remainingtimer unchanged, source loss/unequip/spec/othermode cleanup with cooldown retained. Prepared DB/loaded aura objects/actor state adapters; no live character writes or full login simulation.')

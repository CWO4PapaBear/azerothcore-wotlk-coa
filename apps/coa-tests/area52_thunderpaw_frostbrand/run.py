from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def dbc(path):
 raw=path.read_bytes();_,n,f,z,size=struct.unpack_from('<4s4I',raw);return {r[0]:r for r in struct.iter_unpack('<'+str(f)+'I',raw[20:20+n*z])}
before=dbc(scope/'dbc/SpellItemEnchantment.dbc');after=dbc(scope/'staged/server/SpellItemEnchantment.dbc');spells=dbc(scope/'staged/server/Spell.dbc')
ids=[2,12,524,1667,1668,2635,3782,3783,3784];attacks=[8034,8037,10458,16352,16353,965999,58797,58798,58799]
assert {i for i in before if before[i]!=after[i]}==set(ids)
for i,attack in zip(ids,attacks):
 assert {j for j,(a,b) in enumerate(zip(before[i],after[i])) if a!=b}=={3,12}
 assert after[i][2]==3 and after[i][3]==1 and after[i][12]==attack and 2 in spells[attack][71:74]
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
native=block(player,'void Player::CastItemCombatSpell(Unit* target, WeaponAttackType attType, uint32 procVictim, uint32 procEx)')+'\n'+block(player,'void Player::CastItemCombatSpell(Unit* target, WeaponAttackType attType, uint32 procVictim, uint32 procEx, Item* item, ItemTemplate const* proto)')
ppm=block(unit,'float Unit::GetPPMProcChance(').replace('Unit::','Player::')
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/shared/DataStores/DBCEnums.h').read_text()+(root/'src/server/game/Spells/SpellDefines.h').read_text()+(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text()+(root/'src/server/game/Spells/SpellMgr.h').read_text()+(root/'src/server/game/Entities/Player/Player.h').read_text()+(root/'src/server/game/Entities/Unit/UnitDefines.h').read_text()+(root/'src/server/game/Entities/Unit/Unit.h').read_text()
names=['ENCHANT_PROC_ATTR_WHITE_HIT','ENCHANT_PROC_ATTR_EXCLUSIVE','ITEM_ENCHANTMENT_TYPE_COMBAT_SPELL','ITEM_SPELLTRIGGER_CHANCE_ON_HIT','SPELLMOD_CHANCE_OF_SUCCESS','SPELLMOD_PROC_PER_MINUTE','TRIGGERED_FULL_MASK','TRIGGERED_IGNORE_SPELL_AND_CATEGORY_CD','EQUIPMENT_SLOT_START','EQUIPMENT_SLOT_END','EQUIPMENT_SLOT_MAINHAND','EQUIPMENT_SLOT_OFFHAND','EQUIPMENT_SLOT_RANGED','INVENTORY_SLOT_BAG_0','ITEM_CLASS_WEAPON','FORM_GHOSTWOLF','BASE_ATTACK','OFF_ATTACK','RANGED_ATTACK']
constants=[block(defs,'enum ProcFlags')+';']
for name in names:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9A-Fa-f]+|\d+)',defs) or re.search(r'#define\s+'+name+r'\s+(0x[0-9A-Fa-f]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
setup=[]
procs={int(v[0]):v for line in (scope/'weapon-enchant-proc.cloud.tsv').read_text().splitlines() if (v:=line.split('\t'))}
for i,attack in zip(ids,attacks):
 r=after[i];assert float(procs[i][2])==8.8 and list(map(int,[procs[i][1],procs[i][3],procs[i][4]]))==[0,0,0]
 setup.append('Run('+','.join(map(str,[i,attack,r[37],r[1],r[11]]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native+'\n'+ppm).replace('@CONSTANTS@','\n'.join(constants)).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-parameter',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native complete item combat/enchant dispatch and native PPM calculation for9Frostbrand ranks: originaldata missing proc reproduced, candidate equipped-SP slot retained+single attack/slow dispatch, actual8.8PPM/attacktime, failedroll/nohit/level/permission controls, charges and cooldown cast flags. Item/aura ownership, damage resolution, actual temporary application and form callers separate gates.')

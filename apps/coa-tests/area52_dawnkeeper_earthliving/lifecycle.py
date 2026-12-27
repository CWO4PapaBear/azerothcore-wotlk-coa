from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text();effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());audit=json.loads((scope/'earthliving-enchant-audit.json').read_text());raw=(scope/'dbc/SpellItemEnchantment.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);enchants={r[0]:r for r in struct.iter_unpack('<38I',raw[20:20+n*z])};setup=[];cases=[]
for row in audit:
 r=enchants[row['enchant']];passive=records[str(row['passive'])]['fields'];assert passive[71:74]==[6,6,0] and passive[95:98]==[42,135,0] and passive[81]+1>0 and passive[111]==126
 setup.append('store.rows['+str(row['enchant'])+']={'+','.join(map(str,[r[34],r[37],r[35],r[36]]))+',{'+','.join(map(str,r[11:14]))+'}};');cases.append('Check('+str(row['enchant'])+','+str(row['passive'])+',0);')
guard=block(source,'void Player::ApplyEnchantmentInternal(');guard=guard[guard.index('{')+1:guard.index('    if (!item->IsBroken())')]
fragment=source[source.index('                case ITEM_ENCHANTMENT_TYPE_EQUIP_SPELL:'):];fragment=block(fragment,'                    if (enchant_spell_id)')
functions='\n'.join(block(source,key) for key in ['void Player::UpdateEnchantTime(', 'void Player::AddEnchantmentDurations(', 'void Player::RemoveEnchantmentDurations(', 'void Player::RemoveEnchantmentDurationsReferences(', 'void Player::AddEnchantmentDuration('])
code=Path(__file__).with_name('lifecycle.cpp').read_text().replace('@COMBAT_ENUM@',block((root/'src/server/game/Entities/Unit/Unit.h').read_text(),'enum CombatRating')+';\n'+next(line for line in (root/'src/server/game/Entities/Unit/Unit.h').read_text().splitlines() if line.startswith('#define MAX_COMBAT_RATING'))).replace('@FUNCTIONS@',functions).replace('@GUARD@',guard).replace('@FRAGMENT@',fragment).replace('@RATING@','').replace('@SETUP@',''.join(setup)).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-parameter',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS6Earthliving native equipped passive application/itemGUID ownership/unequip/broken/admission controls and full enchant timer registration/replacement/persistence restore/twohour expiry; exact healing135/sourceHoT data guarded; healing power/proc payload separate.')

from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text();effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());audit=json.loads((scope/'spellstone-enchant-audit.json').read_text());raw=(scope/'dbc/SpellItemEnchantment.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);enchants={r[0]:r for r in struct.iter_unpack('<38I',raw[20:20+n*z])};setup=[];cases=[]
for row,rating in zip(audit,[7,13,20,30,50,60]):
 r=enchants[row['enchant']];passive=records[str(row['passive'])]['fields'];assert passive[71]==6 and passive[95]==108 and passive[80]+1==2 and passive[110]==22;assert passive[73]==6 and passive[97]==189 and passive[82]+1==rating and passive[112]==1<<19
 setup.append('store.rows['+str(row['enchant'])+']={'+','.join(map(str,[r[34],r[37],r[35],r[36]]))+',{'+','.join(map(str,r[11:14]))+'}};');cases.append('Check('+str(row['enchant'])+','+str(row['passive'])+','+str(rating)+');')
guard=block(source,'void Player::ApplyEnchantmentInternal(');guard=guard[guard.index('{')+1:guard.index('    if (!item->IsBroken())')]
fragment=source[source.index('                case ITEM_ENCHANTMENT_TYPE_EQUIP_SPELL:'):];fragment=block(fragment,'                    if (enchant_spell_id)')
functions='\n'.join(block(source,key) for key in ['void Player::UpdateEnchantTime(', 'void Player::AddEnchantmentDurations(', 'void Player::RemoveEnchantmentDurations(', 'void Player::RemoveEnchantmentDurationsReferences(', 'void Player::AddEnchantmentDuration('])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@COMBAT_ENUM@',block((root/'src/server/game/Entities/Unit/Unit.h').read_text(),'enum CombatRating')+';\n'+next(line for line in (root/'src/server/game/Entities/Unit/Unit.h').read_text().splitlines() if line.startswith('#define MAX_COMBAT_RATING'))).replace('@FUNCTIONS@',functions).replace('@GUARD@',guard).replace('@FRAGMENT@',fragment).replace('@RATING@',block(effects,'void AuraEffect::HandleModRating(')).replace('@SETUP@',''.join(setup)).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-parameter',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS6Spellstone native equipped-enchant guard and actual EQUIP_SPELL dispatch, exact passive casts/itemGUID removal, repeat/idempotence/independentitem preservation, unequipped/broken/script/level/skill/condition negatives; whole enchant timer registration/replacement/save/restore/reference cleanup and twohour-minus1/exactexpiry; whole rating189 applies/removes7/13/20/30/50/60spellhaste rating19 only, mode/nonplayer controls. Native2%DOT modifier amounts asserted and separately executed; final rating-to-percent conversion/world item storage adapters.')

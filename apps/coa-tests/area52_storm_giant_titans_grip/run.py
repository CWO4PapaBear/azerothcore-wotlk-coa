
from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
core=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
header=(root/'src/server/game/Entities/Player/Player.h').read_text()
storage=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text()
updates=(root/'src/server/game/Entities/Player/PlayerUpdates.cpp').read_text()
effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
shared=root/'apps/coa-tests/tyrant_equipment'
code=(shared/'harness.cpp').read_text()
code=code.replace('uint32 cls = 14, level = 10;', 'bool realm=false, spirit=false; uint32 cls = 14, level = 10;')
code=code.replace('    bool HasAura(uint32) const\n    {\n        return false;\n    }', '    bool HasAura(uint32 id, uint32=0) const {return id==84867?spirit:(id==49152&&penalty);}')
code=code.replace('    void CastSpell(Player *, uint32, uint32) {}', '    uint32 GetGUID()const{return 1;} bool IsPlayer()const{return true;} Player* ToPlayer(){return this;} void SetCanTitanGrip(bool v){m_canTitanGrip=v;UpdateTitansGrip();} void CastSpell(Player *, uint32 id, uint32){if(id==49152)penalty=true;}')
code=code.replace('void RemoveAurasDueToSpell(uint32 id)', 'void RemoveAurasDueToSpell(uint32 id, uint32=0)')
code+='\nnamespace AscensionFreePick { bool Applies(Player const* p){return p&&p->realm;} }\nbool CanArea52HopliteUseShield(Player const*){return false;}\n'
code+=block(core,'enum CustomEquipmentSpells')+';\n'
for signature in ['bool Player::HasBurningCommander() const','bool Player::HasValkyrGrip() const','bool Player::CanTitanGrip(', 'bool Player::CanUseTwoHandWithShield(']:code+=block(core,signature)+'\n'
code+=block(header,'bool IsTwoHandUsed() const').replace('bool IsTwoHandUsed','bool Player::IsTwoHandUsed')+'\n'
code+=block(updates,'void Player::UpdateTitansGrip()')+'\n'
find=block(storage,'uint8 Player::FindEquipSlot(')
case=find[find.index('case INVTYPE_WEAPON:'):find.index('case INVTYPE_TABARD:')]
code+='bool Player::FindTwoHandSlot(ItemTemplate const* proto)const{uint8 slots[2]={255,255};switch(proto->InventoryType){'+case+'}return slots[1]==EQUIPMENT_SLOT_OFFHAND;}\n'
code+='uint8 Player::FindSwapSlot(ItemTemplate const* proto)const{uint8 slots[4]={255,255,255,255};switch(proto->InventoryType){'+case+'}'
tail=find[find.index('// CoA dual two-handed builds'):find.index('// no free position')].replace('\n    }\n','\n',1)
code+='bool swap=true;'+tail+'return NULL_SLOT;}\n'
equip=block(storage,'InventoryResult Player::CanEquipItem(')
checks=equip[equip.index('uint32 type = pProto->InventoryType;'):equip.index('dest = ((INVENTORY_SLOT_BAG_0')]
code+='InventoryResult Player::CheckEquip(ItemTemplate const* pProto,uint8 eslot,bool swap,bool not_loading){'+checks+'return EQUIP_ERR_OK;}\n'
retain=block(core,'void Player::AutoUnequipOffhandIfNeed(')
code+=retain[:retain.index('ItemPosCountVec off_dest;')]+'removed=true;}\n'
code+=(shared/'cases.cpp').read_text().replace('int main()', 'int sharedCases()').rsplit('}',1)[0]+'return 0;}\n'
code+='''
using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_HIT=1;
struct SpellInfo{uint32 Id=46917;};
struct Spell{int effectHandleMode=1;Player* m_caster=nullptr;Player* unitTarget=nullptr;SpellInfo* m_spellInfo=nullptr;void EffectTitanGrip(SpellEffIndex);};
'''+block(effects,'void Spell::EffectTitanGrip(')+'\n'
code+=(Path(__file__).parent/'cases.cpp').read_text()
record=json.loads((scope/'dependency-records.json').read_text())['46917']['fields']
assert record[71:74]==[155,155,6] and record[97]==79 and record[112]==127 and record[82]-2**32+record[76]==-15
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS complete native equip checks/retention, Titan Grip effect and update; both equip orders, realm/ownership/dual-wield/type controls; preserved Commander/Guardian cases. Native root all-school -15% aura retained and legacy49152 removed only for owned Area52 TitanGrip. Broader acquisition/real inventory mutation and spirit-heal consumer remain separate.')

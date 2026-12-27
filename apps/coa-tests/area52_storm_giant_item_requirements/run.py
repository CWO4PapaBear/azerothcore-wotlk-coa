
from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
metadata=(root/'src/server/coa/Area52WindTalents.inc').read_text()
native=block((root/'src/server/game/Entities/Item/Item.cpp').read_text(),'bool Item::IsFitToSpellRequirements(')
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text()
names=set(re.findall(r'\b(?:ITEM_CLASS|INVTYPE|SKILL|INVENTORY_SLOT|EQUIPMENT_SLOT)_[A-Z0-9_]+',native))
constants=[]
for name in names:
 if name in ['INVENTORY_SLOT_BAG_0','EQUIPMENT_SLOT_OFFHAND']:continue
 match=re.search(r'\b'+name+r'\s*=\s*(\d+)',defs);assert match,name
 constants.append('constexpr uint32 '+name+'='+match[1]+';')
code=r"""
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using int32=std::int32_t;
@CONSTANTS@
constexpr uint32 INVENTORY_SLOT_BAG_0=255,EQUIPMENT_SLOT_OFFHAND=16;
constexpr int EFFECT_0=0,EFFECT_1=1,SPELLMOD_RANGE=5,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4;
constexpr uint32 SPELL_ATTR3_SUPPRESS_CASTER_PROCS=1,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=2;
struct flag96{uint32 a,b,c;flag96(uint32 a=0,uint32 b=0,uint32 c=0):a(a),b(b),c(c){}};
struct Effect{int EffectIndex=0;uint32 Effect=0,ApplyAuraName=0;int BasePoints=0,MiscValue=0;flag96 SpellClassMask;};
struct Duration{};struct Store{Duration row;Duration const* LookupEntry(uint32 id){assert(id==27);return &row;}}sSpellDurationStore;
struct SpellInfo{uint32 Id=0,SpellFamilyName=0,AttributesEx3=0,AttributesEx4=0,EquippedItemSubClassMask=354,EquippedItemInventoryTypeMask=0;int32 EquippedItemClass=2;float Speed=0;Duration const* DurationEntry=nullptr;std::array<Effect,3> Effects;bool IsAbilityOfSkillType(uint32)const{return false;}};
bool Area52WindMetadataEnabled=false;
@METADATA@
struct ItemTemplate{uint32 Class=2,SubClass=10,InventoryType=17;bool IsArmorVellum()const{return false;}bool IsWeaponVellum()const{return false;}};
struct Item{ItemTemplate info;uint32 bag=255,slot=15;ItemTemplate const* GetTemplate()const{return &info;}uint32 GetBagSlot()const{return bag;}uint32 GetSlot()const{return slot;}bool IsFitToSpellRequirements(SpellInfo const*)const;};
@NATIVE@
int main(){
 for(uint32 id:{12163u,12711u,12712u})for(bool realm:{false,true}){
  SpellInfo info;info.Id=id;Area52WindMetadataEnabled=realm;ConfigureArea52WindTalents(&info);
  assert(info.EquippedItemSubClassMask==(realm?1378u:354u));
  for(uint32 type:{1u,5u,6u,8u,10u}){Item item;item.info.SubClass=type;assert(item.IsFitToSpellRequirements(&info)==(type!=10||realm));item.slot=16;assert(item.IsFitToSpellRequirements(&info)==(type!=10||realm));}
  for(uint32 type:{0u,2u,3u,4u,7u,13u,15u,18u,19u,20u}){Item item;item.info.SubClass=type;assert(!item.IsFitToSpellRequirements(&info));}
  Item armor;armor.info.Class=4;assert(!armor.IsFitToSpellRequirements(&info));
  ConfigureArea52WindTalents(&info);assert(info.EquippedItemSubClassMask==(realm?1378u:354u));
 }
 SpellInfo other;other.Id=999;Area52WindMetadataEnabled=true;ConfigureArea52WindTalents(&other);assert(other.EquippedItemSubClassMask==354);Item staff;assert(!staff.IsFitToSpellRequirements(&other));
 SpellInfo any;any.EquippedItemClass=-1;any.EquippedItemSubClassMask=0;assert(staff.IsFitToSpellRequirements(&any));
 SpellInfo off;off.EquippedItemInventoryTypeMask=1u<<INVTYPE_WEAPONOFFHAND;off.EquippedItemSubClassMask=1378;staff.slot=16;assert(staff.IsFitToSpellRequirements(&off));staff.slot=15;assert(!staff.IsFitToSpellRequirements(&off));
}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@METADATA@',metadata).replace('@NATIVE@',native)
records=json.loads((scope/'dependency-records.json').read_text())
for id in [12163,12711,12712]:
 r=records[str(id)]['fields'];assert r[68:71]==[2,354,0]
assert re.search(r'\bITEM_SUBCLASS_WEAPON_STAFF\s*=\s*10\b',defs)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS full native Item.IsFitToSpellRequirements plus complete Area52 metadata: all3TwoHandSpecialization ranks now admit Staff as advertised, Axe2/Mace2/Sword2/Polearm unchanged, onehand/ranged/wand/fishing/armor controls rejected, offhand-twohand inventory specialcase, otherrealm/otherability unchanged. Actual worn-equipment transport and final physical damage aggregation remain separate; existing aura consumer evidence covers multipliers.')

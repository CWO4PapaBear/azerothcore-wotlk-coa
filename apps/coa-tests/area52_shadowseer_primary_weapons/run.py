from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();item=(root/'src/server/game/Entities/Item/Item.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();contract=(root/'src/server/coa/AscensionRealmFreepick.cpp').read_text()
methods='\n'.join(block(player,key) for key in ['bool Player::HasItemFitToSpellRequirements(','void Player::ApplyItemDependentAuras(','void Player::RemoveItemDependentAurasAndCasts('])+ '\n'+block(item,'bool Item::IsFitToSpellRequirements(')+'\n'+block(aura,'void AuraEffect::HandleModCastingSpeed(')+'\n'+block(unit,'void Unit::ApplyCastTimePercentMod(')+'\n'+block(contract,'void ApplyAscensionPathPassiveContract(')
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for id in [92839,92840]:
 r=records[str(id)]['fields'];assert r[4]&64 and r[71]==6 and r[95] in [79,216] and r[68]==2
 amount=r[80]+r[74];assert amount==(12 if id==92839 else 5)
 setup.append('{auto&info=manager.rows['+str(id)+'];info.Id='+str(id)+';info.EquippedItemClass='+str(r[68])+';info.EquippedItemSubClassMask='+str(r[69])+';info.EquippedItemInventoryTypeMask='+str(r[70])+';info.Effects[0].ApplyAuraName='+str(r[95])+';info.Effects[0].BasePoints='+str(r[80])+';ApplyAscensionPathPassiveContract(&info);}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@METHODS@',methods).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact passive weapon contract ->whole ItemIsFit/PlayerHasItemFit ->whole ApplyItemDependentAuras/RemoveItemDependentAurasAndCasts ->whole haste216handler and UnitApplyCastTimePercentMod. All21weapon subclasses, staff12percentcastspeed, onehand5percentaura, no weapon/armor/wand/disarm/ignoreditem, equip/repeat/unequip/staff->dagger/alternativeitem, sourceGUID and inactive/spec/removed spells guards. Magicdamage school consumer separatelyqualified; DB/equipment storage, aura insertion/erase, percentfloat and item usability services adapted.')

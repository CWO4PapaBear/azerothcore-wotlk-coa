from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/AscensionDummySystemHealing.cpp').read_text();cls=block(s,'class spell_dummysystem_healing_beacon_of_divinity :')
methods='\n'.join(block(cls,k) for k in ['static time_t DivineFavor(','bool CheckProc(','void HandleProc('])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@VALUE_ENUM@',block((root/'src/server/game/Spells/SpellDefines.h').read_text(),'enum SpellValueMod')+';').replace('@METHODS@',methods).replace('@SELECT@',block(s,'std::vector<Unit*> MostInjuredAllies(')).replace('@BASE@',block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'int32 SpellEffectInfo::CalcBaseValue(')).replace('@SETTER@',block((root/'src/server/game/Spells/Spell.cpp').read_text(),'void Spell::SetSpellValue('))
r=json.loads((scope/'dependency-records.json').read_text())['986085']['fields'];assert r[74]==8
child=block(s,'class spell_dummysystem_healing_beacon_of_divinity_heal :')
code=code.replace('@DIE@',str(r[74])).replace('@PRESERVE@',block(child,'void PreserveArea52Amount('))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole BeaconOfDivinity CheckProc/HandleProc/DivineFavor and native MostInjured selector, SpellSetSpellValue/CalcBaseValue: Beacon+5eligible injured raid/party before cap; outsiders/LOS/dead/full/totems/outofrange excluded; exact30%payload, onceFavor and currentcastsnapshot,wrongcaster/periodic/NaturalZeal/zero/foreignBeacon controls; queuedCDR resolvesGUID and offlineowner safely. World/aura/clock stores adapted; actual cast/healing delivery and SQL startup separate.')

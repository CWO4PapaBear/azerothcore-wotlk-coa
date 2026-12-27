from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/Area52Thunderpaw.inc').read_text().replace('#include "Pet.h"\n','').replace('#include "Area52Thunderpaw.h"\n','');mage=(root/'src/server/coa/AscensionDummyFixMage.cpp').read_text();decl=block(mage,'struct OverridePair')+';\n';a=mage.index('constexpr std::array<OverridePair, 7>');decl+=mage[a:mage.index('}};',a)+3]
source='namespace Area52Thunderpaw{constexpr uint32 Thunderstruck=979727,Pound=997121;'+block(source,'uint32 PetDamage(')+block(source,'class Damage final')+';'+block(source,'bool Supported(')+'}'
correction=block(mage,'for (OverridePair const& pair : MAGE_OVERRIDES)');start=mage.index('void ApplyAscensionDummyFixMageContracts(');correction+=block(mage[start:],'if (spellInfo->Id == 997121)')
script=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();assert 'new Area52Thunderpaw::Damage();' in script and '#include "Area52Thunderpaw.inc"' in script
assert 'spell == Area52Thunderpaw::Thunderstruck || spell == Area52Thunderpaw::Pound' in script
raw=(scope/'staged/server/Spell.dbc').read_bytes();n=struct.unpack_from('<I',raw,4)[0];rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*936])};row=rows[997121];assert row[95]==337 and row[74]==0 and row[80]==997476 and row[113]==0 and row[72]==row[96]==row[117]==0
for id in [997476,997477,997478,997479,997480]:assert rows[id][12]==144 and rows[id][208]==4 and rows[id][210]&64
records=json.loads((scope/'dependency-records.json').read_text());assert all(records[str(965729+rank)]['fields'][81]+records[str(965729+rank)]['fields'][75]==rank*2 for rank in [1,2,3])
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();assert unit.count('sScriptMgr->ModifySpellDamageTaken(')==1 and unit.count('sScriptMgr->ModifyMeleeDamage(')==1 and effects.count('damage = Area52Thunderpaw::PetDamage(caster, damage);')==2
healing=block(effects,'void AuraEffect::HandlePeriodicHealAurasTick(');assert 'PetDamage' not in healing
baseline=subprocess.check_output(['git','-C',str(root),'show','HEAD:src/server/game/Spells/Auras/SpellAuraEffects.cpp']).decode();assert healing==block(baseline,'void AuraEffect::HandlePeriodicHealAurasTick(')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@SOURCE@',source).replace('@DECL@',decl).replace('@CORRECTION@',correction)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS complete native Thunderpaw UnitScript damage callback: Thunderstruck 0..3 copies at5%SP versusNPC/3%player-controlled targets, nonnegativeSP and integer boundaries; original and authorized Storm Smash admission. Devastating Pound own Lacerate0..5 stacks/all5ranks, wrong caster/enchant/form/ability/realm/null/zero damage rejected. Actual7override corrections executed with wrong-effect/wrong-original controls; paired root/proc-neutralization and support gates tested. Spell interaction and aura storage are adapted; native inheritance and armor/damage-dispatch gates remain separate. No live gameplay claim.')

print('PASS native Hunter vs. Wild pet damage consumer for all3ranks/2-4-6percent and direct/melee/periodic callbacks; active rank ownership/removal, tamed-beast/current-pet checks, owner forms and wrong companion/realm/null/zero controls. Existing owner AP/RAP and inherited pet stats are unchanged. No late OnDamage mutation; source confirms three distinct early damage pipelines before their normal mitigation/logging stages. World/ownership/aura/value storage are boundary adapters.')

from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
support=(root/'src/server/coa/AscensionWhiteWalkerSupport.cpp').read_text();paladin=(root/'src/server/coa/AscensionHeroPaladin.cpp').read_text();priest=(root/'src/server/coa/AscensionHeroPriest.cpp').read_text()
classes=[]
for text,name in [(support,'aura_area52_benediction'),(support,'spell_area52_benediction_party'),(paladin,'aura_hero_paladin_benediction'),(priest,'aura_hero_priest_reach_capstone')]:
 classes.append(extract(text,'class '+name).replace('class '+name,'struct '+name)+';')
energy=extract((root/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectAscensionRestoreBaseManaPct(')
records=json.loads((scope/'dependency-records.json').read_text())
for id,percent in [(411113,10),(411114,20),(411115,30),(411116,30)]:
 r=records[str(id)]['fields'];assert r[71]==166 and r[80]+1==percent
faith=records['965811']['fields'];assert faith[71]==30 and faith[80]+faith[74]==2
assert records['411115']['fields'][117]==411116 and records['411116']['fields'][117]==811116
for id,child in [(20101,411113),(20102,411114),(20103,411115)]:
 r=records[str(id)]['fields'];assert r[72]==6 and r[96]==42 and r[117]==child
 assert records[str(child)]['fields'][86]==1
assert records['411116']['fields'][86:88]==[20,20] and records['811116']['fields'][86]==21
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();ownerBranch=extract(unit,'    if (killer && (killer->IsPet() || killer->IsTotem()))');tail=unit[unit.index(ownerBranch)+len(ownerBranch):];killerBranch=extract(tail,'    if (killer != victim)')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CLASSES@','\n'.join(classes)).replace('@ENERGY@',energy).replace('@OWNER_KILL@',ownerBranch).replace('@KILLER@',killerBranch)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS exact native UnitKill ownerPet/Totem+directkiller routing blocks ->registeredtyped Benediction Area52+hero check/OnProc callbacks ->whole native baseMana reward10/20/30%. Ownplayer/pet/totem once, foreignplayer/pet/noowner/NPC/self/nonhonor rejected, actualNULLspell-context kill semantics retained,5000ms controls/no doubleowner award; looting/rewards/world outerKill and generic ProcSkillsAndAuras dispatch adapted, callbackdefault166 transport explicit.')

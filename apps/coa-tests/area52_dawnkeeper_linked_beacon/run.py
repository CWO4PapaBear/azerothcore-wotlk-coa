from pathlib import Path
import os,json,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();header=(root/'src/server/game/Spells/SpellInfo.h').read_text();shared=(root/'src/server/shared/SharedDefines.h').read_text();effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
enums='\n'.join(block(header,'enum '+k)+';' for k in ['SpellCastTargetFlags','SpellTargetReferenceTypes','SpellTargetObjectTypes','SpellTargetCheckTypes','SpellTargetSelectionCategories','SpellTargetDirectionTypes','SpellEffectImplicitTargetTypes'])+block(shared,'enum Targets')+';'
tables=[]
for cls in ['SpellImplicitTargetInfo','SpellEffectInfo']:
 a=source.index('std::array<'+cls+'::StaticData');b=source.index('} };',a)+4;tables.append(source[a:b])
functions='\n'.join(block(source,k) for k in ['uint32 GetTargetFlagMask(','uint32 SpellImplicitTargetInfo::GetExplicitTargetMask(','uint32 SpellEffectInfo::GetMissingTargetMask(','SpellEffectImplicitTargetTypes SpellEffectInfo::GetImplicitTargetType()','SpellTargetObjectTypes SpellEffectInfo::GetUsedTargetObjectType()','void SpellInfo::_InitializeExplicitTargetMask()','bool SpellInfo::NeedsExplicitUnitTarget()','bool SpellInfo::NeedsToBeTriggeredByCaster('])
r=json.loads((scope/'dependency-records.json').read_text());setup=[]
for id in [53563,53651]:
 f=r[str(id)]['fields'];setup.append('{auto&s=manager.rows['+str(id)+'];s.Id='+str(id)+';s.Targets='+str(f[16])+';')
 for i in range(3):setup.append('s.Effects['+str(i)+']={'+str(f[71+i])+','+str(f[116+i])+','+str(f[86+i])+','+str(f[89+i])+'};')
 setup.append('s._InitializeExplicitTargetMask();}')
assert r['53563']['fields'][95]==284 and r['53563']['fields'][116]==53651
assert r['53651']['fields'][71]==128 and r['53651']['fields'][86]==1
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@TABLES@','\n'.join(tables)).replace('@FUNCTIONS@',functions).replace('@LINKED@',block(effects,'void AuraEffect::HandleAuraLinked(')).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native target descriptor/mask initialization, NeedsToBeTriggeredByCaster and AuraEffect HandleAuraLinked: actual53563->53651 selects Beacon target as child caster, repeated/reapply stacks, own linked cleanup preserves foreign child; explicit-target positive control selects original healer and missingcaster/helper controls. Native target tables/current data executed; grid area propagation and SQL linked-spell companion remain separate.')

from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();header=(root/'src/server/game/Spells/SpellInfo.h').read_text();defs=(root/'src/server/shared/SharedDefines.h').read_text();spell=(root/'src/server/game/Spells/Spell.cpp').read_text()
enums='\n'.join(block(header,'enum '+name)+';' for name in ['SpellCastTargetFlags','SpellTargetReferenceTypes','SpellTargetObjectTypes','SpellTargetCheckTypes']);enums+=block(defs,'enum Targets')+';'+block(defs,'enum SpellCastResult')+';'
table=info[info.index('SpellImplicitTargetInfo::StaticData'):];table=table[:table.index('};')];descriptors=[]
for id in [21,25]:
 line=next(line for line in table.splitlines() if re.search(r'//\s*'+str(id)+r'\s',line));tokens=re.findall(r'\bTARGET_[A-Z0-9_]+',line[:line.index('//')]);assert len(tokens)==5;descriptors.append('if(target=='+str(id)+')return{'+','.join([tokens[0],tokens[1],tokens[3]])+'};')
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id in [527,988,4987]:
 r=records[str(id)]['fields'];assert r[86] in [21,25];cases.append('Run('+str(id)+','+str(r[86])+');')
marker='    if (Player* player = m_caster->ToPlayer(); AscensionFreePick::Applies(player))\n        if (Unit* target = m_targets.GetUnitTarget(); target && !player->IsFriendlyTo(target)'
guard=spell[spell.index(marker):spell.index('\n\n',spell.index(marker))] if marker in spell else ''
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@DESCRIPTORS@',''.join(descriptors)).replace('@MASK@',block(info,'uint32 SpellImplicitTargetInfo::GetExplicitTargetMask(')).replace('@EXPLICIT@',block(info,'SpellCastResult SpellInfo::CheckExplicitTarget(')).replace('@GUARD@',guard).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native target21/25 descriptor -> whole GetExplicitTargetMask -> whole CheckExplicitTarget plus exact Area52 friendly DispelMagic guard.527/988/4987 friendly/self allowed, hostile rejected on Area52, legacyDispelMagicANY preserved, noTarget/nonnull item controls; source-native target enums and frozen descriptors. Remaining CheckTarget/worldvisibility/range/LOS/state checks are shared admission boundaries, actor/faction methods adapted.')

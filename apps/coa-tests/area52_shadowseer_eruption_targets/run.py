
from pathlib import Path
import json,os,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
spell=(R/'src/server/game/Spells/Spell.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();header=(R/'src/server/game/Spells/SpellInfo.h').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text();metadata=(R/'src/server/coa/Area52Shadowseer.inc').read_text()
enums='\n'.join(block(header,'enum '+name)+';' for name in ['SpellTargetReferenceTypes','SpellTargetObjectTypes','SpellTargetCheckTypes','SpellTargetSelectionCategories','SpellTargetDirectionTypes']);enums+=block(defs,'enum Targets')+';'
rows={int(m[2]):m[1] for line in info[info.index('SpellImplicitTargetInfo::_data'):info.index('};',info.index('SpellImplicitTargetInfo::_data'))].splitlines() if (m:=re.match(r'\s*\{([^}]+)\},\s*//\s*(\d+)\b',line))}
setup=''.join('SpellImplicitTargetInfo::_data['+str(id)+']={'+rows[id]+'};' for id in [6,15,16,53])
methods='\n'.join(block(info,key) for key in ['SpellTargetReferenceTypes SpellImplicitTargetInfo::GetReferenceType(','SpellTargetObjectTypes SpellImplicitTargetInfo::GetObjectType(','SpellTargetCheckTypes SpellImplicitTargetInfo::GetCheckType('])+'\n'+block(spell,'void Spell::SelectImplicitAreaTargets(')
manager=(R/'src/server/game/Spells/SpellMgr.cpp').read_text();point=manager.index('sScriptMgr->OnLoadSpellCustomAttr(spellInfo);');assert manager.index('spellInfo->_InitializeExplicitTargetMask();',point)>point
method=block(metadata,'    void OnLoadSpellCustomAttr(');a=method.index('        if (!Area52Shadowseer::MetadataEnabled');guard=method[a:method.index('return;',a)+len('return;')];marker='        if (info->Id == 760122';branch=block(method,marker) if marker in method else ''
records=json.loads((T/'dependency-records.json').read_text());q=json.loads((T/'queue.json').read_text());ids=next(row['all_ranks'] for row in q if row['key']=='ability:1640');cases=[]
for id in ids:
 r=records[str(id)]['fields'];assert r[71]==2 and r[86]==6 and r[89]==16 and r[212]==10
 cases.append('Run('+','.join(map(str,[id,r[86],r[89],r[212]]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@SETUP@',setup).replace('@METHODS@',methods).replace('@GUARD@',guard).replace('@BRANCH@',branch).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all8 VoidEruption ranks actual native target-reference metadata and complete SelectImplicitAreaTargets: destination-centered10yard search and10target cap, 0/1/9/10/11/20neighbors, excluded primary resize boundary, distant caster and friendly/outside controls. Area grid/hostility lookup, valid-target storage dedup, spellmod and hook transports adapted; native explicit-unit selection source-traced.')

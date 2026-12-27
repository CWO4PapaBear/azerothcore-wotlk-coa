
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();header=(R/'src/server/game/Spells/SpellInfo.h').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text();spell=(R/'src/server/game/Spells/Spell.cpp').read_text()
enums='\n'.join(block(header,'enum '+name)+';' for name in ['SpellTargetReferenceTypes','SpellTargetObjectTypes','SpellTargetCheckTypes','SpellTargetSelectionCategories','SpellTargetDirectionTypes'])+block(defs,'enum Targets')+';'
table=info[info.index('SpellImplicitTargetInfo::_data'):info.index('};',info.index('SpellImplicitTargetInfo::_data'))]
rows={int(m[2]):m[1] for line in table.splitlines() if (m:=re.match(r'\s*\{([^}]+)\},\s*//\s*(\d+)\b',line))}
setup=''.join('SpellImplicitTargetInfo::_data['+str(id)+']={'+rows[id]+'};' for id in [6,15,16,53])
methods='\n'.join(block(info,key) for key in ['SpellTargetReferenceTypes SpellImplicitTargetInfo::GetReferenceType(','SpellTargetObjectTypes SpellImplicitTargetInfo::GetObjectType(','SpellTargetCheckTypes SpellImplicitTargetInfo::GetCheckType('])+'\n'+block(spell,'void Spell::SelectImplicitAreaTargets(')
data=(T/'dbc/SpellRadius.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',data);radius={r[0]:r for r in struct.iter_unpack('<'+str(z//4)+'I',data[20:20+n*z])}
records=json.loads((T/'dependency-records.json').read_text());calls=[]
for id in [27285,47833,47834]:
 r=records[str(id)]['fields'];assert r[71]==2 and r[86]==16 and r[89]==0 and r[212]==0
 rad=radius[r[92]];assert rad[2]==0
 amount=struct.unpack('<f',struct.pack('<I',rad[1]))[0];calls.append('Run('+str(id)+','+str(amount)+'f);')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@SETUP@',setup).replace('@METHODS@',methods).replace('@CASES@',''.join(calls))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS3actual Seed explosion ranks full native SelectImplicitAreaTargets with native reference/check metadata, captured radius, no target cap, 0/1/10/11/20/80/101neighbors, destinationcenter far fromcaster, friendly/outside exclusions. Grid/hostility/validity transport and no radius modifiers adapted; native LOS callback separately executed.')

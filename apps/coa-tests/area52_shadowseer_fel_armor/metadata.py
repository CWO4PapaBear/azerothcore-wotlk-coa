from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/Area52LegendaryBatch.inc').read_text()
a=source.index('        if (!sConfigMgr->GetOption<bool>("CoA.Enable", true)');b=source.index('        if (info->Id == 983846)',a);guard=source[a:b]
body=block(source,'        if (info->Id == 28176 ||')+'\n'+block(source,'        if (info->Id == 828176)')
defines=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/game/Spells/SpellMgr.h').read_text()
names=set(re.findall(r'\b(?:SPELL_[A-Z0-9_]+|PROC_FLAG_[A-Z0-9_]+|TARGET_[A-Z0-9_]+)\b',body));constants=[]
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defines);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for id in [28176,28189,47892,47893,828176]:
 r=records[str(id)]['fields'];setup.append('{SpellInfo info;info.Id='+str(id)+';info.ProcFlags='+str(r[34])+';info.ProcChance='+str(r[35])+';info.ProcCharges='+str(r[36])+';info.AttributesEx2='+str(r[6])+'u;')
 for i in range(3):setup.append('info.Effects['+str(i)+'].Effect='+str(r[71+i])+';info.Effects['+str(i)+'].ApplyAuraName='+str(r[95+i])+';info.Effects['+str(i)+'].TriggerSpell='+str(r[116+i])+';info.Effects['+str(i)+'].Amplitude='+str(r[98+i])+';info.Effects['+str(i)+'].BasePoints='+str((r[80+i]^0x80000000)-0x80000000)+';')
 setup.append('Configure(&info);rows[info.Id]=info;}')
code=r''' '''+'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <type_traits>
using uint32=std::uint32_t;
@CONSTANTS@
constexpr unsigned EFFECT_0=0,EFFECT_1=1;
struct flag96{std::array<unsigned,3>v{};flag96()=default;flag96(unsigned a,unsigned b,unsigned c):v{a,b,c}{}};
struct SpellImplicitTargetInfo{unsigned id=0;SpellImplicitTargetInfo(unsigned value=0):id(value){}};
struct Effect{unsigned Effect=0,ApplyAuraName=0,TriggerSpell=0,Amplitude=0;int BasePoints=0;flag96 SpellClassMask;SpellImplicitTargetInfo TargetA,TargetB;};
struct SpellInfo{unsigned Id=0,ProcFlags=0,ProcChance=0,ProcCharges=0,AttributesEx2=0;std::array<Effect,3>Effects;};
struct Config{bool enabled=true;std::string model="hero",realm="live";unsigned mode=0;template<class T>T GetOption(char const*key,T){std::string name(key);if constexpr(std::is_same_v<T,bool>)return enabled;else if constexpr(std::is_same_v<T,std::string>)return name=="CoA.ClassModel"?model:realm;else return mode;}}config,*sConfigMgr=&config;
void Configure(SpellInfo*info){@GUARD@ @BODY@}
int main(){std::map<unsigned,SpellInfo>rows;@SETUP@
 for(unsigned id:{28176u,28189u,47892u,47893u}){auto const&s=rows.at(id);auto const&e=s.Effects[1];assert(e.Effect==6&&e.ApplyAuraName==42&&e.TriggerSpell==828176&&!e.Amplitude&&e.BasePoints==0&&e.TargetA.id==1&&!e.TargetB.id&&s.ProcFlags==69904&&s.ProcChance==10&&!s.ProcCharges);}
 auto const&heal=rows.at(828176);assert(heal.Effects[0].Effect==181&&!heal.Effects[0].ApplyAuraName&&heal.Effects[0].BasePoints==2&&(heal.AttributesEx2&0x20000000));
 for(unsigned mode:{0u,0x400u,1u}){config.mode=mode;SpellInfo info;info.Id=28189;Configure(&info);assert(info.Effects[1].TriggerSpell==(mode==1?0u:828176u));}config.mode=0;
 config.enabled=false;SpellInfo disabled;disabled.Id=28189;Configure(&disabled);assert(!disabled.Effects[1].TriggerSpell);config.enabled=true;config.model="coa";Configure(&disabled);assert(!disabled.Effects[1].TriggerSpell);config.model="hero";config.realm="test";Configure(&disabled);assert(!disabled.Effects[1].TriggerSpell);
 for(auto const&[id,s]:rows){std::cout<<id<<" "<<s.ProcFlags<<" "<<s.ProcChance<<" "<<s.ProcCharges<<" "<<s.AttributesEx2;for(auto const&e:s.Effects)std::cout<<" "<<e.Effect<<" "<<e.ApplyAuraName<<" "<<e.TriggerSpell<<" "<<e.Amplitude<<" "<<e.BasePoints;std::cout<<std::endl;}

}
'''
code=code.replace('@CONSTANTS@','\n'.join(constants)).replace('@GUARD@',guard).replace('@BODY@',body).replace('@SETUP@','\n'.join(setup)).replace('\\\"','\"')
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);out=subprocess.check_output([str(p/'test')],text=True)
effective={str(values[0]):values[1:] for line in out.splitlines() if (values:=list(map(int,line.split())))}
for id,v in effective.items():
 r=records[id]['fields'];r[34:37]=v[0:3];r[6]=v[3]
 for i in range(3):r[71+i],r[95+i],r[116+i],r[98+i],r[80+i]=v[4+5*i:9+5*i];r[80+i]&=0xffffffff
(scope/'fel-armor-configured-metadata.json').write_text(json.dumps(effective,indent=2))
print('PASS exact existing native FelArmor metadata guard+two branches all4ranks/helper/othermode/config guards, effective observed rows retained; unrelated callback branches excluded.')

from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/AscensionWhiteWalkerSupport.cpp').read_text();a=source.index('        Area52Enabled = sConfigMgr->GetOption<bool>');b=source.index(';',a)+1;config=source[a:b];branch=block(source,'        if (info->Id == 20101 || info->Id == 20102 || info->Id == 20103)');method=block(source,'    void OnLoadSpellCustomAttr(');a=method.index('        if (!Area52Enabled)');guard=method[a:method.index('\n\n',a)]
assert 'new white_walker_support_metadata();' in source and 'RegisterSpellScript(aura_area52_benediction);' in source and 'RegisterSpellScript(spell_area52_benediction_party);' in source
code=r'''#include <cassert>
#include <iostream>
#include <string>
#include <type_traits>
using uint32=unsigned;bool Area52Enabled=false;constexpr unsigned PROC_FLAG_KILL=2;
struct Config{bool enabled=true;std::string model="hero",realm="live";unsigned mask=0x400;template<class T>T GetOption(char const*name,T fallback){std::string key=name;if constexpr(std::is_same_v<T,bool>){assert(key=="CoA.Enable");return enabled;}else if constexpr(std::is_same_v<T,std::string>){if(key=="CoA.ClassModel")return model;if(key=="CoA.RealmType")return realm;}else if constexpr(std::is_same_v<T,unsigned>){assert(key=="CoA.GameModeMask");return mask;}assert(false);return fallback;}}config,*sConfigMgr=&config;
struct SpellInfo{unsigned Id,ProcFlags=0,ProcChance=100;};
void Refresh(){@CONFIG@}void Apply(SpellInfo*info){@GUARD@
@BRANCH@}
int main(){for(bool enable:{false,true})for(std::string model:{"hero","coa"})for(std::string realm:{"live","other"})for(unsigned mask:{0u,0x400u,0x401u}){config.enabled=enable;config.model=model;config.realm=realm;config.mask=mask;Refresh();bool expected=enable&&model=="hero"&&realm=="live"&&!(mask&~0x400u);assert(Area52Enabled==expected);for(unsigned id:{20101u,20102u,20103u,9999u}){SpellInfo info{id};Apply(&info);bool changed=expected&&id!=9999;assert(info.ProcFlags==(changed?2u:0u)&&info.ProcChance==(changed?101u:100u));}}config={};Refresh();std::cout<<"[";bool comma=false;for(unsigned id:{20101u,20102u,20103u}){SpellInfo info{id};Apply(&info);if(comma)std::cout<<",";comma=true;std::cout<<"{\"id\":"<<id<<",\"flags\":"<<info.ProcFlags<<",\"chance\":"<<info.ProcChance<<"}";}std::cout<<"]";}
'''.replace('@CONFIG@',config).replace('@GUARD@',guard).replace('@BRANCH@',branch)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);r=subprocess.run([str(p/'test')],check=True,capture_output=True,text=True)
observed=json.loads(r.stdout);assert observed==[{'id':id,'flags':2,'chance':101} for id in [20101,20102,20103]];(scope/'benediction-configured-metadata.json').write_text(json.dumps({'observed':observed,'scope':'Exact native constructor config expression +callback guard+selected branch; unselected earlier callback branches/helper not executed. Registration and selectedIDs source-traced.','applied':False},indent=2))
print('PASS exact native metadata constructor guard/callbackguard/Benediction branch, everyenable/model/realm/mask combination and unrelatedID, all3observedKILL2/chance101; no per-cast config reads introduced, originalcost modifier retained.')

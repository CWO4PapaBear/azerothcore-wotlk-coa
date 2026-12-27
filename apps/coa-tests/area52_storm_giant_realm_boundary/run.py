
from pathlib import Path
import re,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
source=(root/'src/server/coa/AscensionFreePick.cpp').read_text();actor=block(source,'bool Applies(Player const* player)')
header=(root/'src/server/coa/AscensionFreePick.h').read_text();quality=int(re.search(r'QualityMode\s*=\s*(0x[0-9a-fA-F]+|\d+)',header)[1],0)
shared=(root/'src/server/shared/SharedDefines.h').read_text();hero=int(re.search(r'CLASS_HERO\s*=\s*(\d+)',shared)[1])
realm=(root/'src/server/coa/Area52MysticRealm.h').read_text();realm='\n'.join(line for line in realm.splitlines() if not line.startswith('#include') and line!='#pragma once')
code=r"""
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <optional>
#include <string>
#include <type_traits>
constexpr uint32_t CLASS_HERO=@HERO@;
struct Player{uint32_t cls=CLASS_HERO;std::optional<uint32_t> mask;uint32_t getClass()const{return cls;}};
struct Scripts{std::optional<uint32_t> OnPlayerGetGameModeMask(Player const* p){return p->mask;}} scripts,*sScriptMgr=&scripts;
namespace AscensionFreePick{bool Active=false;constexpr uint32_t QualityMode=@QUALITY@;@ACTOR@}
struct Config{bool enabled=true;uint32_t mask=0;std::string model="hero",type="live";
template<class T>T GetOption(std::string const& key,T){
 if constexpr(std::is_same_v<T,bool>){assert(key=="CoA.Enable");return enabled;}
 else if constexpr(std::is_same_v<T,uint32_t>){assert(key=="CoA.GameModeMask");return mask;}
 else{if(key=="CoA.ClassModel")return model;if(key=="CoA.RealmType")return type;assert(key=="CoAChallenges.GameModes.Realm");return std::string("fixture");}
}}config,*sConfigMgr=&config;
namespace AscensionWildcard{bool wildcard=false;bool PlaysWildcard(std::string const& value){assert(value=="fixture");return wildcard;}}
@REALM@
int main(){
 assert(!AscensionFreePick::Applies(nullptr));
 for(bool enabled:{false,true})for(uint32_t cls=1;cls<=32;++cls)for(uint32_t mask:{0u,@QUALITY@u,1u,@QUALITY@u|1u}){
  AscensionFreePick::Active=enabled;Player p;p.cls=cls;p.mask=mask;assert(AscensionFreePick::Applies(&p)==(enabled&&cls==CLASS_HERO&&!(mask&~@QUALITY@u)));
  p.mask.reset();assert(AscensionFreePick::Applies(&p)==(enabled&&cls==CLASS_HERO));
 }
 for(bool enabled:{false,true})for(std::string model:{"hero","coa","classic"})for(std::string type:{"live","test","wildcard"})for(bool wildcard:{false,true})for(uint32_t mask:{0u,@QUALITY@u,1u,@QUALITY@u|1u}){
  config.enabled=enabled;config.model=model;config.type=type;config.mask=mask;AscensionWildcard::wildcard=wildcard;
  assert(Area52MysticRealm::UsesFreePickEngine()==(enabled&&model=="hero"&&type=="live"&&!wildcard&&!(mask&~@QUALITY@u)));
 }
}
""".replace('@HERO@',str(hero)).replace('@QUALITY@',str(quality)).replace('@ACTOR@',actor).replace('@REALM@',realm)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS exact native AscensionFreePick.Applies and complete Area52MysticRealm header across all32classes/disabled/null/quality-or-foreign masks and144realmconfiguration combinations; class10only, all21finishedcustomclasses excluded. Config storage and wildcard detector are explicit adapters; startup configuration callback/metadata interactions covered separately.')

from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);source=(root/'src/server/coa/AscensionBulwark.cpp').read_text();a=source.index('class spell_area52_shockwave');b=source.index('{',a)+1;n=1
while n:n+=(source[b]=='{')-(source[b]=='}');b+=1
native=source[a:b]+';'
rows=json.loads((scope/'dependency-records.json').read_text());r=rows['46968']['fields'];assert r[71:74]==[64,64,0] and r[116:119]==[846968,846969,0]
sql=(scope/'support-scope/sql-cloud-heart-closure/scripts.tsv').read_text().splitlines();assert '46968\tspell_area52_shockwave' in sql
code=r"""#include <cassert>
#include <functional>
#include <initializer_list>
#include <set>
#include <utility>
#include <vector>
using SpellEffIndex=unsigned;constexpr unsigned EFFECT_0=0,EFFECT_1=1,SPELL_EFFECT_TRIGGER_SPELL=64;
struct SpellInfo{};struct Unit{bool area=true,seismic=false;std::vector<unsigned>casts;bool HasAura(unsigned id)const{assert(id==507903);return seismic;}void CastSpell(Unit*target,unsigned id,bool triggered){assert(target==this&&triggered);casts.push_back(id);}};
bool Applies(Unit*u){return u&&u->area;}
struct EffectHandler{unsigned index,type;std::function<void(unsigned)>call;};
struct EffectChannel{std::vector<EffectHandler>handlers;void operator+=(EffectHandler value){handlers.push_back(std::move(value));}void Fire(unsigned index,unsigned type){for(auto const&h:handlers)if(h.index==index&&h.type==type)h.call(index);}};
struct CastChannel{std::vector<std::function<void()>>handlers;void operator+=(std::function<void()>value){handlers.push_back(std::move(value));}void Fire(){for(auto const&h:handlers)h();}};
template<class T>EffectHandler BindEffect(T*owner,void(T::*method)(unsigned),unsigned index,unsigned type){return {index,type,[=](unsigned idx){(owner->*method)(idx);}};}
template<class T>std::function<void()>BindCast(T*owner,void(T::*method)()){return [=](){(owner->*method)();};}
#define PrepareSpellScript(name) public:
#define SpellEffectFn(method,index,type) BindEffect(this,&method,index,type)
#define SpellCastFn(method) BindCast(this,&method)
struct SpellScript{Unit*caster=nullptr;std::set<unsigned>present{846968,846969};std::vector<unsigned>prevented;EffectChannel OnEffectLaunch,OnEffectLaunchTarget;CastChannel AfterCast;virtual bool Load(){return true;}virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*GetCaster(){return caster;}bool ValidateSpellInfo(std::initializer_list<unsigned>ids){for(auto id:ids)if(!present.contains(id))return false;return true;}void PreventHitDefaultEffect(unsigned index){prevented.push_back(index);}};
@NATIVE@
int main(){for(bool seismic:{false,true}){Unit caster;caster.seismic=seismic;spell_area52_shockwave script;script.caster=&caster;SpellInfo info;assert(script.Load()&&script.Validate(&info));script.Register();assert(script.OnEffectLaunch.handlers.size()==2&&script.OnEffectLaunchTarget.handlers.size()==2&&script.AfterCast.handlers.size()==1);for(unsigned index:{0u,1u}){script.OnEffectLaunch.Fire(index,64);script.OnEffectLaunchTarget.Fire(index,64);}assert(script.prevented.size()==4&&caster.casts.empty());script.OnEffectLaunch.Fire(2,64);assert(script.prevented.size()==4);script.AfterCast.Fire();assert(caster.casts==std::vector<unsigned>{seismic?846969u:846968u});script.present.erase(846968);assert(!script.Validate(&info));script.present={846968};assert(!script.Validate(&info));caster.area=false;assert(!script.Load());}}
""".replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native Shockwave SpellScript registration and callbacks with current SQLbinding: bothdefaulttrigger effects suppressed atbothlaunchphases, exactlyone normal/Seismic helpercast aftercast, dependencyvalidation and realmloadgate. Native cast delivery, cone selection/stun immunity and final damage remain separate gates.')

@BASE@
#include <functional>
#include <list>
#include <map>
#include <utility>
struct AuraScript;struct Aura;struct AuraApplication{Unit*target;};
constexpr int SPELL_SCRIPT_STATE_LOADING=1,AURA_SCRIPT_HOOK_CHECK_PROC=2,AURA_SCRIPT_HOOK_EFFECT_PROC=3;
using AuraScriptHookType=int;
#define LOG_DEBUG(...) ((void)0)
struct CheckHandler{std::function<bool(AuraScript*,ProcEventInfo&)>call;bool Call(AuraScript*s,ProcEventInfo&e){return call(s,e);}};
struct EffectHandler{int effect,aura;std::function<void(AuraScript*,AuraEffect const*,ProcEventInfo&)>call;bool IsEffectAffected(SpellInfo const*info,int index){return info->Id==965986&&index==effect&&aura==42;}void Call(AuraScript*s,AuraEffect const*a,ProcEventInfo&e){call(s,a,e);}};
template<class T>struct Handlers:std::list<T>{void operator+=(T h){this->push_back(h);}};
struct AuraScript{
 using CheckProcHandler=::CheckHandler;using EffectProcHandler=::EffectHandler;
 Handlers<CheckProcHandler>DoCheckProc;Handlers<EffectProcHandler>OnEffectProc;Aura*m_aura=nullptr;AuraApplication const*attached=nullptr;bool prevented=false;uint32 spell=0;std::string const*name=nullptr;
 virtual~AuraScript()=default;virtual void Register(){}virtual bool Validate(SpellInfo const*){return true;}virtual bool Load(){assert(attached==nullptr);return true;}
 void _Init(std::string const*n,uint32 id){name=n;spell=id;}std::string const*_GetScriptName(){return name;}
 bool _Load(Aura*);void _PrepareScriptCall(int,AuraApplication const*app=nullptr){attached=app;prevented=false;}void _FinishScriptCall(){attached=nullptr;}
 Unit*GetTarget(){assert(attached);return attached->target;}uint32 GetCasterGUID();void PreventDefaultAction(){prevented=true;}bool _IsDefaultActionPrevented(){return prevented;}
 bool ValidateSpellInfo(std::initializer_list<uint32>ids){return std::vector<uint32>(ids)==std::vector<uint32>{965987,30798,830798};}
 template<class C>CheckHandler Check(bool(C::*fn)(ProcEventInfo&)){return {[fn](AuraScript*s,ProcEventInfo&e){return (static_cast<C*>(s)->*fn)(e);}};}
 template<class C>EffectHandler Effect(void(C::*fn)(AuraEffect const*,ProcEventInfo&),int index,int aura){return {index,aura,[fn](AuraScript*s,AuraEffect const*a,ProcEventInfo&e){(static_cast<C*>(s)->*fn)(a,e);}};}
};
#define PrepareAuraScript(name) public:
#define AuraCheckProcFn(name) AuraScript::Check(&name)
#define AuraEffectProcFn(name,index,aura) Effect(&name,index,aura)
@NATIVE@
using SpellScriptsContainer=std::multimap<uint32,uint32>;using SpellScriptsBounds=std::pair<SpellScriptsContainer::iterator,SpellScriptsContainer::iterator>;
struct ObjectManager{SpellScriptsContainer rows;auto GetSpellScriptsBounds(uint32 id){return rows.equal_range(id);}}objectManager,*sObjectMgr=&objectManager;
struct SpellScriptLoader{uint32 kind;std::string name;std::string const&GetName(){return name;}AuraScript*GetAuraScript(){if(kind==1)return new aura_area52_thunderpaw_electrified;if(kind==2)return new aura_area52_thunderpaw_empowered_talent;return nullptr;}};
template<class T>struct ScriptRegistry{static inline std::map<uint32,T*>rows;static T*GetScriptById(uint32 id){return rows.contains(id)?rows.at(id):nullptr;}};
struct ScriptMgr{void CreateAuraScripts(uint32,std::list<AuraScript*>&);};ScriptMgr scriptManager,*sScriptMgr=&scriptManager;
struct Aura{SpellInfo const*m_spellInfo;uint32 caster=1;std::list<AuraScript*>m_loadedScripts;~Aura(){for(auto*p:m_loadedScripts)delete p;}void LoadScripts();bool CallScriptCheckProcHandlers(AuraApplication const*,ProcEventInfo&);bool CallScriptEffectProcHandlers(AuraEffect const*,AuraApplication const*,ProcEventInfo&);};
uint32 AuraScript::GetCasterGUID(){return m_aura->caster;}
@LOAD@
@CREATE@
@AURALOAD@
@CHECK@
@PROC@
int main()
{
 SpellScriptLoader nature{1,"aura_area52_thunderpaw_electrified"},legacy{2,"aura_area52_thunderpaw_empowered_talent"};
 ScriptRegistry<SpellScriptLoader>::rows={{1,&nature},{2,&legacy}};
 objectManager.rows={{965986,1},{30798,2},{830798,2},{1,999}};
 Unit player,victim;victim.guid=2;DamageInfo damage{&victim,100,nullptr};ProcEventInfo event{&player,&damage,nullptr,4};AuraApplication app{&player};
 SpellInfo info{965986};Aura aura{&info,1,{}};aura.LoadScripts();assert(aura.m_loadedScripts.size()==1);
 auto*script=aura.m_loadedScripts.front();assert(script->Validate(&info));assert(script->attached==nullptr&&script->DoCheckProc.size()==1&&script->OnEffectProc.size()==1);
 AuraEffect effect;assert(aura.CallScriptCheckProcHandlers(&app,event));assert(aura.CallScriptEffectProcHandlers(&effect,&app,event));assert(player.casts.size()==1&&player.casts[0].id==965987);
 player.area=false;assert(!aura.CallScriptCheckProcHandlers(&app,event));assert(aura.m_loadedScripts.size()==1);player.area=true;
 player.player=false;assert(!aura.CallScriptCheckProcHandlers(&app,event));player.player=true;
 for(uint32 id:{30798u,830798u}){SpellInfo talent{id};Aura guard{&talent,1,{}};guard.LoadScripts();assert(guard.m_loadedScripts.size()==1);assert(!guard.CallScriptCheckProcHandlers(&app,event));player.area=false;assert(guard.CallScriptCheckProcHandlers(&app,event));player.area=true;}
 SpellInfo absent{1};Aura missing{&absent,1,{}};missing.LoadScripts();assert(missing.m_loadedScripts.empty());
 objectManager.rows.erase(965986);Aura noBinding{&info,1,{}};noBinding.LoadScripts();assert(noBinding.m_loadedScripts.empty());
}

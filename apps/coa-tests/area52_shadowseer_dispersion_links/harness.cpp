namespace Area52MysticRealm{bool UsesFreePickEngine(){return true;}}
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using int32=std::int32_t;using uint32=std::uint32_t;
constexpr int SPELL_LINK_AURA=1000000,IMMUNITY_ID=0,AURA_REMOVE_BY_DEATH=4;
struct Aura{int stack=1;int GetStackAmount()const{return stack;}void ModStackAmount(int delta){stack+=delta;}};
struct Unit{int guid=7,adds=0,casts=0,removes=0;std::map<std::pair<int,int>,Aura>auras;void ApplySpellImmune(int,int,int,bool){}void AddAura(int id,Unit*target){++adds;target->auras[{id,guid}]={};}void RemoveAurasDueToSpell(int id){for(auto i=auras.begin();i!=auras.end();)if(i->first.first==id)i=auras.erase(i);else ++i;}void CastSpell(Unit*,int,bool,void*,void*,int){++casts;}void RemoveAura(int id,int owner,int,int){removes+=int(auras.erase({id,owner}));}Aura*GetAura(int id,int owner){auto i=auras.find({id,owner});return i==auras.end()?nullptr:&i->second;}};
struct Manager{std::vector<int32>links{60069,63230};std::vector<int32>const*GetSpellLinked(int id)const{return id==47585+SPELL_LINK_AURA?&links:nullptr;}}manager,*sSpellMgr=&manager;
struct Parent{int stack=1;int GetId()const{return 47585;}int GetCasterGUID()const{return 7;}int GetStackAmount()const{return stack;}void Update(Unit*target,Unit*caster,bool apply,bool onReapply,int removeMode){
@NATIVE@
}};
int main(){for(int mode=0;mode<7;++mode){Unit owner,target;target.auras[{60069,99}]={};target.auras[{63230,99}]={};Parent parent;parent.Update(&target,&owner,true,false,mode);assert(owner.adds==2&&target.auras.size()==4&&!target.casts);parent.stack=3;parent.Update(&target,&owner,true,true,mode);assert(owner.adds==2&&target.GetAura(60069,7)->stack==3&&target.GetAura(63230,7)->stack==3);parent.Update(&target,&owner,false,true,mode);assert(target.auras.size()==4);parent.Update(&target,&owner,false,false,mode);assert(target.auras.size()==2&&target.removes==2&&!target.casts);assert(target.GetAura(60069,99)&&target.GetAura(63230,99));parent.Update(&target,&owner,false,false,mode);assert(target.removes==2);}Unit target;Parent parent;parent.Update(&target,nullptr,true,false,0);assert(target.auras.empty());parent.Update(&target,nullptr,true,true,0);assert(target.auras.empty());parent.Update(&target,nullptr,false,false,0);assert(target.auras.empty());}

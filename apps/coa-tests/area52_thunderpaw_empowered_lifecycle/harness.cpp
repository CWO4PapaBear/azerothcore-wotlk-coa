#include <cassert>
#include <initializer_list>
#include <set>
#include <string>
#include <utility>
using uint32=unsigned;using AuraRemoveMode=int;constexpr unsigned UNITHOOK_ON_AURA_REMOVE=1;
struct Unit;using Player=Unit;
struct Aura{unsigned id=30798,caster=1;unsigned GetCasterGUID()const{return caster;}unsigned GetId()const{return id;}};
struct AuraApplication{Aura*aura;Aura*GetBase()const{return aura;}};
struct Unit
{
    bool area=true,player=true;std::set<std::pair<unsigned,unsigned>>auras{{965986,1},{965986,2},{900000,1}};
    Unit*ToPlayer(){return player?this:nullptr;}unsigned GetGUID()const{return 1;}
    void RemoveAurasDueToSpell(unsigned id,unsigned caster){auras.erase({id,caster});}
};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
struct UnitScript{UnitScript(char const*name,bool active,std::initializer_list<unsigned>hooks){assert(std::string(name)=="area52_thunderpaw_talent_lifecycle"&&active&&hooks.size()==1&&*hooks.begin()==1);}virtual~UnitScript()=default;virtual void OnAuraRemove(Unit*,AuraApplication*,AuraRemoveMode){}};
@NATIVE@
int main()
{
    TalentLifecycle hook;
    for(unsigned id:{30798u,830798u})for(int mode:{0,1,2})
    {
        Unit owner;Aura aura{id,1};AuraApplication app{&aura};hook.OnAuraRemove(&owner,&app,mode);
        assert(!owner.auras.contains({965986,1})&&owner.auras.contains({965986,2})&&owner.auras.contains({900000,1}));
    }
    for(unsigned control=0;control<4;++control)
    {
        Unit owner;Aura aura;AuraApplication app{&aura};
        if (control==0)owner.area=false;
        if (control==1)owner.player=false;
        if (control==2)aura.caster=2;
        if (control==3)aura.id=999;
        hook.OnAuraRemove(&owner,&app,0);assert(owner.auras.size()==3);
    }
    Unit owner;Aura aura;AuraApplication app{&aura};hook.OnAuraRemove(nullptr,&app,0);hook.OnAuraRemove(&owner,nullptr,0);assert(owner.auras.size()==3);
}

#include <cassert>
#include <string>
struct Unit{bool area=true,player=true;Unit*ToPlayer(){return player?this:nullptr;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
struct ProcEventInfo{};struct Hook{std::string name;};struct Hooks{std::string value;void operator+=(Hook hook){value=hook.name;}};
struct AuraScript{Unit*target=nullptr;Hooks DoCheckProc;Unit*GetTarget(){return target;}virtual~AuraScript()=default;virtual void Register(){}};
#define PrepareAuraScript(name) public:
#define AuraCheckProcFn(name) Hook{#name}
@NATIVE@
int main()
{
    aura_area52_thunderpaw_empowered_talent script;Unit owner;script.target=&owner;ProcEventInfo event;
    script.Register();assert(script.DoCheckProc.value=="aura_area52_thunderpaw_empowered_talent::Check");
    assert(!script.Check(event));owner.area=false;assert(script.Check(event));owner.area=true;owner.player=false;assert(script.Check(event));
}

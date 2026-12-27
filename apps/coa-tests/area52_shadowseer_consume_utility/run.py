from pathlib import Path
import os,json,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
s=(R/'src/server/coa/Area52Shadowseer.inc').read_text();a=s.index('class area52_shadowseer_pet_utility');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
native=s[a:b]+';';r=json.loads((T/'dependency-records.json').read_text());ids=[int(i) for i,v in r.items() if v['name']=='Consume Shadows' and v['fields'][95]==8];assert len(ids)==9
assert 'new area52_shadowseer_pet_utility();' in (R/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
f=r['54501']['fields'];assert f[71]==65 and f[95]==17 and f[80]+1==40 and f[86]==1 and f[92]==10 and f[40]==32
code=r"""
#include <cassert>
#include <initializer_list>
using uint32=unsigned;using AuraRemoveMode=int;constexpr int UNITHOOK_ON_AURA_APPLY=1,UNITHOOK_ON_AURA_REMOVE=2;
struct Unit{bool pet=true,player=false,area=true;unsigned entry=1860,guid=7,casts=0,removed=0;Unit*owner=nullptr;bool IsPet(){return pet;}unsigned GetEntry(){return entry;}Unit*GetOwner(){return owner;}Unit*ToPlayer(){return player?this:nullptr;}unsigned GetGUID(){return guid;}void CastSpell(Unit*u,unsigned id,bool t){assert(u==this&&id==54501&&t);++casts;}void RemoveAurasDueToSpell(unsigned id,unsigned caster){assert(id==54501&&caster==guid);++removed;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->player&&u->area;}}
struct Aura{unsigned id=0,caster=7;unsigned GetCasterGUID()const{return caster;}unsigned GetId()const{return id;}};struct AuraApplication{Aura*a;Aura*GetBase(){return a;}};
struct UnitScript{UnitScript(char const*,bool,std::initializer_list<int>){}virtual void OnAuraApply(Unit*,Aura*){}virtual void OnAuraRemove(Unit*,AuraApplication*,int){}};
struct Manager{unsigned rank=0;unsigned GetFirstSpellInChain(unsigned){return rank;}}manager;auto*sSpellMgr=&manager;
@NATIVE@
int main(){for(unsigned id:{@IDS@}){Unit owner;owner.player=true;Unit pet;pet.owner=&owner;Aura a{id};AuraApplication app{&a};area52_shadowseer_pet_utility h;manager.rank=17767;h.OnAuraApply(&pet,&a);h.OnAuraRemove(&pet,&app,0);assert(pet.casts==unsigned(id!=17767)&&pet.removed==unsigned(id!=17767));if(id==17767)continue;auto count=pet.casts;a.caster=99;h.OnAuraApply(&pet,&a);assert(pet.casts==count);a.caster=7;owner.area=false;h.OnAuraApply(&pet,&a);assert(pet.casts==count);owner.area=true;pet.pet=false;h.OnAuraApply(&pet,&a);assert(pet.casts==count);pet.pet=true;pet.entry=417;h.OnAuraApply(&pet,&a);assert(pet.casts==count);pet.entry=1860;pet.owner=nullptr;h.OnAuraApply(&pet,&a);assert(pet.casts==count);pet.owner=&owner;manager.rank=1;h.OnAuraApply(&pet,&a);assert(pet.casts==count);h.OnAuraApply(nullptr,&a);h.OnAuraApply(&pet,nullptr);h.OnAuraRemove(&pet,nullptr,0);}}
""".replace('@NATIVE@',native).replace('@IDS@',','.join(map(str,ids)))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS whole scoped ConsumeShadows UnitScript9ranks, helper54501 area40stealthdetect actualdata, ownVoidwalker/AFPowner/foreign/missing/wrongrank controls, selfcast and exactowncaster cleanup. Root17767 remains nativeSQLlinked; rankmap/backend aura/cast transport adapted; native binding/rank/area gate separate.')

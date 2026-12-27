from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/coa/AscensionHeroDruid.cpp').read_text();a=s.index('class aura_hero_druid_vengeful_soul');a=s.index('    void AfterRemove(',a);b=s.index('    void Register()',a);native=s[a:b]
code=r"""#include <cassert>
using int32=int;using AuraEffectHandleModes=int;struct AuraEffect{};
constexpr int AURA_REMOVE_BY_EXPIRE=1,POWER_MANA=0,VengefulSoulRestore=816914;
template<class T>auto CalculatePct(T value,int pct){return value*pct/100;}
struct Unit{bool area=true;int max=1000,power=0,gained=0,calls=0;Unit*ToPlayer(){return this;}int GetMaxPower(int){return max;}int GetPower(int){return power;}void EnergizeBySpell(Unit*p,int id,int amount,int type){assert(p==this&&id==816914&&type==0);++calls;gained+=amount;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u->area;}}
struct Application{int mode=1;int GetRemoveMode(){return mode;}};
struct Script{Unit*unit;Application app;Unit*GetTarget(){return unit;}Application*GetTargetApplication(){return &app;}@NATIVE@};
int main(){for(bool area:{false,true})for(int mode=0;mode<5;++mode)for(int power:{0,1,500,999,1000,1100}){Unit u;u.area=area;u.power=power;Script s{&u,{mode}};s.AfterRemove(nullptr,1);int expected=mode==1&&power<1000?(1000-power)*(area?10:5)/100:0;assert(u.gained==expected);assert(u.calls==(mode==1&&power<1000?1:0));}}
""".replace('@NATIVE@',native).replace('#include <cassert>','#include <cassert>\n#include <initializer_list>')
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Vengeful Soul expiry handler:10%missing mana Area52/5%elsewhere, naturalexpiry only, full/overfullmana and truncation controls. Proc admission and damagebonus aura separate gates.')

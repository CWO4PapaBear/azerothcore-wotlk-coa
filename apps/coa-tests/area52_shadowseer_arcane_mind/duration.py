from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();fn=extract(source,'int32 Unit::CalcSpellDuration(')
 code=r'''
#include <algorithm>
#include <cassert>
#include <limits>
#include <map>
#include <set>
#include <vector>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using ObjectGuid=unsigned;
struct SpellInfo{unsigned Id=86401;int duration=4000,max=4000;int GetDuration()const{return duration;}int GetMaxDuration()const{return max;}};
struct Aura{unsigned GetId()const{return 0;}unsigned GetCasterGUID()const{return 1;}int GetDuration()const{return 4000;}};struct App{Aura aura;Aura const*GetBase(){return &aura;}};
struct Unit;using Player=Unit;namespace AscensionFreePick{bool Applies(Unit*);}
struct Unit{bool area=true,player=true,replacement=false;unsigned combo=0;std::set<unsigned>auras;std::map<unsigned,App*>applied;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetComboPoints(){return combo;}bool IsPlayer(){return player;}bool IsAlive(){return true;}unsigned GetGUID(){return 1;}std::vector<unsigned>GetSoulHarvestTargets(){return {};}auto const&GetAppliedAuras(){return applied;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(replacement&&id==900001&&root==86401);}Unit*GetCharmerOrOwner(){return nullptr;}Aura const*GetAura(unsigned){return nullptr;}bool HasAura(unsigned id){return auras.contains(id);}int CalcSpellDuration(SpellInfo const*);};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}namespace ObjectAccessor{Unit*GetUnit(Unit&,ObjectGuid){return nullptr;}}
@FN@
int main(){Unit p;for(auto [rank,bonus]:{std::pair<unsigned,int>{11232,660},{12500,1330},{12501,2000}}){p.auras={rank};for(unsigned id:{86397u,86401u,1436397u,1436401u}){SpellInfo info{id};assert(p.CalcSpellDuration(&info)==4000+bonus);info.duration=info.max=-1;assert(p.CalcSpellDuration(&info)==-1);}SpellInfo replacement{900001};p.replacement=true;assert(p.CalcSpellDuration(&replacement)==4000+bonus);p.replacement=false;assert(p.CalcSpellDuration(&replacement)==4000);p.area=false;SpellInfo timer;assert(p.CalcSpellDuration(&timer)==4000);p.area=true;}
SpellInfo timer;p.auras={11232,12500,12501};assert(p.CalcSpellDuration(&timer)==6000);p.auras.clear();assert(p.CalcSpellDuration(&timer)==4000);p.auras={11232};assert(p.CalcSpellDuration(&timer)==4660);timer.duration=timer.max=std::numeric_limits<int>::max()-1;assert(p.CalcSpellDuration(&timer)==std::numeric_limits<int>::max());
SpellInfo unrelated{1,1000,6000};p.combo=3;assert(p.CalcSpellDuration(&unrelated)==4000);
}
'''.replace('@FN@',fn)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS full native CalcSpellDuration all3 ArcaneMind ranks660/1330/2000ms, both AlterTime parent/helper variants and authorizedreplacement, nonstack highest, removal/lowerrestore, othermode, permanent, overflow and unrelated combo duration. Existing AlterTime snapshot/return mechanics separate.')
if __name__=='__main__':main()

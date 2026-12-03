from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 text=(ROOT/'src/server/coa/Area52FollowupProcs.inc').read_text()
 facts=extract(text,'Area52FollowupProcs::Event Facts(')
 code=r'''
#include "Area52FollowupProcRules.h"
#include <cassert>
#include <map>
#include <vector>
using uint32=unsigned;
constexpr unsigned PROC_FLAG_DONE_PERIODIC=1,PROC_HIT_CRITICAL=2;
struct SpellInfo {unsigned Id;SpellInfo const* root=nullptr;SpellInfo const* GetFirstRankSpell() const{return root?root:this;}};
struct Aura {unsigned stacks=3;unsigned GetStackAmount(){return stacks;}};
struct Player {bool freepick=true;std::vector<unsigned> origins;Aura haste;Player* ToPlayer(){return this;}bool HasAura(unsigned){return false;}Aura* GetAura(unsigned){return &haste;}std::vector<unsigned> GetSpellInteractionOrigins(unsigned){return origins;}};
namespace AscensionFreePick {bool Applies(Player* p){return p&&p->freepick;}}
struct Manager {std::map<unsigned,SpellInfo> spells;SpellInfo const* GetSpellInfo(unsigned id){auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}} manager;
auto sSpellMgr=&manager;
struct Damage {unsigned GetDamage(){return 1;}};
struct ProcEventInfo {Player* actor=nullptr;SpellInfo const* info=nullptr;unsigned type=0;Player* GetActor(){return actor;}Player* GetActionTarget(){return nullptr;}unsigned GetTypeMask(){return type;}Damage* GetDamageInfo(){return nullptr;}void* GetHealInfo(){return nullptr;}unsigned GetHitMask(){return 0;}SpellInfo const* GetSpellInfo(){return info;}};
struct Script {Player* target;unsigned id;Player* GetTarget(){return target;}unsigned GetId(){return id;}
@FACTS@
};
int main(){
 Player owner,other;SpellInfo replacement{900001},moonfire{8921},slow{31589},higher{8922,&moonfire};
 manager.spells[8921]=moonfire;manager.spells[31589]=slow;manager.spells[8922]=higher;
 ProcEventInfo e;e.actor=&owner;e.info=&replacement;Script script{&owner,44400};
 assert(!Area52FollowupProcs::Trigger(script.id,script.Facts(e)));
 owner.origins={900001,900002,8922,8921};
 for(unsigned rank:{44400u,44402u,44403u}){script.id=rank;auto facts=script.Facts(e);assert(facts.Root==8921);assert(Area52FollowupProcs::Trigger(rank,facts)==(rank==44400?966120:rank==44402?966121:966122));}
 e.type=PROC_FLAG_DONE_PERIODIC;assert(!Area52FollowupProcs::Trigger(script.id,script.Facts(e)));e.type=0;
 e.actor=&other;assert(!Area52FollowupProcs::Trigger(script.id,script.Facts(e)));e.actor=&owner;
 owner.freepick=false;assert(!Area52FollowupProcs::Trigger(script.id,script.Facts(e)));owner.freepick=true;
 owner.origins={31589};owner.haste.stacks=2;assert(!Area52FollowupProcs::Trigger(script.id,script.Facts(e)));
 owner.haste.stacks=3;assert(Area52FollowupProcs::Trigger(script.id,script.Facts(e))==844405);
 script.id=44402;assert(!Area52FollowupProcs::Trigger(script.id,script.Facts(e)));
 script.id=16288;owner.origins={8921};assert(script.Facts(e).Root==900001);
 e.info=&moonfire;script.id=44403;assert(script.Facts(e).Root==8921);
 e.info=nullptr;assert(script.Facts(e).Root==0);
}
'''.replace('@FACTS@',facts)
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20','-I'+str(ROOT/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS extracted production Netherwind Facts plus native Trigger: three ranks, inherited rank root, ineligible actor/periodic/mode, capstone stack boundary, null inputs, other talent isolation. Origin resolver itself mocked; reuse separate ownership/recursive resolver evidence.')
if __name__=='__main__':main()

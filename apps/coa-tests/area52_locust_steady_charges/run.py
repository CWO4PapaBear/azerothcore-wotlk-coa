from pathlib import Path
import json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];T=Path(__file__).parent
def function(text,name):
 start=text.index(name);i=text.index('{',start)+1;depth=1
 while depth:depth+=(text[i]=='{')-(text[i]=='}');i+=1
 return text[start:i]
prepare=function((ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text(),'void Aura::PrepareProcToTrigger(').replace('void Aura::','void ')
apply=function((ROOT/'src/server/game/Entities/Player/Player.cpp').read_text(),'void Player::ApplyModToSpell(').replace('void Player::','void ')
raw=json.loads((ROOT/'apps/coa-tests/area52_locust_data/records.json').read_text())['53220'];assert raw['ProcCharges']==2
stub=r'''
#include <cassert>
#include <set>
#define ASSERT assert
using TimePoint=int;
enum{SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=64};
struct SpellInfo{bool free=false;bool HasAttribute(int)const{return free;}};
struct ProcEventInfo{SpellInfo* info;SpellInfo const* GetSpellInfo(){return info;}};
struct Actor{Actor*ToPlayer(){return this;}};struct AuraApplication{};struct SpellProcEntry{};struct Manager{SpellProcEntry e;SpellProcEntry const* GetSpellProcEntryForActor(int,Actor*){return &e;}} manager;Manager* sSpellMgr=&manager;
struct Aura{Actor*GetCaster(){return nullptr;}unsigned m_procCharges=1;bool allow=true;unsigned updates=0;bool IsUsingCharges(){return true;}unsigned GetCharges(){return m_procCharges;}bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return allow;}void SetNeedClientUpdateForTargets(){++updates;}int GetId(){return 53220;}void AddProcCooldown(SpellProcEntry const*,TimePoint){}
'''
rest=r'''
struct Spell{std::set<Aura*> m_appliedMods;};struct SpellModifier{Aura* ownerAura;};struct Player{
'''
tests=r'''
int main(){Aura a;Spell s;Player p;SpellModifier damage{&a},cost{&a},armor{&a};p.ApplyModToSpell(&damage,&s);p.ApplyModToSpell(&cost,&s);p.ApplyModToSpell(&armor,&s);assert(s.m_appliedMods.size()==1);SpellInfo info;ProcEventInfo e{&info};a.PrepareProcToTrigger(nullptr,e,0);assert(a.GetCharges()==0&&a.updates==1);Spell next;p.ApplyModToSpell(&damage,&next);assert(next.m_appliedMods.empty());Aura before;before.m_procCharges=2;before.PrepareProcToTrigger(nullptr,e,0);assert(before.GetCharges()==1);Aura declined;declined.allow=false;declined.PrepareProcToTrigger(nullptr,e,0);assert(declined.GetCharges()==1);Aura free;info.free=true;free.PrepareProcToTrigger(nullptr,e,0);assert(free.GetCharges()==1);}
'''
with tempfile.TemporaryDirectory() as root:
 p=Path(root);(p/'test.cpp').write_text(stub+prepare+'};'+rest+apply+'};'+tests)
 subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS native modifier registration deduplicates all three effects; native proc preparation consumes one charge, leaving baseline two-charge helper usable again. One-charge candidate exhausts after one eligible event, excludes new modifier registration and preserves non-consuming/declined events. Full hit dispatch and aura removal are separately traced, not simulated here.')

from pathlib import Path
import os,re,subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);source=(root/'src/server/coa/AscensionBulwark.cpp').read_text();a=source.index('class aura_area52_combat_readiness');source=source[a:source.index('void AddAscensionBulwarkScripts',a)]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
methods='\n'.join(block(source,key).replace(' override','') for key in ['bool Load()','bool Check(','void Remove('])
header=(root/'src/server/game/Spells/SpellMgr.h').read_text()
constants='\n'.join('constexpr unsigned '+name+'='+re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',header)[1]+';' for name in ['PROC_HIT_NORMAL','PROC_HIT_CRITICAL','PROC_HIT_BLOCK','PROC_HIT_ABSORB'])
sql=(scope/'support-scope/sql-cloud-heart-closure/scripts.tsv').read_text().splitlines()
assert all(f'{id}\taura_area52_combat_readiness' in sql for id in [86378,886378])
code=r"""#include <cassert>
#include <cstdint>
#include <functional>
#include <map>
#include <set>
#include <vector>
using AuraEffectHandleModes=int;
@CONSTANTS@
struct AuraEffect{};struct DamageInfo{};struct Unit{bool area=true;std::set<unsigned>active;std::function<void(unsigned)>onRemove;std::vector<unsigned>removed;void RemoveAurasDueToSpell(unsigned id){if(!active.erase(id))return;removed.push_back(id);if(onRemove)onRemove(id);}};
bool Applies(Unit*u){return u&&u->area;}
struct ProcEventInfo{Unit*target;Unit*actor;DamageInfo*damage;unsigned mask;Unit*GetActionTarget()const{return target;}Unit*GetActor()const{return actor;}DamageInfo*GetDamageInfo()const{return damage;}unsigned GetHitMask()const{return mask;}};
struct Script{Unit*owner;unsigned id;Unit*GetUnitOwner()const{return owner;}Unit*GetTarget()const{return owner;}unsigned GetId()const{return id;}@METHODS@};
int main(){Unit target,attacker,other;DamageInfo damage;Script root{&target,86378},timer{&target,886378};assert(root.Load());target.area=false;assert(!root.Load());target.area=true;unsigned allowed=PROC_HIT_NORMAL|PROC_HIT_CRITICAL|PROC_HIT_BLOCK|PROC_HIT_ABSORB;std::vector<unsigned> masks{0,allowed,0xffffffff};for(unsigned bit=0;bit<24;++bit)masks.push_back(1u<<bit);for(unsigned mask:masks){ProcEventInfo event{&target,&attacker,&damage,mask};assert(root.Check(event)==bool(mask&allowed));event.target=&other;assert(!root.Check(event));event.target=&target;event.actor=&target;assert(!root.Check(event));event.actor=&attacker;event.damage=nullptr;assert(!root.Check(event));}for(unsigned removed:{86378u,886378u}){target.active={86378,86379,886378,123};target.removed.clear();target.onRemove=[&](unsigned id){if(id==86378)root.Remove(nullptr,0);else if(id==886378)timer.Remove(nullptr,0);};target.RemoveAurasDueToSpell(removed);assert(target.active==std::set<unsigned>{123});assert(target.removed.size()==3);target.RemoveAurasDueToSpell(removed);assert(target.removed.size()==3);}}
""".replace('@METHODS@',methods).replace('@CONSTANTS@',constants)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual CombatReadiness Load/Check/Remove with current SQLbindings for root/timer: validnormal/crit/block/absorb events, wrongtarget/self/nodamageinfo rejection, realmloadgate, recursive root/timercleanup retains unrelatedaura and isidempotent. Native aura-duration ticking, data-driven stack/proc dispatch and modifier values separate gates.')

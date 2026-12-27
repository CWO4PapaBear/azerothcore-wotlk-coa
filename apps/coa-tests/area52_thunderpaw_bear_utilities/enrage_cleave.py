from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/Area52CarnageAbilities.inc').read_text();native=block(s,'class Area52EnrageMaulCleave')+';'
h=(root/'src/server/game/Spells/Spell.h').read_text();assert 'bool checkIfValid = true' in h and 'AddUnitTarget(target, effectMask, checkIfValid, implicit)' in h
code=r'''
#include <algorithm>
#include <cassert>
#include <initializer_list>
#include <list>
#include <set>
#include <map>
#include <vector>
using uint32=unsigned;using ObjectGuid=unsigned;constexpr unsigned ALLSPELLHOOK_ON_BEFORE_EFFECTS=0;
struct Unit{unsigned guid=0;float distance=0;bool area=true,player=true,enrage=true,alive=true,hostile=true,melee=true,los=true;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetGUID(){return guid;}bool HasAura(unsigned id,unsigned caster){return id==5229&&caster==guid&&enrage;}float GetVisibilityRange(){return 90;}float GetDistance(Unit*u){return u->distance;}bool IsAlive(){return alive;}bool IsValidAttackTarget(Unit*u){return u->hostile;}bool IsWithinMeleeRange(Unit*u){return u->melee;}bool IsWithinLOSInMap(Unit*u){return u->los;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
struct SpellInfo{unsigned Id=6807;};struct TargetInfo{unsigned targetGUID;};
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id==6807||id==48480?6807:id;}}manager;auto*sSpellMgr=&manager;
struct Spell{struct Targets{Unit*primary;Unit*GetUnitTarget(){return primary;}}m_targets;std::list<TargetInfo>targets{};unsigned marker=0,adds=0;unsigned GetScriptValue(unsigned key){assert(key==5229);return marker;}void SetScriptValue(unsigned key,unsigned n){assert(key==5229);marker=n;}auto*GetUniqueTargetInfo(){return &targets;}void AddUnitTargetForScript(Unit*u,unsigned mask){assert(mask==1);++adds;targets.push_back({u->guid});}};
struct AllSpellScript{AllSpellScript(char const*,std::initializer_list<unsigned>){}virtual~AllSpellScript()=default;virtual void OnSpellBeforeEffects(Spell*,Unit*,SpellInfo const*){}};
inline std::vector<Unit*>discovered;
namespace Acore{struct AnyUnfriendlyUnitInObjectRangeCheck{AnyUnfriendlyUnitInObjectRangeCheck(Unit*,Unit*,float){}};template<class T>struct UnitListSearcher{std::list<Unit*>&out;UnitListSearcher(Unit*,std::list<Unit*>&o,T&):out(o){}};}
namespace Cell{template<class T>void VisitObjects(Unit*,T&searcher,float){for(Unit*u:discovered)searcher.out.push_back(u);}}
@NATIVE@
int main(){Area52EnrageMaulCleave script;Unit caster,primary,a,b,c,dead,friendly,range,wall;caster.guid=1;primary.guid=2;unsigned id=3;for(Unit*u:{&a,&b,&c,&dead,&friendly,&range,&wall})u->guid=id++;a.distance=1;b.distance=2;c.distance=3;dead.distance=0;dead.alive=false;friendly.hostile=false;range.melee=false;wall.los=false;discovered={&c,&wall,&primary,&a,&dead,&friendly,&range,&b,&a};SpellInfo info;for(unsigned rank:{6807u,48480u}){info.Id=rank;Spell spell{{&primary},{{primary.guid}}};script.OnSpellBeforeEffects(&spell,&caster,&info);assert(spell.adds==2&&spell.targets.size()==3);auto it=spell.targets.begin();++it;assert(it++->targetGUID==a.guid&&it->targetGUID==b.guid);script.OnSpellBeforeEffects(&spell,&caster,&info);assert(spell.adds==2);}info.Id=6807;for(unsigned mode:{0u,1u,2u,3u}){caster.area=mode!=0;caster.player=mode!=1;caster.enrage=mode!=2;Spell spell{{mode==3?nullptr:&primary},{}};script.OnSpellBeforeEffects(&spell,&caster,&info);assert(!spell.adds);}caster.area=true;caster.player=true;caster.enrage=true;info.Id=99;Spell other{{&primary},{}};script.OnSpellBeforeEffects(&other,&caster,&info);assert(!other.adds);info.Id=6807;Spell existing{{&primary},{{primary.guid},{a.guid}}};script.OnSpellBeforeEffects(&existing,&caster,&info);assert(existing.adds==2&&existing.targets.size()==4);}
'''.replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Enrage Maul beforeeffects: two nearest distinct additional native-melee-valid targets, existingtargets/dedup/cap/once, bothrankends, alive/hostile/melee/LOS and mode/player/enrage/root/primary guards. Grid discovery and native AddUnitTargetForScript API recording are explicit boundaries; wrapper checked to request native validation, actual hit/immunity/damage/procs remain engine paths.')

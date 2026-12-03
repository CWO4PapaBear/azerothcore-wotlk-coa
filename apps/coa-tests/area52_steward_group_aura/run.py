from pathlib import Path
import subprocess,tempfile,json,struct
root=Path(__file__).resolve().parents[3];here=Path(__file__).parent
def method(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
fill=method((root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text(),'void UnitAura::FillTargetMap(')
s=(root/'src/server/game/Grids/Notifiers/GridNotifiers.h').read_text();a=s.index('    class AnyGroupedUnitInObjectRangeCheck');b=s.index('    class AnyUnitInObjectRangeCheck',a);predicate=s[a:b]
radii=json.loads((here/'timing-radius-records.json').read_text())['SpellRadius'];rows=json.loads((here/'group-aura-records.json').read_text());cases=[]
for x in rows:
 r=x['record'];assert r[71]==65
 radius=struct.unpack('<f',struct.pack('<I',radii[str(r[92])][1]))[0];assert radius in (50,100)
 cases.append(f'Check({x["spell"]},{radius}f);')
code=r'''
#include <cassert>
#include <cstdint>
#include <vector>
#include <map>
#include <cmath>
using uint8=std::uint8_t;
constexpr int MAX_SPELL_EFFECTS=3,SPELL_EFFECT_APPLY_AURA=6,SPELL_EFFECT_APPLY_AREA_AURA_PARTY=35,SPELL_EFFECT_APPLY_AREA_AURA_RAID=65,SPELL_EFFECT_APPLY_AREA_AURA_FRIEND=128,SPELL_EFFECT_APPLY_AREA_AURA_ENEMY=129,SPELL_EFFECT_APPLY_AREA_AURA_PET=119,SPELL_EFFECT_APPLY_AREA_AURA_OWNER=143,SPELL_EFFECT_ASCENSION_APPLY_AURA_TO_SUMMONS=999,AURA_STATE_BANISHED=1;
struct Unit;struct WorldObject{float x=0;bool IsWithinDistInMap(Unit const*,float)const;};
struct Unit:WorldObject{int raid=1,party=1,guid=1,ownerguid=0;bool alive=true,vehicle=false,hostile=false,banished=false,summon=false;Unit*owner=nullptr;std::vector<Unit*>m_Controlled;bool IsVehicle(){return vehicle;}bool IsInRaidWith(Unit*u)const{return u==this||(raid&&raid==u->raid);}bool IsInPartyWith(Unit*u)const{return u==this||(party&&party==u->party);}bool IsHostileTo(Unit*u)const{return u->hostile;}bool IsAlive(){return alive;}Unit*GetCharmerOrOwner(){return owner;}Unit*ToPlayer(){return this;}bool HasAuraState(int,void const*,Unit*){return banished;}bool IsSummon(){return summon;}int GetOwnerGUID(){return ownerguid;}int GetGUID(){return guid;}bool IsInMap(Unit*){return true;}};
bool WorldObject::IsWithinDistInMap(Unit const*u,float r)const{return std::abs(x-u->x)<=r;}
namespace AscensionFreePick{bool Applies(Unit*){return true;}}
using UnitList=std::vector<Unit*>;
namespace Acore{@PREDICATE@
struct AnyFriendlyUnitInObjectRangeCheck:AnyGroupedUnitInObjectRangeCheck{AnyFriendlyUnitInObjectRangeCheck(Unit*a,Unit*b,float r):AnyGroupedUnitInObjectRangeCheck(a,b,r,true){}};
using AnyAoETargetUnitInObjectRangeCheck=AnyFriendlyUnitInObjectRangeCheck;
template<class Check>struct UnitListSearcher{UnitList&list;Check&check;UnitListSearcher(Unit*,UnitList&l,Check&c):list(l),check(c){}void Visit(Unit*u){if(check(u))list.push_back(u);}};}
namespace Cell{std::vector<Unit*>units;template<class Search>void VisitObjects(Unit*,Search&s,float){for(auto*u:units)s.Visit(u);}}
struct Info{int Id=0;struct EffectData{int Effect=0;float radius=0;float CalcRadius(Unit*)const{return radius;}}Effects[3];};
struct UnitAura{Unit*owner;Info info;bool HasEffect(int i){return info.Effects[i].Effect!=0;}Info const*GetSpellInfo(){return &info;}Unit*GetUnitOwner(){return owner;}void FillTargetMap(std::map<Unit*,uint8>&,Unit*);};
@FILL@
void Check(int id,float radius){Unit owner,near,edge,outside,other,dead,vehicle,enemy;near.party=2;near.x=radius/2;edge.x=radius;outside.x=radius+.1f;other.raid=2;dead.alive=false;vehicle.vehicle=true;enemy.hostile=true;Cell::units={&near,&edge,&outside,&other,&dead,&vehicle,&enemy};UnitAura aura{&owner,{}};aura.info.Id=id;aura.info.Effects[0]={65,radius};std::map<Unit*,uint8>targets;aura.FillTargetMap(targets,&owner);assert(targets.size()==3&&targets[&owner]==1&&targets[&near]==1&&targets[&edge]==1);assert(!targets.count(&outside)&&!targets.count(&other)&&!targets.count(&dead)&&!targets.count(&vehicle)&&!targets.count(&enemy));aura.info.Effects[1]={65,radius};targets.clear();aura.FillTargetMap(targets,&owner);assert(targets.size()==3&&targets[&near]==3);owner.banished=true;targets.clear();aura.FillTargetMap(targets,&owner);assert(targets.empty());owner.banished=false;near.x=radius+1;targets.clear();aura.FillTargetMap(targets,&owner);assert(!targets.count(&near));near.x=0;targets.clear();aura.FillTargetMap(targets,&owner);assert(targets.count(&near));}
int main(){@CASES@}
'''.replace('@PREDICATE@',predicate).replace('@FILL@',fill).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native UnitAura FillTargetMap plus actual grouped range predicate for8ManaSpring RAID50yard helpers and3ArcaneEmpowerment RAID100yard helpers: owner/cross-subgroup/member boundary, outsiders/hostiles/dead/vehicle rejection, effectmask merge, banish suppression, exit/reentry target maps. Cell enumeration/group identity are adapters; application/removal lifecycle is shared separate proof.')

from pathlib import Path
import subprocess,tempfile,json,struct
root=Path(__file__).resolve().parents[3]
data=json.loads(Path(__file__).with_name('solar-records.json').read_text());r=data['parent']['record']
assert r[71:74]==[27,27,0] and r[86:92]==[28,28,0,0,0,0] and r[95:98]==[27,23,0] and r[117]==954569 and r[99]==1000
assert r[92:94]==[8,8] and struct.unpack('<f',struct.pack('<I',data['radius'][1]))[0]==5 and data['duration']==[32,6000,0,6000]
def block(path,marker):
 s=(root/path).read_text();a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
code=r'''
#include <cassert>
#include <cstdint>
#include <map>
#include <list>
#include <vector>
#include <optional>
using uint8=std::uint8_t;using uint32=std::uint32_t;template<class T>using Optional=std::optional<T>;
constexpr int MAX_SPELL_EFFECTS=3,TARGET_UNIT_DEST_AREA_ALLY=31,TARGET_DEST_DYNOBJ_ALLY=32,TARGET_DEST_DYNOBJ_NONE=28,SPELL_ATTR2_IGNORE_LINE_OF_SIGHT=1,SPELL_ATTR5_ALWAYS_AOE_LINE_OF_SIGHT=2,LINEOFSIGHT_ALL_CHECKS=0;
namespace VMAP{enum class ModelIgnoreFlags{Nothing};}
struct Target{int id=0;int GetTarget()const{return id;}};struct SpellEffectInfo{Target TargetA,TargetB;uint32 TriggerSpell=0;};struct SpellInfo{uint32 Id=954523;SpellEffectInfo Effects[3];bool HasAttribute(int)const{return false;}};
struct Creature;struct Unit{bool attack=true,los=true;float distance=0;Creature* creature=nullptr;Unit const* GetOwner()const{return nullptr;}bool IsPlayer()const{return true;}Creature* ToCreature(){return creature;}bool _IsValidAttackTarget(Unit* u,SpellInfo const*,void const*)const{return u!=this&&u->attack;}bool HasAura(int){return false;}float GetCollisionHeight(){return 2;}float GetCombatReach(){return 1;}};
struct Creature{bool totem=false,avoid=false;bool IsTotem(){return totem;}bool IsAvoidingAOE(){return avoid;}};
struct WorldObject{bool IsDynamicObject()const{return true;}bool IsWithinDistInMap(Unit* u,float r,bool,bool,bool)const{return u->distance<=r;}};
struct DynamicObject:WorldObject{Unit* caster;float radius=5;std::vector<Unit*> nearby;uint32 GetSpellId(){return 954523;}Unit* GetCaster(){return caster;}float GetRadius(){return radius;}bool IsWithinLOSInMap(Unit* u,VMAP::ModelIgnoreFlags,int,Optional<float>,Optional<float>){return u->los;}};
struct Manager{SpellInfo info;SpellInfo const* GetSpellInfo(uint32){return &info;}}manager;Manager* sSpellMgr=&manager;
namespace Acore{
@PREDICATE@;
struct AnyFriendlyUnitInObjectRangeCheck{AnyFriendlyUnitInObjectRangeCheck(DynamicObject*,Unit*,float){}bool operator()(Unit*){assert(false);return false;}};
struct AnyAttackableUnitExceptForOriginalCasterInObjectRangeCheck{AnyAttackableUnitExceptForOriginalCasterInObjectRangeCheck(DynamicObject*,Unit*,float){}bool operator()(Unit*){assert(false);return false;}};
template<class P>struct UnitListSearcher{std::list<Unit*>& out;P& predicate;UnitListSearcher(DynamicObject*,std::list<Unit*>& l,P& p):out(l),predicate(p){}};
}
namespace Cell{template<class P>void VisitObjects(DynamicObject* o,Acore::UnitListSearcher<P>& s,float){for(auto* u:o->nearby)if(s.predicate(u))s.out.push_back(u);}}
struct DynObjAura{using UnitList=std::list<Unit*>;DynamicObject* object;SpellInfo info;DynamicObject* GetDynobjOwner(){return object;}bool HasEffect(int i){return i<2;}SpellInfo const* GetSpellInfo(){return &info;}void FillTargetMap(std::map<Unit*,uint8>&,Unit*);};
@FILL@
int main(){Unit caster,enemy,ally,out,hidden,totem,avoid;ally.attack=false;out.distance=6;hidden.los=false;Creature tc,ac;tc.totem=true;ac.avoid=true;totem.creature=&tc;avoid.creature=&ac;DynamicObject object;object.caster=&caster;object.nearby={&caster,&enemy,&ally,&out,&hidden,&totem,&avoid};DynObjAura aura{&object,{}};aura.info.Effects[0].TargetA.id=28;aura.info.Effects[1].TargetA.id=28;aura.info.Effects[1].TriggerSpell=954569;std::map<Unit*,uint8> targets;aura.FillTargetMap(targets,&caster);assert(targets.size()==1&&targets[&enemy]==3);enemy.distance=6;targets.clear();aura.FillTargetMap(targets,&caster);assert(targets.empty());enemy.distance=5;targets.clear();aura.FillTargetMap(targets,&caster);assert(targets.size()==1&&targets[&enemy]==3);}
'''.replace('@PREDICATE@',block('src/server/game/Grids/Notifiers/GridNotifiers.h','class AnyAoETargetUnitInObjectRangeCheck')).replace('@FILL@',block('src/server/game/Spells/Auras/SpellAuras.cpp','void DynObjAura::FillTargetMap('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native SolarBeam DynObjAura target filling plus actual AoE predicate: hostile-only branch, both effectmasks, originalcaster/ally/totem/avoidAOE/range/LOS rejection, boundary reentry. World/grid distance/attackability APIs adapters; native aura map/remove and silence dispatch qualified separately.')

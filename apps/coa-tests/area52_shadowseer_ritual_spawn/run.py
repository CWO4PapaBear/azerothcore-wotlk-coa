
from pathlib import Path
import json,os,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
native=block((R/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectTransmitted(')
records=json.loads((T/'dependency-records.json').read_text());world={r[0]:r for r in json.loads((T/'ritual-world-current.json').read_text())['development']['rows']}
b=(T/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',b[20:20+n*z])}
cases=[]
for id,go in [(698,194108),(61993,194097),(59782,179944)]:
 r=records[str(id)]['fields'];assert r[71]==50 and r[110]==go
 cases.append('Run('+','.join(map(str,[id,go,world[go][1],durations.get(r[40],0)]))+');')
code=r"""
#include <algorithm>
#include <cassert>
#include <cstdint>
using uint32=unsigned;using int32=int;using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_HIT=1,DEFAULT_WORLD_OBJECT_SIZE=1,GO_STATE_READY=0,IN_MILLISECONDS=1000,UNIT_FIELD_CHANNEL_OBJECT=1,FISHING_BOBBER_READY_TIME=5;
constexpr int GAMEOBJECT_TYPE_FISHINGNODE=17,GAMEOBJECT_TYPE_SUMMONING_RITUAL=18,GAMEOBJECT_TYPE_DUEL_ARBITER=16,GAMEOBJECT_TYPE_FISHINGHOLE=25,GAMEOBJECT_TYPE_CHEST=3;
#define LOG_ERROR(...)
#define LOG_DEBUG(...)
float rand_norm(){return 0;}unsigned urand(int,int){return 0;}
namespace G3D{struct Vector3{static Vector3 unitZ(){return {};}};struct Quat{static Quat fromAxisAngleRotation(Vector3,float){return {};}};}
enum class HighGuid{GameObject};struct Unit;using Player=Unit;struct GameObject;
struct Map{GameObject*added=nullptr;template<HighGuid>unsigned GenerateLowGuid(){return 1;}void AddToMap(GameObject*p,bool){added=p;}};
bool createOk=true;
struct GameObject{unsigned id=0,owner=0,spell=0,uses=0,respawn=0;virtual~GameObject()=default;
 bool Create(unsigned,unsigned n,Map*,unsigned,float,float,float,float,G3D::Quat,int,int){id=n;return createOk;}void AddUniqueUse(Player*){++uses;}unsigned GetGUID(){return 42;}void SetRespawnTime(unsigned n){respawn=n;}void SetOwnerGUID(unsigned n){owner=n;}void SetSpellId(unsigned n){spell=n;}GameObject*GetLinkedTrap(){return nullptr;}};
struct StaticTransport:GameObject{};
struct GameObjectTemplate{unsigned type=18;};
struct ObjectMgr{bool present=true;GameObjectTemplate info;GameObjectTemplate const*GetGameObjectTemplate(unsigned){return present?&info:nullptr;}bool IsGameObjectStaticTransport(unsigned){return false;}}objects,*sObjectMgr=&objects;
struct Unit{Map map;bool player=true,canTeleport=false;unsigned owned=0;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}void RemoveGameObjectsByType(int,bool){}void SetGuidValue(int,unsigned){}void AddGameObject(GameObject*){++owned;}unsigned GetGUID(){return 123;}unsigned GetPhaseMask(){return 1;}float GetOrientation(){return 0;}Map*GetMap(){return &map;}float GetPositionX(){return 0;}float GetPositionY(){return 0;}float GetPositionZ(){return 0;}void GetClosePoint(float&x,float&y,float&z,int,float){x=1;y=2;z=3;}void SetCanTeleport(bool n){canTeleport=n;}};
struct Info{unsigned Id=0;int duration=0,Speed=0;struct E{unsigned MiscValue=0;bool HasRadius(){return false;}float CalcRadius(Unit*){return 0;}}Effects[1];float GetMinRange(bool){return 0;}float GetMaxRange(bool){return 0;}int GetDuration(){return duration;}};
struct Dest{void GetPosition(float&x,float&y,float&z){x=4;y=5;z=6;}};
struct Targets{bool HasDst(){return false;}};
struct Spell{int effectHandleMode=1;Info*m_spellInfo;Unit*m_caster,*m_originalCaster;Targets m_targets;Dest dest,*destTarget=&dest;unsigned logs=0;void ExecuteLogEffectSummonObject(int,GameObject*){++logs;}void EffectTransmitted(int);};
@NATIVE@
void Run(unsigned id,unsigned go,unsigned type,int duration){Info info;info.Id=id;info.duration=duration;info.Effects[0].MiscValue=go;objects.info.type=type;
 Unit caster;Spell spell;spell.m_spellInfo=&info;spell.m_caster=&caster;spell.m_originalCaster=&caster;
 spell.effectHandleMode=0;spell.EffectTransmitted(0);assert(!caster.map.added&&!spell.logs);spell.effectHandleMode=1;
 objects.present=false;spell.EffectTransmitted(0);assert(!caster.map.added&&!spell.logs);objects.present=true;
 createOk=false;spell.EffectTransmitted(0);assert(!caster.map.added&&!spell.logs);createOk=true;
 spell.EffectTransmitted(0);auto*p=caster.map.added;assert(p&&p->id==go&&p->owner==123&&p->spell==id&&p->respawn==unsigned(std::max(0,duration)/1000)&&spell.logs==1&&caster.canTeleport);
 assert(p->uses==unsigned(type==18)&&caster.owned==unsigned(type==18));delete p;
}
int main(){@CASES@}
""".replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native EffectTransmitted for actual698 ritual194108/61993 meetingstone194097/59782 temporaryritual179944: creation, sourceowner/spell/lifetime, ritual firstparticipant+channelownership and wrongphase/missingtemplate/createfailure. Object/map/geometry/packet allocation and later cleanup transport adapted; native Use/Update/request delivery separate passing suites.')

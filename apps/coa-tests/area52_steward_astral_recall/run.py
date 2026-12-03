from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Spells/Spell.cpp').read_text();a=s.index('case TARGET_DEST_HOME:');b=s.index('case TARGET_DEST_DB:',a);home=s[a:b]
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('void Spell::EffectTeleportUnits(');b=s.index('    // post effects for TARGET_DEST_DB',a);effect=s[a:b]+'}\n'
rows=json.loads(Path(__file__).with_name('rank-chains.json').read_text());r=next(x for x in rows if x['name']=='Astral Recall')['chain'][0]['data']['record'];assert r[0]==556 and r[71]==5 and 9 in (r[86],r[89])
code=r'''
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;using SpellEffIndex=int;
constexpr int TARGET_DEST_HOME=9,SPELL_EFFECT_HANDLE_HIT_TARGET=1,TELE_TO_GM_MODE=2,TELE_TO_SPELL=4,SPELLFAMILY_GENERIC=0;constexpr uint32 MAPID_INVALID=0xffffffff;
#define LOG_ERROR(...) ((void)0)
#define LOG_DEBUG(...) ((void)0)
struct SpellDestination{float x=0,y=0,z=0,o=0;uint32 map=0;SpellDestination()=default;SpellDestination(float X,float Y,float Z,float O,uint32 M):x(X),y(Y),z(Z),o(O),map(M){}uint32 GetMapId(){return map;}void GetPosition(float&X,float&Y,float&Z,float&O){X=x;Y=y;Z=z;O=o;}};
struct Map{bool IsDungeon(){return false;}};struct Vehicle{void TeleportVehicle(float,float,float,float){assert(false);}};
struct Unit{bool player=true,flight=false,immune=false;float m_homebindX=11,m_homebindY=22,m_homebindZ=33,orientation=1.5f;uint32 m_homebindMapId=1,map=0;int near=0,far=0,visible=0,flags=0;SpellDestination received;Map world;
 Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}bool IsInFlight(){return flight;}bool IsImmuneToForcedMovement(){return immune;}float GetOrientation(){return orientation;}uint32 GetMapId(){return map;}Map*GetMap(){return &world;}float GetExactDist(float,float,float){return 100;}Vehicle*GetVehicleKit(){return nullptr;}
 void TeleportTo(uint32 m,float x,float y,float z,float o,int f){++far;received={x,y,z,o,m};flags=f;}void NearTeleportTo(float x,float y,float z,float o,bool,bool,bool,bool){++near;received={x,y,z,o,map};}void UpdateObjectVisibility(bool){++visible;}};using Player=Unit;
struct Scripts{int ack=0;void AnticheatSetUnderACKmount(Unit*){++ack;}}scripts;auto*sScriptMgr=&scripts;
struct SpellInfo{int Id=556,SpellFamilyName=11;};struct Targets{bool dst=true;Unit*unit=nullptr;bool HasDst(){return dst;}Unit*GetUnitTarget(){return unit;}};
struct Spell{Unit*m_caster=nullptr,*unitTarget=nullptr;SpellInfo const*m_spellInfo;int effectHandleMode=1;SpellDestination*destTarget;Targets m_targets;void EffectTeleportUnits(int);SpellDestination Home(){SpellDestination dest;switch(TARGET_DEST_HOME){@HOME@}return dest;}};
@EFFECT@
int main(){Unit player;SpellInfo info;Spell s;s.m_caster=&player;s.unitTarget=&player;s.m_spellInfo=&info;s.m_targets.unit=&player;auto dest=s.Home();assert(dest.x==11&&dest.y==22&&dest.z==33&&dest.map==1&&dest.o==1.5f);s.destTarget=&dest;s.EffectTeleportUnits(0);assert(player.far==1&&player.flags==TELE_TO_SPELL&&player.received.map==1&&player.received.z==33);
 player.map=1;s.EffectTeleportUnits(0);assert(player.near==1&&player.visible==1);player.immune=true;s.EffectTeleportUnits(0);assert(player.near==2);Unit other;s.unitTarget=&other;other.immune=true;s.EffectTeleportUnits(0);assert(other.far==0);s.unitTarget=&player;player.flight=true;s.EffectTeleportUnits(0);player.flight=false;s.m_targets.dst=false;s.EffectTeleportUnits(0);s.m_targets.dst=true;s.effectHandleMode=0;s.EffectTeleportUnits(0);assert(player.near==2);s.effectHandleMode=1;s.unitTarget=nullptr;s.EffectTeleportUnits(0);
 s.unitTarget=&other;other.immune=false;other.player=false;s.EffectTeleportUnits(0);assert(other.far==0);s.unitTarget=&player;dest.map=MAPID_INVALID;dest.o=0;s.EffectTeleportUnits(0);assert(player.near==3&&player.received.o==1.5f&&player.received.map==1);
}
'''.replace('@HOME@',home).replace('@EFFECT@',effect)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS Astral Recall556 exact home-bind target branch and native teleport dispatch before unrelated engineering-device post-effects: current home map/position/orientation, same/different map, self forced-movement immunity, flight/null/mode/missing-destination and creature cross-map rejection. Teleport API is a recording adapter; map admission belongs to generic Player::TeleportTo.')

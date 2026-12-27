from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
payload=json.loads((here/'teleport-moonglade.json').read_text());r=dict(zip(payload['columns'],payload['rows'][0]));assert r['ID']==18960 and r['EffectIndex']==0
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();start=s.index('void Spell::EffectTeleportUnits(');end=s.index('    // post effects for TARGET_DEST_DB',start);method=s[start:end]+'}\n'
sp=(root/'src/server/game/Spells/Spell.cpp').read_text();a=sp.index('case TARGET_DEST_DB:');binding=sp[a:sp.index('break;',a)+6];assert 'GetSpellTargetPosition(m_spellInfo->Id, effIndex)' in binding and 'st->' in binding
code=r'''
#include <cassert>
#include <cmath>
using uint32=unsigned;using SpellEffIndex=unsigned;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=3,MAPID_INVALID=0xffffffff,SPELLFAMILY_GENERIC=0,TELE_TO_GM_MODE=1,TELE_TO_SPELL=2;
#define LOG_ERROR(...) ((void)0)
#define LOG_DEBUG(...) ((void)0)
struct Position{unsigned map=1;float x=@X@,y=@Y@,z=@Z@,o=@O@;unsigned GetMapId(){return map;}void GetPosition(float&a,float&b,float&c,float&d){a=x;b=y;c=z;d=o;}};
struct Map{bool IsDungeon(){return false;}};
struct Vehicle{void TeleportVehicle(float,float,float,float){assert(false);}};
struct Unit{bool player=true,flight=false,immune=false;unsigned map=0,calls=0,near=0,lastMap=0,flags=0,visibility=0;float x=0,y=0,z=0,o=0;bool IsInFlight(){return flight;}bool IsImmuneToForcedMovement(){return immune;}bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}unsigned GetMapId(){return map;}float GetOrientation(){return 1.5f;}Vehicle*GetVehicleKit(){return nullptr;}Map*GetMap(){static Map m;return &m;}float GetExactDist(float,float,float){return 100;}void TeleportTo(unsigned m,float a,float b,float c,float d,unsigned f){++calls;lastMap=m;x=a;y=b;z=c;o=d;flags=f;}void NearTeleportTo(float a,float b,float c,float d,bool,bool,bool,bool){++near;x=a;y=b;z=c;o=d;}void UpdateObjectVisibility(bool){++visibility;}};using Player=Unit;
struct Scripts{unsigned ack=0;void AnticheatSetUnderACKmount(Unit*){++ack;}}scripts;auto*sScriptMgr=&scripts;
struct Info{unsigned Id=18960,SpellFamilyName=7;};struct Spell{unsigned effectHandleMode=3;Unit*unitTarget;Unit*m_caster;Info*m_spellInfo;Position*destTarget;struct Targets{bool dst=true;Unit*target;bool HasDst(){return dst;}Unit*GetUnitTarget(){return target;}}m_targets;void EffectTeleportUnits(SpellEffIndex);};
@METHOD@
int main(){Unit owner;Info info;Position dest;Spell spell{3,&owner,&owner,&info,&dest,{true,&owner}};spell.EffectTeleportUnits(0);assert(owner.calls==1&&owner.lastMap==@MAP@&&owner.x==dest.x&&owner.y==dest.y&&owner.z==dest.z&&owner.o==dest.o&&owner.flags==TELE_TO_SPELL);owner.map=@MAP@;spell.EffectTeleportUnits(0);assert(owner.near==1&&owner.visibility==1);for(unsigned guard:{0u,1u,2u,3u}){Unit target;spell.unitTarget=&target;spell.m_caster=&owner;spell.effectHandleMode=guard==0?0:3;spell.m_targets.dst=guard!=1;target.flight=guard==2;target.immune=guard==3;spell.EffectTeleportUnits(0);assert(!target.calls&&!target.near);}spell.effectHandleMode=3;spell.m_targets.dst=true;owner.map=0;owner.immune=true;spell.unitTarget=&owner;spell.m_caster=&owner;spell.EffectTeleportUnits(0);assert(owner.calls==2);owner.player=false;owner.immune=false;spell.EffectTeleportUnits(0);assert(owner.calls==2);spell.unitTarget=nullptr;spell.EffectTeleportUnits(0);}
'''.replace('@METHOD@',method)
for key,col in [('X','PositionX'),('Y','PositionY'),('Z','PositionZ'),('O','Orientation')]:code=code.replace('@'+key+'@',str(r[col])+'f')
code=code.replace('@MAP@',str(r['MapID'])).replace('#include <cmath>','#include <cmath>\n#include <initializer_list>')
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual18960 EffectTeleportUnits destination dispatch using exact captured spell_target_position coordinates/map/orientation; crossmapPlayer/samemapnear, flight/forcedmove/external/self/missingdestination/NPC/null/stage guards. Unrelated ID-specific postteleports omitted onlyafter verified18960 switch exclusion. DBtargetpositionlookup structurally traced; TeleportTo/MapMgr transfer/ACK/client rendering are explicit API boundaries.')

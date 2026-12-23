
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
native=block((root/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectCharge(')
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ranks=next(row['all_ranks'] for row in queue if row['root']==100);speeds=[]
for spell in ranks:
 row=records[str(spell)]['fields'];assert row[71:74]==[96,30,64] and row[118]==7922;speeds.append(struct.unpack('<f',struct.pack('<I',row[47]))[0])
header=(root/'src/server/game/Movement/MotionMaster.h').read_text();match=re.search(r'SPEED_CHARGE\s*(?:=|\s)\s*([0-9.]+)f',header);assert match;speed=match[1]
code=r"""
#include <cassert>
#include <chrono>
#include <cstdint>
#include <initializer_list>
using uint32=uint32_t;using uint64=uint64_t;using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_LAUNCH_TARGET=1,EVENT_CHARGE=1003,SPELL_ATTR0_CANCELS_AUTO_ATTACK_COMBAT=1;constexpr float SPEED_CHARGE=@SPEED@f;
struct ObjectGuid{uint32 value=0;static ObjectGuid const Empty;bool operator==(ObjectGuid const&)const=default;};ObjectGuid const ObjectGuid::Empty{};
struct Position{float m_positionX=10,m_positionY=20,m_positionZ=30;};struct Path{int marker=19;};
struct Motion{int direct=0,path=0;float speed=0;ObjectGuid target;void MoveCharge(float x,float y,float z,float value,int event,void*,bool option,float direction,ObjectGuid guid){assert(x==10&&y==20&&z==30&&event==EVENT_CHARGE&&!option&&direction==0);++direct;speed=value;target=guid;}void MoveCharge(Path const&p,float value,ObjectGuid guid){assert(p.marker==19);++path;speed=value;target=guid;}};
struct Player;struct Unit{Player*player=nullptr;ObjectGuid selected{7},guid{7};bool valid=true;Motion motion;Player*ToPlayer(){return player;}float GetPositionZ(){return 5;}ObjectGuid GetTarget(){return selected;}ObjectGuid GetGUID(){return guid;}bool IsValidAttackTarget(Unit*){return valid;}float GetCombatReach(){return 2;}float GetRelativeAngle(Unit*){return .5f;}Position GetFirstCollisionPosition(float reach,float angle){assert(reach==2&&angle==.5f);return {};}Motion*GetMotionMaster(){return &motion;}};
struct Player:Unit{unsigned falls=0;Player(){player=this;}void SetFallInformation(uint64 when,float z){assert(when==17&&z==5);++falls;}};
namespace GameTime{auto GetGameTime(){return std::chrono::seconds(17);}}namespace G3D{bool fuzzyGt(float a,float b){return a>b;}}
struct Scripts{unsigned ack=0;void AnticheatSetUnderACKmount(Player*p){assert(p);++ack;}}scripts,*sScriptMgr=&scripts;
struct SpellInfo{float Speed=0;bool cancel=false,positive=false;bool HasAttribute(int attribute)const{assert(attribute==SPELL_ATTR0_CANCELS_AUTO_ATTACK_COMBAT);return cancel;}bool IsPositive()const{return positive;}};
struct Spell{int effectHandleMode=1;Unit*m_caster=nullptr,*unitTarget=nullptr;SpellInfo info;SpellInfo const*m_spellInfo=&info;Path*m_preGeneratedPath=nullptr;void EffectCharge(SpellEffIndex);};
@NATIVE@
int main(){
 for(float speed:{@SPEEDS@,0.f})for(bool path:{false,true})for(int state=0;state<5;++state){Player player;Unit target;Spell spell;spell.m_caster=&player;spell.unitTarget=&target;spell.info.Speed=speed;Path route;spell.m_preGeneratedPath=path?&route:nullptr;
  if(state==1){spell.info.cancel=true;}if(state==2){spell.info.positive=true;}if(state==3){player.selected={8};}if(state==4){player.valid=false;}
  unsigned before=scripts.ack;spell.EffectCharge(0);assert(player.falls==1&&scripts.ack==before+1);assert(player.motion.direct==int(!path)&&player.motion.path==int(path)&&player.motion.speed==(speed>0?speed:SPEED_CHARGE));assert(player.motion.target==ObjectGuid{uint32(state==0?7:0)});
 }
 Player player;Unit target;Spell missing;missing.m_caster=&player;missing.EffectCharge(0);assert(player.falls==0&&player.motion.direct==0);missing.unitTarget=&target;missing.effectHandleMode=2;missing.EffectCharge(0);assert(player.falls==0&&player.motion.direct==0);
 Unit creature;Spell npc;npc.m_caster=&creature;npc.unitTarget=&target;unsigned ack=scripts.ack;npc.EffectCharge(0);assert(creature.motion.direct==1&&creature.motion.target==ObjectGuid::Empty&&scripts.ack==ack);
}
""".replace('@NATIVE@',native).replace('@SPEED@',speed).replace('@SPEEDS@',','.join(repr(value)+'f' for value in speeds))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native EffectCharge acrossactualrank speeds/directcollisionpath/pregeneratedpath, fallinformation, hostile-targetattackGUID/positive/cancel/wrongtarget/invalidattack controls, missingtarget/wronghandle/NPC behavior. ActualCharge rankeffect96/energize30/roottrigger7922 wiring checked. Collision/pathfinder/MotionMaster transport and anticheat notifications adapted; no live movement. Sharedgapcooldown choice remains separate.')

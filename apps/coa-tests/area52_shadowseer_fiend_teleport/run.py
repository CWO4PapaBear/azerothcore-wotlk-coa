from pathlib import Path
import subprocess, tempfile, argparse
ROOT=Path(__file__).resolve().parent
DEFAULT=Path(__file__).resolve().parents[3]
def main():
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=DEFAULT);p.add_argument('--compiler',default='g++');a=p.parse_args()
 src=(a.source/'src/server/game/Spells/SpellEffects.cpp').read_text()
 start=src.index('void Spell::EffectTeleportUnits(');brace=src.index('{',start);depth=1;i=brace+1
 while depth:
  depth += (src[i]=='{')-(src[i]=='}');i+=1
 body=src[start:i]
 pre=r'''
#include <cassert>
#include <cmath>
#include <iostream>
using uint32=unsigned;using int32=int;using SpellEffIndex=int;
#define LOG_ERROR(...) ((void)0)
#define LOG_DEBUG(...) ((void)0)
constexpr unsigned MAPID_INVALID=0xffffffff, TELE_TO_GM_MODE=1, TELE_TO_SPELL=16;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=4,SPELLFAMILY_GENERIC=0,TEAM_ALLIANCE=0;
int irand(int,int){return 0;} int urand(int,int){return 1;}bool roll_chance_i(int){return false;}
struct Map{bool IsDungeon(){return false;}};
struct Vehicle{int calls=0;void TeleportVehicle(float,float,float,float){++calls;}};
struct Unit;using Player=Unit;
struct Unit{bool flight=false,immune=false,player=false;unsigned map=1;int near=0,far=0,visibility=0;float x=0,y=0,z=0,o=2;bool casterFlag=false;unsigned flags=0;Vehicle* vehicle=nullptr;
 bool IsInFlight(){return flight;}bool IsImmuneToForcedMovement(){return immune;}bool IsPlayer(){return player;}Player* ToPlayer(){return player?this:nullptr;}unsigned GetMapId(){return map;}float GetOrientation(){return o;}Map* GetMap(){static Map m;return &m;}float GetExactDist(float,float,float){return 1;}Vehicle* GetVehicleKit(){return vehicle;}
 void NearTeleportTo(float a,float b,float c,float d,bool e,bool f,bool g,bool h){assert(!f&&!g&&h);++near;x=a;y=b;z=c;o=d;casterFlag=e;}
 void TeleportTo(unsigned m,float a,float b,float c,float d,unsigned f){++far;map=m;x=a;y=b;z=c;o=d;flags=f;}
 void UpdateObjectVisibility(bool b){assert(b);++visibility;}int GetTeamId(){return 0;}void CastSpell(Unit*,int,bool){}
};
struct Dest{unsigned map=1;float x=11,y=12,z=13,o=3;unsigned GetMapId(){return map;}void GetPosition(float&a,float&b,float&c,float&d){a=x;b=y;c=z;d=o;}};
struct Targets{bool dst=true;Unit* target=nullptr;bool HasDst(){return dst;}Unit* GetUnitTarget(){return target;}};
struct Info{int Id=35779,SpellFamilyName=0;};struct Scripts{void AnticheatSetUnderACKmount(Player*){}} scripts;Scripts* sScriptMgr=&scripts;
struct Spell{int effectHandleMode=4;Unit* unitTarget;Unit* m_caster;Dest* destTarget;Targets m_targets;Info* m_spellInfo;void EffectTeleportUnits(SpellEffIndex);};
'''
 tests=r'''
int main(){int cases=0;
for(int scenario=0;scenario<13;++scenario){Unit caster,target;Dest d;Info info;Spell s{4,&target,&caster,&d,{},&info};s.m_targets.target=&target;
if(scenario==0)s.unitTarget=&caster;
if(scenario==1)s.m_targets.dst=false;
if(scenario==2)target.flight=true;
if(scenario==3)target.immune=true;
if(scenario==4){s.unitTarget=&caster;caster.immune=true;}
if(scenario==5){target.player=true;d.map=2;}
if(scenario==6)d.map=2;
if(scenario==7)s.effectHandleMode=0;
if(scenario==8)s.unitTarget=nullptr;
if(scenario==9){d.map=MAPID_INVALID;d.o=0;}
if(scenario==10)target.player=true;
Vehicle v;if(scenario==11)target.vehicle=&v;
if(scenario==12){s.unitTarget=&caster;caster.player=true;d.map=2;}
s.EffectTeleportUnits(0);
bool blocked=scenario==1||scenario==2||scenario==3||scenario==6||scenario==7||scenario==8;
Unit& moved=(scenario==0||scenario==4||scenario==12)?caster:target;
if(blocked){assert(target.near+target.far+caster.near+caster.far==0);}else if(scenario==11){assert(v.calls==1);assert(target.near==0);}else if(scenario==5||scenario==12){assert(moved.far==1);assert(moved.flags==(scenario==12?TELE_TO_SPELL:0));}else{assert(moved.near==1);assert(moved.x==11&&moved.y==12&&moved.z==13);assert(moved.casterFlag==(scenario==0||scenario==4));assert(moved.o==(scenario==9?2:3));if(scenario==10)assert(target.visibility==1);}
++cases;}std::cout<<"PASS native EffectTeleportUnits "<<cases<<" cases\n";}
'''
 temporary=tempfile.TemporaryDirectory();out=Path(temporary.name)/'teleport_fixture.cpp';out.write_text(pre+body+tests)
 exe=Path(temporary.name)/'teleport_fixture'
 subprocess.run([a.compiler,'-std=c++17','-Wall','-Wextra',str(out),'-o',str(exe)],check=True)
 subprocess.run([str(exe)],check=True)
if __name__=='__main__':main()

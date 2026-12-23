from pathlib import Path
import argparse, subprocess, tempfile
import os,json,struct,types,re
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
f=json.loads((scope/'dependency-records.json').read_text())['35779']['fields'];assert f[71]==5 and f[86]==1 and f[89]==65
data=(scope/'dbc/SpellRadius.dbc').read_bytes();_,n,fields,size,_=struct.unpack_from('<4s4I',data)
radius=next(struct.unpack_from('<Ifff',data,20+i*size)[1] for i in range(n) if struct.unpack_from('<I',data,20+i*size)[0]==f[92])
a=types.SimpleNamespace(source=root,radius=radius,compiler='c++')
table=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();row=next(x for x in table.splitlines() if '// 65 TARGET_DEST_TARGET_BACK' in x)
assert 'TARGET_OBJECT_TYPE_DEST' in row and 'TARGET_REFERENCE_TYPE_TARGET' in row and 'TARGET_DIR_BACK' in row

def method(path,sig):
 s=path.read_text();b=s.index(sig);i=s.index('{',b)+1;n=1
 while n:n+=(s[i]=='{')-(s[i]=='}');i+=1
 return s[b:i]
base=a.source/'src/server/game/Spells'
body=method(base/'Spell.cpp','void Spell::SelectImplicitTargetDestTargets(')
angle=method(base/'SpellInfo.cpp','float SpellImplicitTargetInfo::CalcDirectionAngle(')
code=r'''
#include <cassert>
#include <cmath>
#include <iostream>
using SpellEffIndex=int;
enum {TARGET_DEST_TARGET_ENEMY=53,TARGET_DEST_TARGET_ANY=63,TARGET_DEST_TARGET_BACK=65,TARGET_DEST_TARGET_RANDOM=74,UNIT_FIELD_BOUNDINGRADIUS};
enum {TARGET_DIR_FRONT,TARGET_DIR_BACK,TARGET_DIR_RIGHT,TARGET_DIR_LEFT,TARGET_DIR_FRONT_RIGHT,TARGET_DIR_BACK_RIGHT,TARGET_DIR_BACK_LEFT,TARGET_DIR_FRONT_LEFT,TARGET_DIR_RANDOM};
double rand_norm(){return .5;}
struct SpellImplicitTargetInfo{int GetTarget()const{return 65;}int GetDirectionType()const{return TARGET_DIR_BACK;}float CalcDirectionAngle()const;};
struct Position{float x=10,y=20,o=0;};
struct WorldObject{Position p;int collision=0;float observedDist=0,observedAngle=0;float GetFloatValue(int){return 1.25;}void MovePositionToFirstCollision(Position& v,float d,float angle){++collision;observedDist=d;observedAngle=angle;v.x+=std::cos(p.o+angle)*d;v.y+=std::sin(p.o+angle)*d;}};
struct SpellDestination{Position _position;SpellDestination(WorldObject& o):_position(o.p){}void Relocate(Position p){_position=p;}};
struct Targets{WorldObject* target;Position result;WorldObject* GetObjectTarget(){return target;}void SetDst(SpellDestination d){result=d._position;}};
struct Effect{float radius;float CalcRadius(void* caster){assert(caster==nullptr);return radius;}};
struct Info{Effect Effects[3];};
struct Spell{Targets m_targets;Info* m_spellInfo;int hooks=0;void CallScriptDestinationTargetSelectHandlers(SpellDestination&,int,const SpellImplicitTargetInfo&){++hooks;}void SelectImplicitTargetDestTargets(int,const SpellImplicitTargetInfo&);};
'''+angle+body+f'''
int main(){{for(float orientation:{{0.f,1.57079632679f,3.14159265359f}}){{WorldObject enemy;enemy.p.o=orientation;Info info;info.Effects[0].radius={a.radius}f;Spell spell{{{{&enemy}},&info}};SpellImplicitTargetInfo target;spell.SelectImplicitTargetDestTargets(0,target);assert(enemy.collision==1);assert(spell.hooks==1);assert(std::abs(enemy.observedAngle-M_PI)<1e-5);assert(std::abs(enemy.observedDist-({a.radius}+1.25))<1e-5);assert(std::abs(spell.m_targets.result.x-(10-std::cos(orientation)*enemy.observedDist))<1e-4);assert(std::abs(spell.m_targets.result.y-(20-std::sin(orientation)*enemy.observedDist))<1e-4);}}std::cout<<"PASS native target-back destination collision observer 3 orientations\\n";}}
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);(d/'fixture.cpp').write_text(code);subprocess.run([a.compiler,'-std=c++17',str(d/'fixture.cpp'),'-o',str(d/'fixture')],check=True);subprocess.run([str(d/'fixture')],check=True)

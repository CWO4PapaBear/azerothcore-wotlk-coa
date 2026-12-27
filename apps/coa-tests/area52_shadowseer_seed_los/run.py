from pathlib import Path
import os, subprocess, tempfile
R=Path(__file__).resolve().parents[3]
s=(R/'src/server/scripts/Spells/spell_warlock.cpp').read_text()
def block(source,key):
    a=source.index(key); b=source.index('{',a)+1; depth=1
    while depth:
        depth+=(source[b]=='{')-(source[b]=='}'); b+=1
    return source[a:b]
method=block(block(s,'class spell_warl_seed_of_corruption_damage'),'void FilterTargets(')
code=r'''
#include <cassert>
#include <list>
#include <vector>
struct Unit;
struct WorldObject { virtual Unit const* ToUnit()const{return nullptr;} virtual ~WorldObject()=default; };
struct WorldLocation { float GetPositionX()const{return 731;} float GetPositionY()const{return -219;} float GetPositionZ()const{return 87;} };
struct Unit:WorldObject {
    bool visible=true; mutable unsigned calls=0;
    Unit const* ToUnit()const override{return this;}
    bool IsWithinLOS(float x,float y,float z)const{assert(x==731&&y==-219&&z==87);++calls;return visible;}
};
struct Explosion {
    WorldLocation const* destination;
    WorldLocation const* GetExplTargetDest(){return destination;}
@METHOD@
};
int main(){
    WorldLocation destination;
    for(unsigned count:{0u,1u,10u,11u,20u,80u})
    for(bool hasDestination:{false,true}){
        std::vector<Unit> units(count);WorldObject object;
        std::list<WorldObject*> targets{&object};
        for(unsigned i=0;i<count;++i){units[i].visible=i%3!=0;targets.push_back(&units[i]);}
        Explosion explosion{hasDestination?&destination:nullptr};explosion.FilterTargets(targets);
        unsigned expected=1;
        auto it=targets.begin();assert(*it++==&object);
        for(unsigned i=0;i<count;++i){
            assert(units[i].calls==(hasDestination?1u:0u));
            if(!hasDestination||units[i].visible){++expected;assert(it!=targets.end()&&*it++==&units[i]);}
        }
        assert(targets.size()==expected&&it==targets.end());
        explosion.FilterTargets(targets);assert(targets.size()==expected);
    }
}
'''.replace('@METHOD@',method)
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'check.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
    subprocess.run([str(p/'check')],check=True)
print('PASS native Seed explosion FilterTargets whole callback: destination LOS coordinates, visible/blocked selection, absent destination, nonunit preservation, stable order, repeated filtering and 0/1/10/11/20/80 candidates. Grid radius, hostility, rank loader and proc gates require separate coverage.')

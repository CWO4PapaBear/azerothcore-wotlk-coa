
from pathlib import Path
import json,os,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE']);source=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=source.index('            // Drain Soul - increased');b=source.index('            // Shadow Bite',a);native=source[a:b]
records=json.loads((T/'dependency-records.json').read_text());row=next(r for r in json.loads((T/'queue.json').read_text()) if r['key']=='ability:2752');cases=[]
for id in row['all_ranks']:
 r=records[str(id)]['fields'];assert r[208]==5 and r[209]&0x4000;cases.append('Run('+str(id)+','+str(r[209])+'u);')
code=r"""
#include <array>
#include <cassert>
#include <initializer_list>
namespace AscensionFreePick{bool enabled=true;template<class T>bool Applies(T* player){return enabled&&player;}};struct Info{unsigned Id;std::array<unsigned,3>SpellFamilyFlags;};struct Unit{unsigned health=1000,maximum=1000;bool player=false;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}bool HealthAbovePct(unsigned p)const{return health*100>maximum*p;}float Execute(Unit*victim,Info const*spellProto){float DoneTotalMod=1;@NATIVE@ return DoneTotalMod;}};
void Run(unsigned id,unsigned flags){Unit caster,target;Info info{id,{flags,0,0}};for(bool enabled:{false,true})for(bool owner:{false,true})for(bool player:{false,true})for(unsigned hp:{0u,1u,249u,250u,251u,1000u}){AscensionFreePick::enabled=enabled;caster.player=owner;target.player=player;target.health=hp;assert(caster.Execute(&target,&info)==(hp<=250?(enabled&&owner&&player?3.f:4.f):1.f));}info.SpellFamilyFlags[0]=0;assert(caster.Execute(&target,&info)==1);}

int main(){@CASES@}
""".replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native DrainSoul execute branch all6ranks:Area52 playercaster versusplayer3x at/below25percent, NPC4x,1xabove; otherrealm/nonplayercaster legacy4x preserved; unrelatedfamilyflag rejected. General damage modifiers/mitigation separately qualified.')

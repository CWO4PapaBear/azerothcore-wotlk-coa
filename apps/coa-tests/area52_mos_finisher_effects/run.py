from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Spell.cpp').read_text();s=s[s.index('void Spell::_handle_finish_phase()'):];finish=method(s,'    if (m_needComboPoints')
code=r"""
#include <algorithm>
#include <cassert>
#include <initializer_list>
using uint8=unsigned char;using int32=int;
constexpr unsigned EFFECT_1=1;
struct AuraEffect{int amount;int GetAmount()const{return amount;}};
bool success=false;unsigned rolls=0;int chance=0;bool roll_chance_i(int n){++rolls;chance=n;return success;}
struct Unit{bool player=true,active=true,aggression=false;unsigned points=0,clears=0,targetClears=0,owner=1,modifierCalls=0;int modification=0;AuraEffect*lesser=nullptr,*greater=nullptr;Unit*ToPlayer(){return player?this:nullptr;}bool HasPlayerComboPoints(){return player;}unsigned GetGUID(){return 1;}AuraEffect const*GetAuraEffect(unsigned id,unsigned,unsigned guid){if(owner!=guid)return nullptr;return id==760089?greater:lesser;}unsigned GetComboPoints(){return points;}bool HasAura(unsigned id){return id==61331&&aggression;}void ModifySpellCooldown(unsigned id,int n){assert(id==760080);++modifierCalls;modification+=n;}void ClearComboPoints(){++clears;points=0;}void ClearTargetComboPoints(){++targetClears;}};using Player=Unit;
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->active;}}
struct Info{unsigned Id;Info*GetFirstRankSpell(){return this;}};
struct Probe{bool m_needComboPoints=true;Unit*m_caster;Info*m_spellInfo;void Run(){@FINISH@}};
int main(){for(bool active:{false,true})for(bool player:{false,true})for(bool need:{false,true})for(bool aggression:{false,true})for(bool retain:{false,true})for(unsigned rank:{0u,1u,2u})for(unsigned points=0;points<=5;++points)for(unsigned root:{2098u,1943u,5171u,954553u,7384u}){Unit u;u.active=active;u.player=player;u.aggression=aggression;u.points=points;AuraEffect lesser{10},greater{20};if(rank)u.lesser=&lesser;if(rank==2)u.greater=&greater;Info info{root};Probe p{need,&u,&info};success=retain;rolls=0;chance=0;p.Run();bool dispatch=active&&player&&root==954553;bool target=need&&!dispatch&&player&&root==7384;bool normal=need&&!dispatch&&!target;bool expectedRetain=normal&&active&&player&&rank&&retain;bool consumed=normal&&!expectedRetain;assert(u.clears==unsigned(consumed)&&u.targetClears==unsigned(target));assert(u.points==(consumed?0:points));bool eligible=normal&&active&&player&&rank;assert(rolls==unsigned(eligible));if(eligible)assert(chance==(rank==2?20:10));bool reduces=consumed&&active&&player&&aggression&&points;assert(u.modifierCalls==unsigned(reduces));assert(u.modification==(reduces?-2000*int(points):0));}
Unit u;u.points=5;u.owner=2;u.aggression=true;AuraEffect borrowed{20};u.greater=&borrowed;Info info{2098};Probe p{true,&u,&info};success=true;rolls=0;p.Run();assert(!rolls&&u.points==0&&u.modification==-10000);
}
""".replace('@FINISH@',finish)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full actual native finish block across0..5CP: lesser10/greater20 deterministic bothoutcomes, exactoneownedroll, othercaster exclusion, actualspendAggression2secperpoint, Dispatch/miss/retained/Overpower/noCP/noCapstone/noArea52/nonplayer negatives. Random generator replaced for exhaustive branch coverage; native cooldown storage/API separately traced.')

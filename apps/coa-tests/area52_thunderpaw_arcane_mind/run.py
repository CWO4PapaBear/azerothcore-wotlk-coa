from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();spell=(root/'src/server/game/Spells/Spell.cpp').read_text()
def conditional(source,key):
 a=source.index(key);b=source.index('(',a)+1;n=1
 while n:n+=(source[b]=='(')-(source[b]==')');b+=1
 while source[b].isspace():b+=1
 if source[b]=='{':
  b+=1;n=1
  while n:n+=(source[b]=='{')-(source[b]=='}');b+=1
 else:b=source.index(';',b)+1
 return source[a:b]
a=unit.index('        int32 bonus = player->HasAura(12501) ? 2000');start=unit.rfind('    if (Player* player',0,a);duration=conditional(unit[start:],unit[start:unit.index('\n',start)])
a=spell.index('        player->HasActiveSpell(12501) && player->HasAura(12501) &&');start=spell.rfind('    if (Player* player',0,a);gcd=conditional(spell[start:],spell[start:spell.index('\n',start)])
code=r"""#include <algorithm>
#include <cassert>
#include <cstdint>
#include <limits>
#include <set>
using int32=int;
struct Player{bool area=true,active=true;std::set<unsigned>auras;bool HasAura(unsigned id)const{return auras.contains(id);}bool HasActiveSpell(unsigned id)const{return id==12501&&active;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{return id==root;}Player*ToPlayer(){return this;}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct SpellInfo{unsigned Id;};
struct Unit{Player*player;Player*ToPlayer(){return player;}int Duration(SpellInfo const*spellProto,int duration){@DURATION@ return duration;}};
struct Spell{Player*m_caster;SpellInfo const*m_spellInfo;int Gcd(int gcd)
{
@GCD@
    return gcd;
}
};
int main(){Player p;Unit unit{&p};for(unsigned spellId:{86397u,86401u,1436397u,1436401u,403u})for(unsigned rank:{0u,11232u,12500u,12501u})for(bool area:{false,true}){p.area=area;p.auras={rank};SpellInfo info{spellId};Spell spell{&p,&info};bool alter=spellId!=403;int bonus=rank==12501?2000:rank==12500?1330:rank==11232?660:0;assert(unit.Duration(&info,6000)==6000+(area&&alter?bonus:0));assert(spell.Gcd(1500)==(area&&alter&&rank==12501?0:1500));p.active=false;assert(spell.Gcd(1500)==1500);p.active=true;}p.area=true;p.auras={12501};SpellInfo info{86397};assert(unit.Duration(&info,std::numeric_limits<int>::max()-10)==std::numeric_limits<int>::max());p.auras.clear();assert(unit.Duration(&info,6000)==6000);Unit npc{nullptr};assert(npc.Duration(&info,6000)==6000);}
""".replace('@DURATION@',duration).replace('@GCD@',gcd)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual ArcaneMind native duration andGCD branches:660/1330/2000ms all3ranks across4AlterTime identities, final-rank-only authorizedzeroGCD, unrelatedspells, outsideRealm/nullplayer, removal and integeroverflow boundary. Surrounding duration/GCD pipeline and interactionorigin resolver separate gates.')

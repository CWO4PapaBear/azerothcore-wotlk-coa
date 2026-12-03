from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 text=(ROOT/'src/server/game/Battlegrounds/Battleground.cpp').read_text()
 start=text.index('uint32 Battleground::GetAlivePlayersCountByTeam(');end=text.index('\nvoid Battleground::SetHoliday',start)
 body=text[start:end]
 code=r'''
#include <cassert>
#include <map>
using uint32=unsigned;using TeamId=unsigned;constexpr unsigned FORM_SPIRITOFREDEMPTION=32;
struct Player{bool alive=true,area52=true;unsigned form=0,team=0,aura=0;bool IsAlive(){return alive;}unsigned GetShapeshiftForm(){return form;}unsigned GetBgTeamId(){return team;}bool HasAura(unsigned id){return aura==id;}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area52;}}
using BattlegroundPlayerMap=std::map<unsigned,Player*>;
struct Battleground{BattlegroundPlayerMap m_Players;uint32 GetAlivePlayersCountByTeam(TeamId)const;};
@BODY@
int main(){
 Battleground bg;assert(bg.GetAlivePlayersCountByTeam(0)==0);
 Player ordinary,surviving,stock,dead,enemy,otherMode;
 surviving.form=stock.form=dead.form=enemy.form=otherMode.form=32;
 surviving.aura=dead.aura=enemy.aura=otherMode.aura=27727;stock.aura=27827;
 dead.alive=false;enemy.team=1;otherMode.area52=false;
 bg.m_Players={{1,&ordinary},{2,&surviving},{3,&stock},{4,&dead},{5,&enemy},{6,&otherMode}};
 assert(bg.GetAlivePlayersCountByTeam(0)==2);assert(bg.GetAlivePlayersCountByTeam(1)==1);
 surviving.aura=0;assert(bg.GetAlivePlayersCountByTeam(0)==1);
 surviving.form=0;assert(bg.GetAlivePlayersCountByTeam(0)==2);
 ordinary.alive=false;surviving.alive=false;assert(bg.GetAlivePlayersCountByTeam(0)==0);
}
'''.replace('@BODY@',body)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS full native battleground alive-team count: surviving Area52 form, stock dead-spirit exclusion, other-mode isolation, actual death, team isolation, aura/form removal. Adapter does not simulate arena win dispatch.')
if __name__=='__main__':main()

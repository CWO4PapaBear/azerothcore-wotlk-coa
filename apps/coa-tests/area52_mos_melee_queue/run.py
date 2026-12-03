from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3];s=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=s.index('    bool meleeAttack = true;');b=s.index('    if (meleeAttack)',a);native=s[a:b]
code=r"""
#include <cassert>
#include <initializer_list>
constexpr int BASE_ATTACK=0,CURRENT_MELEE_SPELL=0,SPELL_CAST_OK=0,SPELL_FAILED_NO_POWER=1;using SpellCastResult=int;
struct Spell{int result=0,casts=0,errors=0,finished=0;bool executing=true;int CheckCast(bool){return result;}void SendCastResult(int){++errors;}void SendInterrupted(int){}void finish(bool){++finished;}void SetExecutedCurrently(bool x){executing=x;}void cast(bool){++casts;}};
bool attack(int attType,bool extra,Spell*queued){Spell*m_currentSpells[]={queued};NATIVE return meleeAttack;}
int main(){for(int hand:{0,1})for(bool extra:{false,true})for(int result:{0,1,2}){Spell s;s.result=result;bool melee=attack(hand,extra,&s);bool dispatch=hand==0&&!extra;assert(s.casts==(dispatch&&result==0));assert(s.finished==(dispatch&&result!=0));assert(melee==(!dispatch||result==1));if(dispatch&&result!=0)assert(!s.executing);}assert(attack(0,false,nullptr));}
""".replace('NATIVE',native)
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.cpp';exe=Path(d)/'test';p.write_text(code);subprocess.run(['c++','-std=c++17',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
print('PASS actual Unit queued main-hand dispatch: one replacement cast, no duplicate white hit, offhand/extra bypass, insufficient-rage fallback and other failure finish. Spell CheckCast resource calculation qualified separately.')

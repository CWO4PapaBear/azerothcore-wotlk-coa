from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();a=s.index('                    case 66: // Invisibility');b=s.index('                    case ',a+25);branch=s[a:b]
assert 'target->CastSpell(target, 32612, true, nullptr, GetEffect(1));' in branch
code=r'''
#include <cassert>
#include <cstddef>
constexpr int AURA_REMOVE_BY_EXPIRE=1;
struct Unit{int casts=0,stops=0,id=0,slot=-1;void CastSpell(Unit* t,int spell,bool triggered,std::nullptr_t,int effect){assert(t==this&&triggered);++casts;id=spell;slot=effect;}void CombatStop(){++stops;}};
struct Aura{int GetEffect(int i){return i;}void Remove(Unit* target,int removeMode){switch(66){@BRANCH@ default:break;}}};
int main(){Aura a;for(int mode=0;mode<6;++mode){Unit u;a.Remove(&u,mode);if(mode==AURA_REMOVE_BY_EXPIRE){assert(u.casts==1&&u.id==32612&&u.slot==1&&u.stops==1);}else assert(u.casts==0&&u.stops==0);}}
'''.replace('@BRANCH@',branch)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Invisibility66 aura-removal case: only natural expiry casts32612 with effect1 attribution and stopscombat; five other removal modes do not. Extracted exact case, outer mage remove dispatcher and fade threat timer separate.')

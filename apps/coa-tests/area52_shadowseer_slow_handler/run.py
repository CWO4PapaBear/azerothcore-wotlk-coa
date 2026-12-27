
from pathlib import Path
import re,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();native=block(s,'void AuraEffect::HandleAuraModDecreaseSpeed(')
table=block(s,'pAuraEffectHandler AuraEffectHandler');handlers=re.findall(r'&AuraEffect::(\w+)',table);assert handlers[33]=='HandleAuraModDecreaseSpeed'
move=block((R/'src/server/game/Entities/Unit/UnitDefines.h').read_text(),'enum UnitMoveType')+';';mode=block((R/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text(),'enum AuraEffectHandleModes')+';'
code=r"""
#include <cassert>
#include <set>
#include <vector>
using uint8=unsigned char;
@MOVE@
@MODE@
struct Unit{bool player=true;std::vector<int>updates;Unit*ToPlayer(){return player?this:nullptr;}void UpdateSpeed(int mode,bool force){assert(force);updates.push_back(mode);}};using Player=Unit;
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct Scripts{unsigned acknowledgements=0;void AnticheatSetUnderACKmount(Player*){++acknowledgements;}}scripts,*sScriptMgr=&scripts;
struct AuraEffect{void HandleAuraModDecreaseSpeed(AuraApplication const*,uint8,bool)const;};
@NATIVE@
int main(){for(bool player:{false,true}){Unit target;target.player=player;AuraApplication app{&target};AuraEffect effect;scripts.acknowledgements=0;effect.HandleAuraModDecreaseSpeed(&app,0,true);assert(target.updates.empty()&&!scripts.acknowledgements);for(bool apply:{true,false}){target.updates.clear();effect.HandleAuraModDecreaseSpeed(&app,AURA_EFFECT_HANDLE_REAL,apply);assert((std::set<int>(target.updates.begin(),target.updates.end())==std::set<int>{MOVE_WALK,MOVE_RUN,MOVE_SWIM,MOVE_FLIGHT,MOVE_RUN_BACK,MOVE_SWIM_BACK,MOVE_FLIGHT_BACK}));assert(target.updates.size()==7);}assert(scripts.acknowledgements==unsigned(player?2:0));}}
""".replace('@MOVE@',move).replace('@MODE@',mode).replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual aura33dispatch table entry and whole native slow handler:apply/remove refresh all7movement modes, wrongmode no-op, player acknowledgement/NPC isolation. Speed calculation/metadata separate native suites; network transport adapted.')

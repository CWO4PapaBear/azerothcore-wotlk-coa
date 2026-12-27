from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
def block(m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
code=r'''
#include <cassert>
#include <cstdint>
using uint8=std::uint8_t;constexpr int AURA_EFFECT_HANDLE_SEND_FOR_CLIENT_MASK=1;
struct Player;struct Unit{bool player=true,other=false,water=false,fall=false,hover=false;int resets=0;float resetZ=0;Player* ToPlayer();bool IsPlayer(){return player;}bool HasAuraType(int){return other;}void SetWaterWalking(bool v){water=v;}void SetFeatherFall(bool v){fall=v;}void SetHover(bool v){hover=v;}float GetPositionZ(){return 42;}};
struct Player:Unit{void SetFallInformation(int,float z){++resets;resetZ=z;}};Player* Unit::ToPlayer(){return player?static_cast<Player*>(this):nullptr;}
struct Scripts{void AnticheatSetUnderACKmount(Player*){}}scripts;auto*sScriptMgr=&scripts;
namespace GameTime{struct Clock{int count(){return 1;}};Clock GetGameTime(){return {};}}
struct AuraApplication{Unit* target;Unit* GetTarget()const{return target;}};
struct AuraEffect{int GetAuraType()const{return 104;}void HandleAuraWaterWalk(AuraApplication const*,uint8,bool)const;void HandleAuraFeatherFall(AuraApplication const*,uint8,bool)const;void HandleAuraHover(AuraApplication const*,uint8,bool)const;};
@HANDLERS@
int main(){Player p;AuraApplication app{&p};AuraEffect aura;
 aura.HandleAuraWaterWalk(&app,0,true);aura.HandleAuraFeatherFall(&app,0,true);aura.HandleAuraHover(&app,0,true);assert(!p.water&&!p.fall&&!p.hover);
 aura.HandleAuraWaterWalk(&app,1,true);aura.HandleAuraFeatherFall(&app,1,true);aura.HandleAuraHover(&app,1,true);assert(p.water&&p.fall&&p.hover);
 p.other=true;aura.HandleAuraWaterWalk(&app,1,false);aura.HandleAuraFeatherFall(&app,1,false);aura.HandleAuraHover(&app,1,false);assert(p.water&&p.fall&&p.hover&&p.resets==0);
 p.other=false;aura.HandleAuraWaterWalk(&app,1,false);aura.HandleAuraFeatherFall(&app,1,false);aura.HandleAuraHover(&app,1,false);assert(!p.water&&!p.fall&&!p.hover&&p.resets==1&&p.resetZ==42);
 p.player=false;aura.HandleAuraFeatherFall(&app,1,true);aura.HandleAuraFeatherFall(&app,1,false);assert(!p.fall&&p.resets==1);
}
'''.replace('@HANDLERS@','\n'.join(block('void AuraEffect::'+name+'(') for name in ['HandleAuraWaterWalk','HandleAuraFeatherFall','HandleAuraHover']))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native Levitate movement aura handlers: apply/remove, mode guards, overlapping independent effects retained, fall restart at currentheight, nonplayer safety. Damage interruption, party target/reagent/shapeshift and movement transport serialization remain separate.')

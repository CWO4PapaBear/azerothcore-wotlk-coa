from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text()
 unapply=extract(unit,'void Unit::_UnapplyAura(AuraApplicationMap::iterator&')
 assert unapply.index('m_appliedAuras.erase(i)')<unapply.index('aurApp->_HandleEffect(itr, false)')
 controlled=extract(unit,'void Unit::SetControlled(');a=controlled.index('case UNIT_STATE_ROOT:',controlled.index('//ClearUnitState(state);'));b=controlled.index('case UNIT_STATE_CONFUSED:',a);root=controlled[a:b]
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
 pacify=extract(aura,'void AuraEffect::HandleAuraModPacify(')
 combined=extract(aura,'void AuraEffect::HandleAuraModPacifyAndSilence(')
 code=r'''
#include <cassert>
#include <map>
using uint8=unsigned char;using uint32=unsigned;
constexpr unsigned CLASS_SON_OF_ARUGAL=20,UNIT_STATE_ROOT=1,UNIT_FLAG_PACIFIED=2,AURA_EFFECT_HANDLE_SEND_FOR_CLIENT_MASK=1;
struct Player;namespace AscensionFreePick{bool Applies(Player*);}
struct Movement {bool IsRooted(){return false;}};
struct Player {bool freepick=true,root=false,pacified=false,externalRoot=false,externalPacify=false,externalSilence=false;std::map<unsigned,unsigned>m_appliedAuras;
 bool IsPlayer()const{return true;}unsigned getClass()const{return 0;}Player* ToPlayer(){return this;}bool IsCreature(){return false;}Player* ToCreature(){return this;}Movement GetMovementTemplate(){return {};}
 bool HasRootAura(){return externalRoot;}bool GetVehicle(){return false;}bool HasAura(unsigned id){return m_appliedAuras.contains(id);}void ClearUnitState(unsigned){}void SetRooted(bool v){root=v;}
 bool HasPacifyAura(){return externalPacify;}bool HasPacifySilenceAura(){return externalSilence;}void SetUnitFlag(unsigned){pacified=true;}void RemoveUnitFlag(unsigned){pacified=false;}
 void SetControlled(bool apply,unsigned state){if(apply){root=true;return;}switch(state){@ROOT@}}
};
using Unit=Player;namespace AscensionFreePick{bool Applies(Player* p){return p&&p->freepick;}}
struct AuraApplication{Player* target;Player* GetTarget()const{return target;}};
struct AuraEffect{void HandleAuraModPacify(AuraApplication const*,uint8,bool)const;void HandleAuraModPacifyAndSilence(AuraApplication const*,uint8,bool)const;void HandleAuraModSilence(AuraApplication const*,uint8,bool)const{}};
@PACIFY@
@COMBINED@
int main(){
 for(unsigned mode:{1u,2u,3u,4u}){
  Player p;p.m_appliedAuras[27727]=mode;p.root=true;p.pacified=true;AuraApplication app{&p};AuraEffect aura;
  p.SetControlled(false,UNIT_STATE_ROOT);aura.HandleAuraModPacify(&app,1,false);assert(p.root&&p.pacified);
  aura.HandleAuraModPacifyAndSilence(&app,1,false);assert(p.pacified);
  auto i=p.m_appliedAuras.find(27727);p.m_appliedAuras.erase(i);
  p.SetControlled(false,UNIT_STATE_ROOT);aura.HandleAuraModPacify(&app,1,false);assert(!p.root&&!p.pacified);
  p.m_appliedAuras[27727]=mode;p.root=true;p.pacified=true;p.externalRoot=true;p.externalPacify=true;
  i=p.m_appliedAuras.find(27727);p.m_appliedAuras.erase(i);p.SetControlled(false,UNIT_STATE_ROOT);aura.HandleAuraModPacify(&app,1,false);assert(p.root&&p.pacified);
 }
 Player other;other.freepick=false;other.m_appliedAuras[27727]=1;other.root=true;other.pacified=true;AuraApplication app{&other};AuraEffect aura;other.SetControlled(false,UNIT_STATE_ROOT);aura.HandleAuraModPacify(&app,1,false);assert(!other.root&&!other.pacified);
}
'''.replace('@ROOT@',root).replace('@PACIFY@',pacify).replace('@COMBINED@',combined)
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS native root-removal branch plus full pacify/pacify-silence handlers: active form guards, unregistered-form release, external CC preservation, other-mode isolation. Actual _UnapplyAura erase-before-callback order asserted separately; four removal-mode values share native path, no gameplay.')
if __name__=='__main__':main()

"""Controller-only native runtime fixture; register through repository verify_all."""
import argparse,subprocess,os
from pathlib import Path
def bounds(text,signature):
 start=text.index(signature);brace=text.index('{',start);end=brace+1;depth=1
 while depth:
  if text[end]=='{':depth+=1
  elif text[end]=='}':depth-=1
  end+=1
 return brace,end

def main():
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--build-dir',required=True);a=p.parse_args()
 root=Path(a.source);here=Path(__file__).resolve().parent;out=Path(a.build_dir);out.mkdir(parents=True,exist_ok=True)
 # Behavioral fixture executes the candidate's actual transport implementation.
 transport=(root/'src/server/coa/NamedClientTransport.inc').read_text()
 auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
 callbacks=[]
 for signature in ['void Aura::SetCharges(', 'void AuraApplication::_HandleEffect(']:
  _,end=bounds(auras,signature);callbacks.append(auras[auras.index(signature):end])
 generated=out/'trick-client-runtime.cpp';generated.write_text((here/'client-runtime-fixture.cpp').read_text().replace('// ACTUAL_TRANSPORT',transport).replace('// ACTUAL_AURA_CALLBACKS','\n'.join(callbacks)))
 # Separate reachability assertions supplement, not replace, behavioral coverage.
 for path,needles in {
 'src/server/game/Spells/Auras/SpellAuras.cpp':['Area52TrickClient::AuraChanged(GetTarget(), GetBase()->GetId())','Area52TrickClient::AuraChanged(GetUnitOwner(), GetId())'],
 'src/server/game/Handlers/CharacterHandler.cpp':['GetTrickClientState().ClientMapsCleared()','Area52TrickClient::Refresh(pCurrChar)'],
 'src/server/game/Entities/Player/Player.cpp':['Area52TrickClient::ObserveFamily(this, opcode, eff, op, value, spellFamily)','Area52TrickClient::Refresh(this)'],
 'src/server/game/Server/WorldSession.cpp':['Area52TrickClient::Closing(_player)'],
 'src/server/coa/AscensionMysticEnchant.cpp':['Area52TrickClient::InitializeCatalog(); Area52TrickShots::RefreshMetadata(); LoadConnections();'],
 }.items():
  source=(root/path).read_text()
  for needle in needles:assert needle in source,(path,needle)
 # The aura-membership adapter mirrors this actual removal order: both GetAura
 # and HasAura consult m_appliedAuras, erased BEFORE effect-removal notification.
 unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
 signature='void Unit::_UnapplyAura(AuraApplicationMap::iterator&'
 _,end=bounds(unit,signature);unapply=unit[unit.index(signature):end]
 assert unapply.index('m_appliedAuras.erase(i);') < unapply.index('aurApp->_HandleEffect(itr, false);')
 for signature in ['Aura* Unit::GetAura(uint32','bool Unit::HasAura(uint32']:
  _,end=bounds(unit,signature);assert 'GetAuraApplication(' in unit[unit.index(signature):end]
 signature='AuraApplication* Unit::GetAuraApplication(uint32'
 _,end=bounds(unit,signature);assert 'm_appliedAuras.equal_range(spellId)' in unit[unit.index(signature):end]
 exe=out/'trick-client-runtime';subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-I',str(root/'src/server/coa'),str(generated),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)

if __name__=='__main__':main()

from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
a=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();p=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text();load=block(p,'void Player::_LoadAuras(');save=block(p,'void Player::_SaveAuras(')
assert load.index('if (!aura->CanBeSaved())')<load.index('aura->SetLoadedState(')<load.index('aura->ApplyForTargets()')
assert 'm_scriptValues' not in load and 'GetScriptValue' not in save
reject=block(load,'                if (!aura->CanBeSaved())')
locks=json.loads((root/'apps/coa-tests/area52_thunderpaw_bear_utilities/candidate-lock-records.json').read_text())['records'];assert locks['862601']['duration_ms']==8000 and locks['960503']['duration_ms']==4000
lock_cases=''
for id,r in locks.items():
 f=r['fields'];assert not(f[4]&64)
 area=id not in ['62606','62069'];stock=id!='62069'
 lock_cases+='{ Aura state{&owner};state.id='+id+';state.passive=false;state.info.flags='+str(4 if f[4]&128 else 0)+';state.info.Stances='+str(f[12])+';owner.area=true;assert(state.CanBeSaved()=='+str(area).lower()+');owner.area=false;assert(state.CanBeSaved()=='+str(stock).lower()+');owner.area=true;} '

code=r'''
#include <cassert>
#include <initializer_list>
using uint32=unsigned;
constexpr unsigned UNIT_AURA_TYPE=0,SPELL_ATTR0_CU_FORCE_AURA_SAVING=1,SPELL_ATTR0_CU_AURA_CANNOT_BE_SAVED=2,SPELL_ATTR0_DO_NOT_DISPLAY=4;
struct Unit{bool player=true,area=true;unsigned guid=1;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetGUID(){return guid;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
struct Aura;namespace Area52KillCommandPair{bool Tagged(Aura const*);}namespace Area52WrathPetEffects{bool IsTransientGrant(Aura const*);}
struct Info{unsigned flags=0,Stances=0;bool channel=false,single=false;bool HasAttribute(unsigned f)const{return flags&f;}bool IsChanneled()const{return channel;}bool IsSingleTarget()const{return single;}};
using SpellInfo=Info;
struct Aura{unsigned GetType()const{return UNIT_AURA_TYPE;}Unit*owner;Info info{};unsigned id=22842,caster=1,charges=1,removes=0;bool tagged=false,transient=false,passive=false,single=false,uses=false;Info const*GetSpellInfo()const{return &info;}unsigned GetId()const{return id;}Unit*GetUnitOwner()const{return owner;}Unit*GetOwner()const{return owner;}unsigned GetCasterGUID()const{return caster;}bool IsPassive()const{return passive;}bool IsSingleTarget()const{return single;}bool IsUsingCharges()const{return uses;}unsigned GetCharges()const{return charges;}void Remove(){++removes;}bool CanBeSaved()const;};
namespace Area52KillCommandPair{bool Tagged(Aura const*a){return a->tagged;}}namespace Area52WrathPetEffects{bool IsTransientGrant(Aura const*a){return a->transient;}}
@PREDICATE@
unsigned Restore(std::initializer_list<Aura*>auras){unsigned applied=0;for(Aura*aura:auras){@REJECT@ ++applied;}return applied;}
int main(){Unit owner;Aura electrified{&owner};electrified.id=965986;assert(!electrified.CanBeSaved()&&Restore({&electrified})==0);owner.area=false;assert(electrified.CanBeSaved());owner.area=true;Aura frenzy{&owner};for(unsigned force:{0u,1u}){frenzy.info.flags=force;assert(!frenzy.CanBeSaved());assert(Restore({&frenzy})==0);}assert(frenzy.removes==2);owner.area=false;assert(frenzy.CanBeSaved());assert(Restore({&frenzy})==1);owner.area=true;Aura unrelated{&owner};unrelated.id=5229;assert(unrelated.CanBeSaved());unrelated.info.flags=2;assert(!unrelated.CanBeSaved());unrelated.info.flags=0;unrelated.tagged=true;assert(!unrelated.CanBeSaved());unrelated.tagged=false;unrelated.transient=true;assert(!unrelated.CanBeSaved());unrelated.transient=false;unrelated.passive=true;assert(!unrelated.CanBeSaved());unrelated.passive=false;unrelated.info.channel=true;assert(!unrelated.CanBeSaved());unrelated.info.channel=false;assert(unrelated.CanBeSaved());owner.player=false;frenzy.info.flags=0;assert(frenzy.CanBeSaved());owner.player=true;Aura charge{&owner};charge.id=949379;for(unsigned force:{0u,1u}){charge.info.flags=force;assert(!charge.CanBeSaved());assert(Restore({&charge})==0);}owner.area=false;charge.info.flags=0;assert(charge.CanBeSaved());owner.area=true;@LOCKS@ Aura missing{nullptr};missing.id=22842;missing.info.flags=1;assert(missing.CanBeSaved());}
'''.replace('@PREDICATE@',block(a,'bool Aura::CanBeSaved() const')).replace('@REJECT@',reject).replace('@LOCKS@',lock_cases)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual CanBeSaved and native_LoadAuras rejectionbranch: Area52Frenzied andSavageDefense neverrestore emptyscriptledger, evenforcesave; Charge949379neverrestores rawzerocharges into unlimitedbuff; candidate8626018s/9605034slocksremainpersistent; raw62069hidden+stances neversavesinanyrealm;stockrealm62606/NPC/unrelated andKC/Wrath/unsaveable/passive/channel policies preserved. Serializerfieldabsence andload-order traced. DBquery/rowcreation/savecommit are adapters; no new persistenceframework or livereconnect.')

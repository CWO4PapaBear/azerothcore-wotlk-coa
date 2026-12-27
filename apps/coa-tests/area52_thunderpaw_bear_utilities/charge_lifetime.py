from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent

def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
a=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();u=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();i=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
d=json.loads((here/'charge-duration.json').read_text());assert d==[28,5000,0,5000]
f=json.loads((here/'feral-charge-crit-records.json').read_text())['949379']['fields'];assert f[40]==28 and not(f[4]&64) and not(f[7]&0x00100000)
code=r'''
#include <cassert>
#include <map>
#include <initializer_list>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using ObjectGuid=unsigned;using AuraRemoveMode=unsigned;using Powers=int;
constexpr int POWER_HEALTH=-2,IN_MILLISECONDS=1000,MAX_SPELL_EFFECTS=3;
constexpr unsigned SPELL_ATTR5_SPELL_HASTE_AFFECTS_PERIODIC=1,SPELL_ATTR2_NO_TARGET_PER_SECOND_COST=2,SPELL_ATTR1_AURA_UNIQUE=4,SPELL_ATTR3_ALLOW_AURA_WHILE_DEAD=0x00100000,SPELL_ATTR7_DISABLE_AURA_WHILE_DEAD=8;
constexpr unsigned AURA_REMOVE_BY_EXPIRE=1,AURA_REMOVE_BY_CANCEL=2,AURA_REMOVE_BY_DEATH=3;
struct Aura;struct AuraApplication;struct Unit;
namespace Area52Steward{bool PausesAlignedDuration(Aura const*){return false;}}
struct SpellInfo{int ManaPerSecond=0,ManaPerSecondPerLevel=0,PowerType=1;unsigned StackAmount=0,AttributesEx3=0,flags=0;bool HasAttribute(unsigned f)const{return flags&f;}int GetMaxDuration()const{return 5000;}int CalcMaxAuraStacks(Unit*)const{return 1;}bool IsDeathPersistent()const;bool IsChanneled()const{return false;}};
struct AuraEffect{void ResetTicks(){}void CalculatePeriodic(Unit*,bool,bool){}void CalculatePeriodicData(){}};
struct Player{void ApplySpellMod(unsigned,unsigned,int&) {}};
namespace Area52WrathPetEffects{void OnDurationChange(Aura*){}}namespace Area52KillCommandPair{void Duration(Aura*){}}
constexpr unsigned SPELLMOD_DURATION=1;
struct Unit{using AuraMap=std::multimap<unsigned,Aura*>;using AuraApplicationMap=std::multimap<unsigned,AuraApplication*>;AuraMap m_ownedAuras{};AuraApplicationMap m_appliedAuras{};unsigned GetLevel(){return 80;}unsigned GetHealth(){return 100;}int GetPower(int){return 100;}void ModifyHealth(int){assert(false);}void ModifyPower(int,int){assert(false);}bool HasDurationShorteningPeriodicHaste(SpellInfo const*){return false;}float GetPeriodicHasteMultiplier(SpellInfo const*){return 1;}Player*GetSpellModOwner(){return nullptr;}unsigned GetGUID(){return 1;}void RemoveOwnedAura(AuraMap::iterator&,unsigned);void RemoveAura(AuraApplicationMap::iterator,unsigned);void _UnapplyAura(AuraApplicationMap::iterator&,unsigned);void RemoveAllAurasOnDeath();void RemoveAurasDueToSpell(unsigned,unsigned,unsigned char,unsigned);void Expire();};
struct AuraApplication{Aura*aura=nullptr;Aura*GetBase(){return aura;}};
struct SpellMgr{static unsigned GetScriptTwinOf(unsigned){return 0;}};
namespace ObjectAccessor{void*GetWorldObject(Unit&,unsigned){return nullptr;}}
struct Aura{Unit*owner=nullptr;SpellInfo info{};SpellInfo*m_spellInfo=&info;int m_duration=5000,m_maxDuration=5000,m_timeCla=0,m_stackAmount=1;unsigned charges=1,mode=0,updates=0;bool removed=false;AuraEffect*m_effects[3]{};unsigned GetId()const{return 949379;}Unit*GetCaster()const{return owner;}unsigned GetCasterGUID()const{return 1;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}bool IsPassive()const{return false;}bool IsDeathPersistent()const;unsigned GetEffectMask()const{return 1;}int GetDuration()const{return m_duration;}bool IsExpired()const{return !GetDuration();}int GetMaxDuration()const{return m_maxDuration;}void SetMaxDuration(int n){m_maxDuration=n;}int CalcMaxDuration()const{return m_spellInfo->GetMaxDuration();}void SetNeedClientUpdateForTargets(){++updates;}void SetDuration(int,bool=false);void RefreshDuration(bool=false);void RefreshTimers(bool=false);void Update(unsigned,Unit*);void RefreshSpellMods(){}int CalcMaxCharges()const{return 1;}void SetCharges(unsigned n){charges=n;}void SetStackAmount(int n){m_stackAmount=n;}int GetStackAmount(){return m_stackAmount;}void Remove(unsigned reason=0){removed=true;mode=reason;}bool ModStackAmount(int,unsigned,bool=false);};
void Unit::RemoveOwnedAura(AuraMap::iterator&it,unsigned reason){it->second->Remove(reason);it=m_ownedAuras.erase(it);}
void Unit::RemoveAura(AuraApplicationMap::iterator it,unsigned reason){it->second->GetBase()->Remove(reason);m_appliedAuras.erase(it);}
void Unit::_UnapplyAura(AuraApplicationMap::iterator&it,unsigned reason){it->second->GetBase()->Remove(reason);it=m_appliedAuras.erase(it);}
@DEATHPERSIST@
@AURADEATH@
@SETDURATION@
@REFRESH@
@TIMERS@
@UPDATE@
@STACK@
@DEATH@
@CANCEL@
void Unit::Expire(){@EXPIRE@}
int main(){Unit owner;Aura aura;aura.owner=&owner;AuraApplication application{&aura};auto attach=[&](){aura.removed=false;aura.mode=0;owner.m_ownedAuras.emplace(949379,&aura);owner.m_appliedAuras.emplace(949379,&application);};assert(!aura.IsDeathPersistent());aura.Update(4999,&owner);assert(aura.GetDuration()==1);aura.Update(2,&owner);assert(aura.IsExpired());attach();owner.Expire();assert(aura.removed&&aura.mode==AURA_REMOVE_BY_EXPIRE&&owner.m_ownedAuras.empty());owner.m_appliedAuras.clear();aura.m_duration=1;aura.charges=0;assert(!aura.ModStackAmount(1,0));assert(aura.m_duration==5000&&aura.charges==1&&aura.m_stackAmount==1);aura.Update(4999,&owner);assert(aura.m_duration==1);assert(!aura.ModStackAmount(1,0));assert(aura.m_duration==5000&&aura.charges==1);aura.Update(999999,&owner);assert(aura.m_duration==0);attach();owner.RemoveAurasDueToSpell(949379,1,0,AURA_REMOVE_BY_CANCEL);assert(aura.removed&&aura.mode==AURA_REMOVE_BY_CANCEL&&owner.m_appliedAuras.empty());owner.m_ownedAuras.clear();aura.m_duration=5000;attach();owner.RemoveAllAurasOnDeath();assert(aura.removed&&aura.mode==AURA_REMOVE_BY_DEATH&&owner.m_appliedAuras.empty()&&owner.m_ownedAuras.empty());}
'''
expire=block(u,'    for (AuraMap::iterator i = m_ownedAuras.begin(); i != m_ownedAuras.end();)')
for key,value in [('DEATHPERSIST',block(i,'bool SpellInfo::IsDeathPersistent() const')),('AURADEATH',block(a,'bool Aura::IsDeathPersistent() const')),('SETDURATION',block(a,'void Aura::SetDuration(')),('REFRESH',block(a,'void Aura::RefreshDuration(')),('TIMERS',block(a,'void Aura::RefreshTimers(')),('UPDATE',block(a,'void Aura::Update(')),('STACK',block(a,'bool Aura::ModStackAmount(')),('DEATH',block(u,'void Unit::RemoveAllAurasOnDeath()')),('CANCEL',block(u,'void Unit::RemoveAurasDueToSpell(')),('EXPIRE',expire)]:code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory()as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual AuraUpdate duration clamp, ModStackAmount→RefreshTimers/Duration resets captured5000ms andonecharge, native Unitexpired removal/cancellation/death filtering+dispatch. Storage/map erasure and unrelated pet hooks are explicit adapters; chargescalculation and login nosave have separate native fixtures.')

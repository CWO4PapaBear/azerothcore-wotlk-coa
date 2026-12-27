from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/Area52CarnageAbilities.inc').read_text();native=block(s,'class Area52IronfurApplications')+';'
si=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();ua=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();aa=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
assert 'IsMultiSlotAura' in block(ua,'Aura* Unit::_TryStackingOrRefreshingExistingAura(')
assert 'IsMultiSlotAura()' in block(aa,'bool Aura::CanStackWith(')
timer=aa[aa.index('    if (m_duration > 0 && !Area52Steward::PausesAlignedDuration(this))'):];timer=timer[:timer.index('        // handle ManaPerSecond')]+'    }'
code=r'''
#include <algorithm>
#include <cassert>
#include <climits>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <vector>
using uint32=unsigned;using int32=int;using int64=std::int64_t;using uint64=std::uint64_t;using AuraRemoveMode=int;
constexpr unsigned UNIT_AURA_TYPE=0,EFFECT_0=0,EFFECT_1=1,UNITHOOK_ON_AURA_APPLY=0,UNITHOOK_ON_AURA_REMOVE=1,UNITHOOK_ON_UNIT_UPDATE=2,UNITHOOK_ON_AFTER_AURA_EFFECT_CALCULATE_AMOUNT=3;
struct Unit;struct Aura;struct AuraApplication;struct AuraEffect;
namespace AscensionFreePick{inline bool enabled=true;bool Enabled(){return enabled;}bool Applies(Unit*);}
namespace Area52Steward{bool PausesAlignedDuration(Aura const*){return false;}}
struct SpellEffectInfo{int value=0;int CalcValue(Unit*)const;};
struct SpellInfo{unsigned Id=0;bool passive=false;SpellEffectInfo Effects[3]{};bool IsPassive()const{return passive;}bool IsMultiSlotAura()const;};
@MULTISLOT@
struct Manager{SpellInfo app{},base{};Manager(){app.Id=760101;app.Effects[0].value=-4;base.Id=760120;base.Effects[0].value=-4;}SpellInfo const*GetSpellInfo(unsigned id){return id==760101?&app:id==760120?&base:nullptr;}}manager;auto*sSpellMgr=&manager;
struct AuraEffect{Aura*base=nullptr;int amount=0;Aura*GetBase()const{return base;}void ChangeAmount(int n){amount=n;}};
struct AuraApplication{Aura*base=nullptr;bool removing=false;Aura*GetBase(){return base;}bool GetRemoveMode()const{return removing;}};
struct Aura{Unit*unit=nullptr;unsigned id=760101,caster=1;int m_duration=6000,maximum=6000;bool removed=false;unsigned triggered=0;uint64 marker=0;AuraEffect effects[2]{};AuraApplication application{};Aura(Unit*u,unsigned n,unsigned c=1):unit(u),id(n),caster(c){effects[0].base=this;effects[1].base=this;application.base=this;}unsigned GetType()const{return UNIT_AURA_TYPE;}unsigned GetId()const{return id;}unsigned GetCasterGUID()const{return caster;}Unit*GetUnitOwner(){return unit;}bool IsRemoved()const{return removed;}int GetDuration()const{return m_duration;}AuraEffect*GetEffect(unsigned i){return i<2?&effects[i]:nullptr;}uint64 GetScriptValue(unsigned key){assert(key==760120);return marker;}void SetScriptValue(unsigned key,uint64 n){assert(key==760120);marker=n;}SpellInfo const*GetTriggeredByAuraSpellInfo(){return triggered?sSpellMgr->GetSpellInfo(triggered):nullptr;}void SetMaxDuration(int n){maximum=n;}void SetDuration(int n){m_duration=n;}AuraApplication*GetApplicationOfTarget(unsigned);void Remove();void Tick(uint32 diff){@TIMER@}};
struct Unit{bool area=true,player=true,alive=true,inWorld=true,elder=false;unsigned guid=1,casts=0;std::map<unsigned,AuraApplication*>applied{};Aura*total=nullptr;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetGUID()const{return guid;}auto const&GetAppliedAuras()const{return applied;}Aura*GetAura(unsigned id,unsigned caster){return total&&!total->removed&&total->id==id&&total->caster==caster?total:nullptr;}bool IsAlive()const{return alive;}bool IsInWorld()const{return inWorld;}bool HasAura(unsigned id)const{if(id==760120)return total&&!total->removed;for(auto const&e:applied)if(e.second->base->id==id)return true;return false;}void CastSpell(Unit*target,unsigned id,bool triggered,void*,AuraEffect const*source){assert(target==this&&id==760120&&triggered&&source);++casts;total=new Aura(this,id,guid);total->triggered=source->GetBase()->GetId();}};
int SpellEffectInfo::CalcValue(Unit*u)const{return value+(this==&manager.app.Effects[1]&&u->elder?4:0);}
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->player&&u->area;}}
AuraApplication*Aura::GetApplicationOfTarget(unsigned id){if(!unit||unit->guid!=id)return nullptr;for(auto const&e:unit->applied)if(e.second->base==this)return e.second;return nullptr;}
void Aura::Remove(){removed=true;}
struct UnitScript{UnitScript(char const*,bool,std::initializer_list<unsigned>){}virtual~UnitScript()=default;virtual void OnAfterAuraEffectCalculateAmount(AuraEffect const*,Unit*,int32&){}virtual void OnAuraApply(Unit*,Aura*){}virtual void OnAuraRemove(Unit*,AuraApplication*,AuraRemoveMode){}virtual void OnUnitUpdate(Unit*,uint32){}};
@NATIVE@
void Apply(Area52IronfurApplications&script,Unit&u,Aura&a,unsigned key){int amount=-4;script.OnAfterAuraEffectCalculateAmount(a.GetEffect(0),&u,amount);assert(amount==0);u.applied[key]=&a.application;script.OnAuraApply(&u,&a);}
void Remove(Area52IronfurApplications&script,Unit&u,Aura&a,unsigned key){a.application.removing=true;u.applied.erase(key);script.OnAuraRemove(&u,&a.application,0);}
int main(){Area52IronfurApplications script;Unit u;Aura a(&u,760101),b(&u,760101),c(&u,760101);assert(manager.app.IsMultiSlotAura());AscensionFreePick::enabled=false;assert(!manager.app.IsMultiSlotAura());AscensionFreePick::enabled=true;Apply(script,u,a,1);assert(u.total&&u.total->effects[0].amount==-8&&u.total->effects[1].amount==0);a.Tick(2000);Apply(script,u,b,2);assert(a.m_duration==4000&&b.m_duration==6000&&u.total->effects[0].amount==-12);a.Tick(2000);b.Tick(2000);Apply(script,u,c,3);assert(a.m_duration==2000&&b.m_duration==4000&&c.m_duration==6000&&u.total->effects[0].amount==-16);u.elder=true;int amount=4;script.OnAfterAuraEffectCalculateAmount(a.GetEffect(1),&u,amount);assert(amount==0&&u.total->effects[1].amount==12);u.elder=false;script.OnAfterAuraEffectCalculateAmount(a.GetEffect(1),&u,amount);assert(u.total->effects[1].amount==0);a.Tick(2000);b.Tick(2000);c.Tick(2000);assert(a.m_duration==0&&b.m_duration==2000&&c.m_duration==4000);Remove(script,u,a,1);assert(u.total->effects[0].amount==-12&&u.total->m_duration==4000);Remove(script,u,b,2);assert(u.total->effects[0].amount==-8&&c.m_duration==4000);u.total->Remove();script.OnUnitUpdate(&u,1);assert(u.casts==2&&u.total->effects[0].amount==-8);Remove(script,u,c,3);assert(u.total->removed);script.OnUnitUpdate(&u,1);assert(u.casts==2);Unit foreign;foreign.area=false;Aura d(&foreign,760101);amount=-4;script.OnAfterAuraEffectCalculateAmount(d.GetEffect(0),&foreign,amount);assert(amount==-4);foreign.applied[1]=&d.application;script.OnAuraApply(&foreign,&d);assert(!foreign.total);Unit owner2;owner2.guid=2;Aura other(&owner2,760101,99);owner2.applied[1]=&other.application;script.OnAuraApply(&owner2,&other);assert(!owner2.total);Unit dead;dead.alive=false;Aura e(&dead,760101);dead.applied[1]=&e.application;script.OnAuraApply(&dead,&e);assert(!dead.total);Unit independent;Aura f(&independent,760101);independent.total=new Aura(&independent,760120);independent.total->effects[0].amount=-77;independent.applied[1]=&f.application;script.OnAuraApply(&independent,&f);assert(independent.total->effects[0].amount==-77);Remove(script,independent,f,1);assert(!independent.total->removed);}
'''.replace('@NATIVE@',native).replace('@MULTISLOT@',block(si,'bool SpellInfo::IsMultiSlotAura() const')).replace('@TIMER@',timer)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Ironfur UnitScript callbacks+native multislot predicate+native duration decrement:1/2/3 applications8/12/16percent, staggered expiry,4percent ElderHide perapplication recalc/add/remove, no application refresh, sourceowned helper cleanup/recovery, realm/foreigncaster/death/independenthelper guards. Aura map/cast/removal/ChangeAmount are explicit API adapters; stackcreation rejection and transient metadata/save gates are structurally traced, full engine startup controller separately.')

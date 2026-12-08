
#include <cassert>
#include <set>
using SpellEffIndex=int;using SpellCastResult=int;constexpr int SPELL_STEALTH=1784,SPELL_PARALYZE=38132,SPELL_CLEAN_ESCAPE_AURA=23582,SPELL_CLEAN_ESCAPE_HEAL=23583,SPELL_AURA_MOD_STALKED=68,MECHANIC_ROOT=7,MECHANIC_SNARE=11,SPELL_FAILED_BAD_TARGETS=1,SPELL_CAST_OK=0;
struct Unit{std::set<int>auras;bool cooldown=true,valid=true;int casts=0,removed=0;unsigned long long purge=0;void RemoveAurasWithMechanic(unsigned long long m){purge|=m;}void RemoveAurasByType(int type){assert(type==68);++removed;}bool HasAura(int id){return auras.contains(id);}bool IsPlayer(){return true;}bool HasSpellCooldown(int){return cooldown;}Unit*ToPlayer(){return this;}void RemoveSpellCooldown(int){cooldown=false;}void CastSpell(Unit*,int id,bool){auras.insert(id);++casts;}bool IsValidAttackTarget(Unit*,void*){return valid;}};
struct Probe{Unit*caster;Unit*target;Unit*GetCaster(){return caster;}Unit*GetExplTargetUnit(){return target;}void*GetSpellInfo(){return nullptr;}
@VANISH@
@ROOT@
@SNARE@
@PICK@
};
int main(){Unit p,t;Probe x{&p,&t};assert(x.CheckCast()==0);p.valid=false;assert(x.CheckCast()==1);x.target=nullptr;assert(x.CheckCast()==1);x.HandleEffect(0);assert(p.HasAura(1784)&&p.casts==1&&!p.cooldown&&p.removed==1);x.HandleEffect(0);assert(p.casts==1);p.auras.insert(23582);x.HandleEffect(0);assert(p.HasAura(23583)&&p.casts==2);x.HandleRootRemove(0);x.HandleSnareRemove(0);assert(p.purge==((1ull<<7)|(1ull<<11)));p.purge=0;p.auras.insert(38132);x.HandleRootRemove(0);x.HandleSnareRemove(0);assert(p.purge==(1ull<<11));x.caster=nullptr;x.HandleEffect(0);x.HandleRootRemove(0);x.HandleSnareRemove(0);}

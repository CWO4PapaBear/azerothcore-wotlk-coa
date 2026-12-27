#include <cassert>
#include <set>
#include <vector>
using uint32=unsigned;
@CONSTANTS@
struct Unit{bool area=true,player=true;std::set<unsigned>auras;std::vector<unsigned>casts,removed;Unit*ToPlayer(){return player?this:nullptr;}bool HasAura(unsigned id)const{return auras.contains(id);}unsigned GetGUID()const{return 7;}void RemoveAurasDueToSpell(unsigned id,unsigned guid){assert(guid==7);auras.erase(id);removed.push_back(id);}void CastSpell(Unit*target,unsigned id,bool triggered){assert(target==this&&triggered);casts.push_back(id);auras.insert(id);}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
struct SpellInfo{unsigned DmgClass=0;};struct DamageInfo{unsigned amount=100;unsigned GetDamage()const{return amount;}};
struct ProcEventInfo{DamageInfo*damage;unsigned flags;DamageInfo*GetDamageInfo(){return damage;}unsigned GetTypeMask()const{return flags;}};
struct Script{Unit*target;Unit*GetTarget(){return target;}@CHECK@};
@UNIT@
int main(){for(bool area:{false,true})for(unsigned amount:{0u,100u})for(bool periodic:{false,true}){Unit u;u.area=area;DamageInfo d{amount};ProcEventInfo event{&d,periodic?unsigned(PROC_FLAG_DONE_PERIODIC):unsigned(PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS)};Script script{&u};assert(script.CheckProc(event)==(!area&&amount&&!periodic));event.damage=nullptr;assert(!script.CheckProc(event));}
for(bool area:{false,true})for(bool player:{false,true})for(bool capstone:{false,true})for(unsigned primary:{0u,84864u,84865u,84866u})for(unsigned kind:{0u,1u,2u,3u})for(unsigned phase:{0u,1u,2u,3u})for(unsigned amount:{0u,100u})for(unsigned flags:{unsigned(PROC_FLAG_DONE_MELEE_AUTO_ATTACK),unsigned(PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS),unsigned(PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS),unsigned(PROC_FLAG_DONE_PERIODIC),unsigned(PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG)}){Unit u;u.area=area;u.player=player;if(capstone)u.auras.insert(830816);u.auras.insert(primary);u.auras.insert(830822);u.auras.insert(840822);SpellInfo info{kind};DamageInfo damage{amount};bool melee=kind==SPELL_DAMAGE_CLASS_MELEE&&(flags&PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS);bool ranged=kind==SPELL_DAMAGE_CLASS_RANGED&&(flags&(PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS|PROC_FLAG_DONE_PERIODIC));bool expected=area&&player&&capstone&&(primary==84864||primary==84865)&&phase==PROC_SPELL_PHASE_HIT&&amount&&!(flags&AUTO_ATTACK_PROC_FLAG_MASK)&&(melee||ranged);TriggerArea52MentalQuickness(&u,&info,flags,phase,&damage);assert(u.casts.size()==unsigned(expected));if(expected){assert(u.casts.back()==(melee?830822u:840822u));assert(!u.HasAura(melee?840822:830822));TriggerArea52MentalQuickness(&u,&info,flags,phase,&damage);assert(u.casts.size()==2);}}
Unit u;SpellInfo info;DamageInfo d;TriggerArea52MentalQuickness(nullptr,&info,0,2,&d);TriggerArea52MentalQuickness(&u,nullptr,0,2,&d);TriggerArea52MentalQuickness(&u,&info,0,2,nullptr);
}

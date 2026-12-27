#include <cassert>
#include <cstdint>
#include <set>
using uint32=std::uint32_t;enum{FORM_SHADOW=28};
struct AuraEffect;
struct Unit{bool player=true;std::set<unsigned>owned={999},foreign={49868};unsigned casts=0,resets=0;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetGUID()const{return 1;}void RemoveSpellCooldown(unsigned id){assert(id==49868||id==71167);++resets;}void CastSpell(Unit*target,unsigned id,bool triggered,void*,AuraEffect const*source,unsigned guid){assert(target==this&&triggered&&source&&guid==1&&(id==49868||id==71167));owned.insert(id);++casts;}void RemoveOwnedAura(unsigned id){owned.erase(id);}};using Player=Unit;
struct Manager{unsigned GetSpellTwinFor(unsigned spell,unsigned parent){assert(parent==15473);return spell;}}manager,*sSpellMgr=&manager;
struct AuraEffect{unsigned form=28;unsigned GetMiscValue()const{return form;}unsigned GetId()const{return 15473;}void Boost(Unit*target,bool apply)const{uint32 spellId=0,spellId2=0;switch(GetMiscValue()){@SHADOW@ default:break;}@TWIN@ Player*player=target->ToPlayer();if(apply){@APPLY@}else{@REMOVE@}}};
int main(){Unit p;AuraEffect form;form.Boost(&p,true);assert(p.owned==std::set<unsigned>({999,49868,71167})&&p.casts==2&&p.resets==2);form.Boost(&p,true);assert(p.owned.size()==3&&p.casts==4&&p.resets==4);form.Boost(&p,false);assert(p.owned==std::set<unsigned>{999}&&p.foreign==std::set<unsigned>{49868});form.Boost(&p,false);assert(p.owned==std::set<unsigned>{999});form.Boost(&p,true);assert(p.owned.size()==3);form.Boost(&p,false);p.player=false;form.Boost(&p,true);assert(p.casts==8&&p.resets==6);form.Boost(&p,false);assert(p.owned==std::set<unsigned>{999});form.form=0;form.Boost(&p,true);assert(p.owned==std::set<unsigned>{999});}

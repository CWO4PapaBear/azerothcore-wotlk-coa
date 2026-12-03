#include <list>
#include <array>
#include <climits>
struct AuraEffect{};using AuraEffectHandleModes=int;
constexpr int AURA_REMOVE_BY_EXPIRE=1,SPELL_AURA_PERIODIC_TRIGGER_SPELL=23;
struct DamageInfo{Unit* attacker;uint32 amount;uint32 GetDamage()const{return amount;}Unit* GetAttacker()const{return attacker;}};
struct ProcEventInfo{Player* actor;Unit* target;DamageInfo* damage;SpellInfo* spell=nullptr;Player* GetActor(){return actor;}Unit* GetActionTarget(){return target;}DamageInfo const* GetDamageInfo(){return damage;}SpellInfo const* GetSpellInfo(){return spell;}};
struct Application{int mode=AURA_REMOVE_BY_EXPIRE;int GetRemoveMode(){return mode;}};
struct Context{SpellInfo info{986163};SpellInfo const* GetSpellInfo(){return &info;}Unit* GetExplTargetUnit(){return target;}Player* caster;Unit* target;bool prevented=false,removed=false;void Remove(){removed=true;}Application app;Player* GetCaster(){return caster;}Unit* GetTarget(){return target;}void PreventDefaultAction(){prevented=true;}Application* GetTargetApplication(){return &app;}};
struct Parent:Context{bool _finished=false;
@spell_area52_steward_parent_Finish@
};
struct Bind:Context{std::uint64_t _damage=0,_playerDamage=0,_generation=0;
@aura_area52_steward_timebind_Begin@
@aura_area52_steward_timebind_Record@
@aura_area52_steward_timebind_End@
};
struct Bound:Context{
@aura_area52_steward_timebound_Tick@
};
struct Sync:Context{
@spell_area52_steward_synchronize_Select@
};
struct Motes:Context{
@aura_area52_arcane_motes_Proc@
};
struct Timing:Context{
@aura_area52_impeccable_timing_Tick@
@aura_area52_impeccable_timing_End@
};
void activate(Player& p){p.grants.insert(986162);p.AddAura(986162,&p);p.spells={8921,139,5143};Area52Steward::Synchronize(&p);}
int main(){
 for(uint32 root:{8921u,139u,5143u})manager.infos.emplace(root,SpellInfo{root});
 Player p(50),foreign(51);Unit target(52),npc(53),pet(54);units[52]=&target;activate(p);pet.controlled=&foreign;
 Bind bind;bind.caster=&p;bind.target=&target;bind.Begin(nullptr,0);DamageInfo d{&npc,1000};ProcEventInfo event{&p,&target,&d};bind.Record(event);d.attacker=&pet;d.amount=2000;bind.Record(event);assert(bind._damage==1000&&bind._playerDamage==2000);bind.End(nullptr,0);assert(p.customTick==300&&target.GetAura(986161,p.guid));assert(bind._damage==0&&bind._playerDamage==0);
 p.customTick=-1;bind.Begin(nullptr,0);d.amount=100;bind.Record(event);bind.Begin(nullptr,0);assert(bind._playerDamage==0);bind.Record(event);bind.app.mode=0;bind.End(nullptr,0);assert(p.customTick==-1);bind.app.mode=AURA_REMOVE_BY_EXPIRE;p.grants.clear();Area52Steward::Synchronize(&p);activate(p);bind.End(nullptr,0);assert(p.customTick==-1);
 bind.Begin(nullptr,0);d.amount=0;bind.Record(event);assert(bind._damage==0&&bind._playerDamage==0);d.amount=100;event.target=&npc;bind.Record(event);assert(bind._damage==0&&bind._playerDamage==0);
 Unit aligned(55),bound(56),wrong(57),empty(58);p.AddAura(986160,&aligned);p.AddAura(986161,&bound);foreign.AddAura(986160,&wrong);Sync sync;sync.caster=&p;std::list<WorldObject*> selection{&aligned,&bound,&wrong,&empty};sync.Select(selection);assert(selection.size()==2);p.grants.clear();sync.Select(selection);assert(selection.empty());activate(p);
 p.grants.insert(81389);Motes motes;motes.target=&p;SpellInfo parent{5143},child{7268};parent.effects.push_back({23,7268});manager.infos[5143]=parent;event={&p,&target,&d,&child};d.amount=100;auto count=[&]{return std::count(p.casts.begin(),p.casts.end(),81390);};auto start=count();for(int i=0;i<5;++i)motes.Proc(event);assert(count()==start+5);d.amount=0;motes.Proc(event);assert(count()==start+5);d.amount=100;event.actor=&foreign;motes.Proc(event);assert(count()==start+5);event.actor=&p;child.Id=999;motes.Proc(event);assert(count()==start+5);child.Id=44425;motes.Proc(event);assert(count()==start+6);
 std::array<std::pair<uint32,uint32>,13> missiles{{{5143,7268},{5144,7269},{5145,7270},{8416,8419},{8417,8418},{10211,10273},{10212,10274},{25345,25346},{27075,27076},{38699,38700},{38704,38703},{42843,42844},{42846,42845}}};
 manager.infos.clear();for(auto [root,hit]:missiles){SpellInfo info{root};info.effects.push_back({23,hit});manager.infos.emplace(root,info);}for(unsigned i=0;i+1<missiles.size();++i)manager.infos.at(missiles[i].first).next=&manager.infos.at(missiles[i+1].first);
 auto beforeRanks=count();for(auto [root,hit]:missiles){(void)root;child.Id=hit;event.actor=&p;d.amount=1;motes.Proc(event);}assert(count()==beforeRanks+13);
 for(auto cost:Area52Steward::Costs)for(uint32 stacks:{0u,20u}){Player zero(60);activate(zero);zero.energy=0;manager.infos[cost.Requires]=SpellInfo{cost.Requires};if(stacks)zero.AddAura(986166,&zero)->stacks=stacks;Parent cast;cast.caster=&zero;cast.target=&zero;cast.info.Id=cost.Spell;cast.Finish();assert(zero.energy==0&&zero.GetAura(986167,zero.guid)->duration==int32((stacks?20:1)*400));assert(!zero.HasAura(986166));auto waves=std::count(zero.casts.begin(),zero.casts.end(),986173);cast.Finish();assert(zero.energy==0&&std::count(zero.casts.begin(),zero.casts.end(),986173)==waves&&!zero.HasAura(986166));}
 {Player independent(70);activate(independent);independent.spells.insert(986164);independent.independent.insert(986164);independent.AddAura(986164,&independent);Bind retained;retained.caster=&independent;retained.target=&independent;retained.Begin(nullptr,0);DamageInfo hit{&npc,1000};ProcEventInfo taken{&foreign,&independent,&hit};retained.Record(taken);independent.grants.clear();Area52Steward::Synchronize(&independent);retained.End(nullptr,0);assert(independent.customTick==150&&independent.GetAura(986161,independent.guid));assert(Area52Steward::AlignHealingBonus(&independent,986161,986163));Bound periodic;periodic.caster=&independent;periodic.target=&independent;periodic.Tick(nullptr);assert(!periodic.prevented&&!periodic.removed);independent.independent.clear();independent.spells.erase(986164);periodic.Tick(nullptr);assert(periodic.prevented&&periodic.removed);}
 {Player deadCaster(71);activate(deadCaster);Unit livingAlly(72);units[72]=&livingAlly;deadCaster.AddAura(986164,&livingAlly);Bind pending;pending.caster=&deadCaster;pending.target=&livingAlly;pending.Begin(nullptr,0);DamageInfo hit{&npc,1000};ProcEventInfo taken{&foreign,&livingAlly,&hit};pending.Record(taken);deadCaster.alive=false;Area52Steward::Synchronize(&deadCaster);pending.End(nullptr,0);assert(deadCaster.customTick==150&&livingAlly.GetAura(986161,deadCaster.guid));Bound periodic;periodic.caster=&deadCaster;periodic.target=&livingAlly;periodic.Tick(nullptr);assert(!periodic.prevented&&!periodic.removed);deadCaster.alive=true;Area52Steward::Synchronize(&deadCaster);assert(!deadCaster.HasAura(986166));}
 Timing timing;timing.target=&p;p.grants.insert(944401);p.spells.insert(54488);p.AddAura(54488,&p);timing.Tick(nullptr);assert(p.HasAura(944403));auto readyCasts=std::count(p.casts.begin(),p.casts.end(),944403);for(int i=0;i<40;++i)timing.Tick(nullptr);assert(std::count(p.casts.begin(),p.casts.end(),944403)==readyCasts);p.AddAura(944402,&p);timing.Tick(nullptr);assert(!p.HasAura(944403));timing.End(nullptr,0);assert(p.HasAura(944402));p.RemoveAurasDueToSpell(944402,p.guid);p.spells.erase(54488);timing.Tick(nullptr);assert(!p.HasAura(944403));
}

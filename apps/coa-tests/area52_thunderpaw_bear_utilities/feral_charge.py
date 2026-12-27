from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent

def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
p=(root/'src/server/game/Entities/Player/Player.cpp').read_text();a=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();m=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();mh=(root/'src/server/game/Spells/SpellMgr.h').read_text();u=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();s=(root/'src/server/game/Spells/Spell.cpp').read_text();inc=(root/'src/server/coa/Area52CarnageAbilities.inc').read_text()
assert 'ApplyTargetedSpellModTrackingDamage(spellProto->Id, SPELLMOD_CRITICAL_CHANCE, crit_chance, nullptr, false, nullptr, victim)'in block(u,'float Unit::SpellDoneCritChance(')
assert 'ApplyTargetedSpellModTrackingDamage(spellId, op, basevalue, spell, temporaryPet, extraDamage, nullptr)'in block(p,'void Player::ApplySpellModTrackingDamage(')
cast=s[s.index('void Spell::cast(bool skipCheck)'):s.index('void Spell::handle_immediate()')];assert cast.index('HandleLaunchPhase();')<cast.index('handle_immediate();')<cast.index('CallScriptAfterCastHandlers();')
launch=block(s,'void Spell::HandleLaunchPhase()');assert 'for (std::list<TargetInfo>::iterator'in launch and 'DoAllEffectOnLaunchTarget(target, multiplier);'in launch and 'DoAllEffectOnTarget'not in launch.replace('DoAllEffectOnLaunchTarget','')
assert 'SpellDoneCritChance(unit,'in block(s,'void Spell::DoAllEffectOnLaunchTarget(')
assert 'meleeSpell->cast(true);'in block(u,'void Unit::AttackerStateUpdate(')
classcode=block(inc,'class spell_area52_feral_charge_critical')
assert 'AfterCast += SpellCastFn(spell_area52_feral_charge_critical::HandleAfterCast);'in classcode
assert 'RegisterSpellScript(spell_area52_feral_charge_critical);'in(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text()
rows=json.loads((here/'feral-charge-crit-records.json').read_text())
for id,amount in [('949379',30),('949380',10)]:
 f=rows[id]['fields'];assert f[71]==6 and f[95]==107 and f[110]==7 and f[80]+f[74]==amount and f[36]==0 and f[34]==0 and f[40]==28
checks=r'''
#include <cassert>
#include <initializer_list>
using uint32=unsigned;
enum{SPELLMOD_CRITICAL_CHANCE=7,FORM_BEAR=5,FORM_DIREBEAR=8,FORM_CAT=1};
struct Player;
struct Unit{Player*player=nullptr;Player*ToPlayer(){return player;}};
namespace AscensionFreePick{bool Applies(Player const*);}
struct Info{unsigned Id=16979;};
struct Spell{Player*owner=nullptr;Info info{};bool triggered=false;Player*GetCaster(){return owner;}Info const*GetSpellInfo(){return &info;}bool IsTriggered(){return triggered;}};
struct Aura{unsigned caster=1;unsigned GetCasterGUID(){return caster;}};
struct SpellModifier{unsigned spellId=949379,op=7;Aura*ownerAura=nullptr;};
struct Player:Unit{bool area=true,active=true;unsigned form=5,guid=1,casts=0;Spell*m_spellModTakingSpell=nullptr;Player(){player=this;}unsigned GetGUID(){return guid;}bool HasActiveSpell(unsigned id){return id==16979&&active;}unsigned GetShapeshiftForm(){return form;}void CastSpell(Player*target,unsigned id,bool triggered){assert(target==this&&id==949379&&triggered);++casts;}bool Eligible(Info const*spellInfo,SpellModifier*mod,Spell*spell){@GUARD@ return true;}};
namespace AscensionFreePick{bool Enabled(){return true;}bool Applies(Player const*p){return p&&p->area;}}
struct Script{Unit*owner=nullptr;Spell*spell=nullptr;Unit*GetCaster(){return owner;}Info const*GetSpellInfo(){return spell->GetSpellInfo();}Spell*GetSpell(){return spell;}@CAST@};
int main(){Player owner,foreign;Aura aura;SpellModifier mod{949379,7,&aura};Spell spell{&owner,{33878},false};assert(owner.Eligible(&spell.info,&mod,&spell));owner.m_spellModTakingSpell=&spell;assert(owner.Eligible(&spell.info,&mod,nullptr));owner.m_spellModTakingSpell=nullptr;assert(!owner.Eligible(&spell.info,&mod,nullptr));spell.info.Id=900001;assert(owner.Eligible(&spell.info,&mod,&spell));spell.owner=&foreign;assert(!owner.Eligible(&spell.info,&mod,&spell));spell.owner=&owner;spell.triggered=true;assert(!owner.Eligible(&spell.info,&mod,&spell));spell.triggered=false;for(unsigned form:{0u,1u,5u,8u}){owner.form=form;assert(owner.Eligible(&spell.info,&mod,&spell)==(form==5||form==8));}owner.form=5;owner.active=false;assert(!owner.Eligible(&spell.info,&mod,&spell));owner.active=true;aura.caster=2;assert(!owner.Eligible(&spell.info,&mod,&spell));aura.caster=1;mod.ownerAura=nullptr;assert(!owner.Eligible(&spell.info,&mod,&spell));mod.ownerAura=&aura;owner.area=false;assert(owner.Eligible(&spell.info,&mod,nullptr));owner.area=true;spell.info.Id=16979;Script script{&owner,&spell};script.HandleAfterCast();assert(owner.casts==1);spell.triggered=true;script.HandleAfterCast();assert(owner.casts==1);spell.triggered=false;owner.form=1;script.HandleAfterCast();assert(owner.casts==1);owner.form=8;script.HandleAfterCast();assert(owner.casts==2);owner.active=false;script.HandleAfterCast();assert(owner.casts==2);owner.active=true;owner.area=false;script.HandleAfterCast();assert(owner.casts==2);owner.area=true;Unit npc;script.owner=&npc;script.HandleAfterCast();assert(owner.casts==2);}
'''.replace('@GUARD@',block(p,'    if (mod->spellId == 949379 && AscensionFreePick::Applies(this))')).replace('@CAST@',block(classcode,'    void HandleAfterCast()'))
proc=r'''
#include <cassert>
#include <set>
#include <initializer_list>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using TimePoint=int;
#define ASSERT assert
@ENUMS@
constexpr unsigned SPELLMOD_CHARGES=4,SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=1;
struct Player;struct Aura;
struct Unit{Player*player=nullptr;Player*ToPlayer(){return player;}Player*GetSpellModOwner(){return player;}};
struct SpellInfo{unsigned Id=949379,ProcCharges=0,attributes=0;bool HasAttribute(unsigned mask)const{return attributes&mask;}};
struct SpellProcEntry{unsigned ProcFlags=0,SpellTypeMask=0,SpellPhaseMask=0,HitMask=0,AttributesMask=0,Charges=0;float Chance=0;};
struct Spell{std::set<Aura*>m_appliedMods{};};
struct SpellModifier{Aura*ownerAura=nullptr;};
struct Player:Unit{bool area=true;Player(){player=this;}void ApplySpellMod(unsigned,unsigned,unsigned&){}void ApplyModToSpell(SpellModifier*,Spell*);};
namespace AscensionFreePick{bool Enabled(){return true;}bool Applies(Player const*p){return p&&p->area;}}
struct Manager{SpellInfo info{};SpellInfo const*GetSpellInfo(unsigned id)const{return id==949379?&info:nullptr;}SpellProcEntry const*GetSpellProcEntryForActor(unsigned spellId,Player const*actor)const{@ENTRY@ return nullptr;}};Manager manager;Manager*sSpellMgr=&manager;
struct ProcEventInfo{Spell*spell=nullptr;SpellInfo*info=nullptr;unsigned type=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS,phase=PROC_SPELL_PHASE_HIT,hit=PROC_HIT_NORMAL,kind=PROC_SPELL_TYPE_DAMAGE;Spell const*GetProcSpell(){return spell;}SpellInfo const*GetSpellInfo(){return info;}unsigned GetTypeMask(){return type;}unsigned GetSpellPhaseMask(){return phase;}unsigned GetHitMask(){return hit;}unsigned GetSpellTypeMask(){return kind;}};
struct AuraApplication{};
struct Aura{Unit*owner=nullptr;SpellInfo*m_spellInfo=nullptr;uint8 m_procCharges=1;bool removed=false;unsigned updates=0,cooldowns=0;unsigned GetId()const{return m_spellInfo->Id;}Unit*GetCaster()const{return owner;}bool IsUsingCharges()const{return true;}uint8 GetCharges()const{return m_procCharges;}void SetNeedClientUpdateForTargets(){++updates;}bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return true;}void AddProcCooldown(SpellProcEntry const*,int){++cooldowns;}void Remove(){removed=true;}void ModStackAmount(int){assert(false);}uint8 CalcMaxCharges(Unit*)const;void PrepareProcToTrigger(AuraApplication*,ProcEventInfo&,TimePoint);void ConsumeProcCharges(SpellProcEntry const*);unsigned Req(SpellProcEntry const*procEntry,ProcEventInfo&eventInfo)const{@REQ@ return 1;}};
@CALC@
@APPLY@
@PREPARE@
@CONSUME@
bool Masks(SpellProcEntry const&procEntry,ProcEventInfo&eventInfo){
@TYPE@
@KIND@
@PHASE@
@HIT@
 return true;
}
int main(){Player owner;Aura aura{&owner,&manager.info,1,false,0,0};Spell spell;SpellModifier modifier{&aura};auto*entry=manager.GetSpellProcEntryForActor(949379,&owner);assert(entry&&entry->Charges==1&&entry->Chance==100&&entry->AttributesMask==PROC_ATTR_REQ_SPELLMOD);assert(aura.CalcMaxCharges(&owner)==1);owner.area=false;assert(!manager.GetSpellProcEntryForActor(949379,&owner));assert(aura.CalcMaxCharges(&owner)==0);owner.area=true;ProcEventInfo event{&spell,&manager.info};assert(!aura.Req(entry,event));owner.ApplyModToSpell(&modifier,&spell);assert(aura.Req(entry,event));for(unsigned hit:{unsigned(PROC_HIT_NORMAL),unsigned(PROC_HIT_CRITICAL),unsigned(PROC_HIT_ABSORB)}){event.hit=hit;assert(Masks(*entry,event));}for(unsigned hit:{unsigned(PROC_HIT_MISS),unsigned(PROC_HIT_DODGE),unsigned(PROC_HIT_PARRY),unsigned(PROC_HIT_IMMUNE),0u}){event.hit=hit;assert(!Masks(*entry,event));}event.hit=PROC_HIT_NORMAL;event.type=PROC_FLAG_DONE_MELEE_AUTO_ATTACK;assert(!Masks(*entry,event));event.type=PROC_FLAG_DONE_PERIODIC;assert(!Masks(*entry,event));event.type=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS;event.phase=PROC_SPELL_PHASE_CAST;assert(!Masks(*entry,event));event.phase=PROC_SPELL_PHASE_HIT;event.kind=PROC_SPELL_TYPE_HEAL;assert(!Masks(*entry,event));event.kind=PROC_SPELL_TYPE_DAMAGE;assert(Masks(*entry,event));AuraApplication application;aura.PrepareProcToTrigger(&application,event,0);assert(aura.m_procCharges==0&&aura.updates==1&&aura.cooldowns==1);aura.ConsumeProcCharges(entry);assert(aura.removed);Spell second;owner.ApplyModToSpell(&modifier,&second);assert(second.m_appliedMods.empty());}
'''
proc=proc.replace('@ENUMS@','\n'.join(block(mh,key)+';'for key in ['enum ProcFlags\n','enum ProcFlagsSpellType','enum ProcFlagsSpellPhase','enum ProcFlagsHit','enum ProcAttributes']))
for key,value in [('ENTRY',block(m,'    if (AscensionFreePick::Applies(actor) && spellId == 949379 && GetSpellInfo(spellId))')),('REQ',a[a.index('    bool const area52Clearcasting = GetId() == 12536'):a.index('\n    // do checks using conditions table',a.index('    bool const area52Clearcasting = GetId() == 12536'))]),('CALC',block(a,'uint8 Aura::CalcMaxCharges(')),('APPLY',block(p,'void Player::ApplyModToSpell(')),('PREPARE',block(a,'void Aura::PrepareProcToTrigger(')),('CONSUME',block(a,'void Aura::ConsumeProcCharges(')),('TYPE','    if (!(eventInfo.GetTypeMask() & procEntry.ProcFlags))\n        return false;'),('KIND',block(m,'    if (eventInfo.GetTypeMask() & (SPELL_PROC_FLAG_MASK | PERIODIC_PROC_FLAG_MASK))')),('PHASE',block(m,'    if (eventInfo.GetTypeMask() & REQ_SPELL_PHASE_PROC_FLAG_MASK)')),('HIT',block(m,'    if ((eventInfo.GetTypeMask() & TAKEN_HIT_PROC_FLAG_MASK)'))]:proc=proc.replace('@'+key+'@',value)
producer=block(u,'void Unit::ProcSkillsAndAuras(')
start=producer.index('        uint32 spellTypeMask = 0;');finish=producer.index('        actor->TriggerAurasProcOnEvent(',start)
classification=producer[start:finish]
classes="struct DamageInfo{unsigned damage=0,absorb=0;unsigned GetDamage(){return damage;}unsigned GetAbsorb(){return absorb;}};struct HealInfo{unsigned heal=0;unsigned GetHeal(){return heal;}};unsigned Classify(unsigned procPhase,DamageInfo*damageInfo,HealInfo*healInfo,SpellInfo const*procSpellInfo){"+classification+"return spellTypeMask;}\n"
proc=proc.replace('int main(){Player owner;',classes+'int main(){Player owner;')
proc=proc.replace('event.kind=PROC_SPELL_TYPE_DAMAGE;assert(Masks(*entry,event));','event.kind=PROC_SPELL_TYPE_DAMAGE;assert(Masks(*entry,event));DamageInfo absorbed{0,100};DamageInfo zero{0,0};DamageInfo damage{1,0};event.kind=Classify(PROC_SPELL_PHASE_HIT,&absorbed,nullptr,&manager.info);assert(Masks(*entry,event));event.kind=Classify(PROC_SPELL_PHASE_HIT,&zero,nullptr,&manager.info);assert(!Masks(*entry,event));event.kind=Classify(PROC_SPELL_PHASE_HIT,&damage,nullptr,&manager.info);assert(Masks(*entry,event));')
with tempfile.TemporaryDirectory()as d:
 for name,code in [('dispatch',checks),('charges',proc)]:
  path=Path(d);(path/(name+'.cpp')).write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/(name+'.cpp')),'-o',str(path/name)],check=True);subprocess.run([str(path/name)],check=True)
print('PASS native FeralCharge successful AfterCast handler and actor/form/ownership/replacement-context guard; native actor entry/CalcMaxCharges/ApplyModToSpell/REQ_SPELLMOD/masks/Prepare/Consume one charge. Native launch-before-hit and queued Maul caller source guards execute; canonical amount/arithmetic, all37 native masks and aura duration persistence are separate explicit gates. Storage and unrelated script callbacks are neutral adapters.')

subprocess.run(['python3',str(here/'charge_lifetime.py')],check=True)

#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <list>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;using TimePoint=unsigned;
constexpr unsigned MAX_SPELLMOD=50,AURA_REMOVE_BY_EXPIRE=0,SPELLFAMILY_MAGE=3,SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=1,PROC_ATTR_USE_STACKS_FOR_CHARGES=1;
#define ASSERT(x) assert(x)
bool roll_chance_i(int){assert(false);return false;}
struct SpellInfo{unsigned Id=635,SpellFamilyName=10,SpellIconID=0,ProcCharges=0,SpellFamilyFlags=1;bool exempt=false;bool HasAttribute(unsigned)const{return exempt;}};
struct Player;struct Spell;struct AuraEffect{int GetAmount()const{return 0;}};struct AuraApplication;struct ProcEventInfo;
struct Aura{unsigned id=31834,m_procCharges=1,stacks=1;bool removed=false,prepare=true;Player*caster=nullptr;SpellInfo info;bool IsUsingCharges()const{return true;}unsigned GetCharges()const{return m_procCharges;}unsigned GetStackAmount()const{return stacks;}unsigned GetId()const{return id;}SpellInfo const*GetSpellInfo()const{return &info;}AuraEffect*GetEffect(unsigned){return nullptr;}bool DropCharge(unsigned){assert(m_procCharges);--m_procCharges;removed=!m_procCharges;return removed;}Player*GetCaster()const{return caster;}bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return prepare;}void SetNeedClientUpdateForTargets(){}void AddProcCooldown(void const*,TimePoint){}void ModStackAmount(int n){stacks+=n;if(!stacks)removed=true;}void Remove(){removed=true;}void PrepareProcToTrigger(AuraApplication*,ProcEventInfo&,TimePoint);void ConsumeProcCharges(struct SpellProcEntry const*);};
struct SpellModifier{unsigned spellId=31834;Aura*ownerAura;unsigned mask=1;};
struct Spell{using UsedSpellMods=std::set<Aura*>;UsedSpellMods m_appliedMods;SpellInfo const*m_spellInfo;};
struct Player{using SpellModContainer=std::vector<SpellModifier*>;std::array<SpellModContainer,MAX_SPELLMOD>m_spellMods;bool realm=true;unsigned guid=7,calls=0;Aura*current=nullptr;std::list<Aura>pool;Player*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}Aura*GetAura(unsigned id,unsigned caster){return id==31834&&caster==guid&&current&&!current->removed?current:nullptr;}AuraEffect*GetAuraEffectDummy(unsigned){return nullptr;}void CastSpell(Player*t,unsigned id,bool,void*,AuraEffect const*){assert(t==this&&id==31834);pool.emplace_back();current=&pool.back();current->caster=this;current->info.Id=31834;++calls;}void ApplyModToSpell(SpellModifier*,Spell*);void RemoveSpellMods(Spell*);void RestoreSpellMods(Spell*,uint32,Aura*);};
namespace AscensionFreePick{bool Applies(Player const*p){return p&&p->realm;}bool Enabled(){return true;}}
bool Applies(Player const*p){return AscensionFreePick::Applies(p);}
struct SpellProcEntry{unsigned AttributesMask=0;};
struct Manager{SpellProcEntry proc;SpellProcEntry const*GetSpellProcEntryForActor(unsigned id,Player*)const{return id==31834?nullptr:&proc;}}manager,*sSpellMgr=&manager;
struct AuraApplication{};
struct ProcEventInfo{Spell const*cast;SpellInfo const*GetSpellInfo()const{return cast?cast->m_spellInfo:nullptr;}Spell const*GetProcSpell()const{return cast;}};
@PLAYER@
@CHARGES@
struct Grace{Player*owner;bool prevented=false;Player*GetTarget(){return owner;}void PreventDefaultAction(){prevented=true;}@GRACE@};
int main(){SpellInfo helper;auto correction=@CORRECTION@;correction(&helper);assert(helper.ProcCharges==1);Player owner;Grace grace{&owner};AuraEffect effect;SpellInfo info;Spell cast{{},&info};ProcEventInfo event{&cast};
for(bool oldApplied:{false,true}){owner.current=nullptr;owner.pool.clear();owner.m_spellMods={};owner.CastSpell(&owner,31834,true,nullptr,&effect);Aura*old=owner.current;Aura unrelated;unrelated.id=999;SpellModifier previous{31834,old},other{999,&unrelated};owner.m_spellMods[0]={&previous};owner.m_spellMods[1]={&other};cast.m_appliedMods.clear();if(oldApplied)owner.ApplyModToSpell(&previous,&cast);owner.ApplyModToSpell(&other,&cast);grace.Handle(&effect,event);assert(grace.prevented&&owner.current!=old&&owner.current->GetCharges()==1);assert(old->removed==oldApplied&&!cast.m_appliedMods.contains(old)&&cast.m_appliedMods.contains(&unrelated));owner.RemoveSpellMods(&cast);assert(!owner.current->removed&&owner.current->GetCharges()==1);SpellModifier next{31834,owner.current};owner.m_spellMods[0]={&next};cast.m_appliedMods.clear();owner.ApplyModToSpell(&next,&cast);owner.ApplyModToSpell(&next,&cast);assert(cast.m_appliedMods.size()==1);owner.RestoreSpellMods(&cast,0,nullptr);owner.RemoveSpellMods(&cast);assert(!owner.current->removed);owner.ApplyModToSpell(&next,&cast);owner.RemoveSpellMods(&cast);assert(owner.current->removed);}
owner.realm=false;unsigned calls=owner.calls;grace.Handle(&effect,event);assert(owner.calls==calls);owner.realm=true;
for(unsigned id:{63731u,63735u,63734u})for(unsigned stacks:{1u,2u,3u})for(bool exempt:{false,true}){Aura aura;aura.id=id;aura.stacks=stacks;aura.caster=&owner;AuraApplication app;info.exempt=exempt;aura.PrepareProcToTrigger(&app,event,0);assert(aura.GetCharges()==unsigned(exempt));aura.ConsumeProcCharges(&manager.proc);assert(aura.removed==!exempt);}
}

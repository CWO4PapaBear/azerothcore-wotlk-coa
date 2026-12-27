#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using uint8=std::uint8_t;
@ENUMS@
struct Unit;using Player=Unit;struct Item{};
struct WorldObject{virtual~WorldObject()=default;virtual Unit const*ToUnit()const{return nullptr;}};
struct Unit:WorldObject{bool area=true,friendly=true;unsigned guid=1;Unit*ToPlayer(){return this;}Unit const*ToUnit()const override{return this;}bool IsFriendlyTo(Unit const*u)const{return u->friendly;}bool _IsValidAssistTarget(Unit const*u,void const*)const{return u->friendly;}bool _IsValidAttackTarget(Unit const*u,void const*)const{return !u->friendly;}bool IsInPartyWith(Unit const*)const{return true;}bool IsInRaidWith(Unit const*)const{return true;}unsigned GetGUID()const{return guid;}unsigned GetCritterGUID()const{return 0;}bool IsOnVehicle(Unit const*)const{return false;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{return(id==988?527:id)==root;}};
namespace AscensionFreePick{bool Applies(Unit const*player){return player&&player->area;}}
struct SpellImplicitTargetInfo{unsigned target;struct Row{unsigned object,reference,check;};Row Get()const{@DESCRIPTORS@ assert(false);return{};}unsigned GetTarget()const{return target;}unsigned GetObjectType()const{return Get().object;}unsigned GetReferenceType()const{return Get().reference;}unsigned GetCheckType()const{return Get().check;}unsigned GetExplicitTargetMask(bool&,bool&)const;};
@MASK@
struct SpellInfo{unsigned Id=527,descriptor=25;unsigned GetExplicitTargetMask()const{bool source=false,dest=false;return SpellImplicitTargetInfo{descriptor}.GetExplicitTargetMask(source,dest);}SpellCastResult CheckExplicitTarget(Unit const*,WorldObject const*,Item const*)const;};
@EXPLICIT@
struct Spell{Unit*m_caster;struct Targets{Unit*target;Unit*GetUnitTarget(){return target;}}m_targets;SpellInfo const*m_spellInfo;SpellCastResult Check(){auto traceStanceCast=[](SpellCastResult result,unsigned){return result;};(void)traceStanceCast;auto result=m_spellInfo->CheckExplicitTarget(m_caster,m_targets.target,nullptr);if(result!=SPELL_CAST_OK)return result;
@GUARD@
return SPELL_CAST_OK;}};
void Run(unsigned id,unsigned descriptor){Unit caster,target;SpellInfo info{id,descriptor};Spell spell{&caster,{&target},&info};for(bool area:{false,true}){caster.area=area;target.friendly=true;assert(spell.Check()==SPELL_CAST_OK);spell.m_targets.target=&caster;assert(spell.Check()==SPELL_CAST_OK);spell.m_targets.target=&target;target.friendly=false;bool reject=area||id==4987;assert(spell.Check()==(reject?SPELL_FAILED_BAD_TARGETS:SPELL_CAST_OK));spell.m_targets.target=nullptr;assert(spell.Check()==SPELL_FAILED_BAD_TARGETS);spell.m_targets.target=&target;}}
int main(){@CASES@}

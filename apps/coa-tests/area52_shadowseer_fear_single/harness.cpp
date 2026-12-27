
#include <cassert>
#include <list>
#include <map>
#include <vector>
#include <cstdint>
using uint32=std::uint32_t;
#define ASSERT assert
constexpr uint32 SPELL_ATTR5_LIMIT_N=@MASK@;
constexpr int SPELL_AURA_CONTROL_VEHICLE=236;
enum SpellSpecificType{SPELL_SPECIFIC_NORMAL,SPELL_SPECIFIC_JUDGEMENT,SPELL_SPECIFIC_MAGE_POLYMORPH};
struct SpellInfo{unsigned Id,AttributesEx5,root;bool IsSingleTarget()const;bool IsRankOf(SpellInfo const*o)const{return root==o->root;}SpellSpecificType GetSpellSpecific()const{return SPELL_SPECIFIC_NORMAL;}};
struct Unit;struct Aura
{
 SpellInfo*info;Unit*caster;bool removed=false,single=false;SpellInfo const*GetSpellInfo()const{return info;}unsigned GetId()const{return info->Id;}bool HasEffectType(int)const{return false;}bool IsSingleTargetWith(Aura const*)const;bool IsRemoved()const{return removed;}bool IsSingleTarget()const{return single;}void SetIsSingleTarget(bool v){single=v;}unsigned GetCasterGUID()const;Unit*GetCaster()const{return caster;}void Remove();
};
using UnitAura=Aura;
struct Unit
{
 using AuraList=std::list<Aura*>;using AuraMap=std::multimap<unsigned,Aura*>;bool HasAura(unsigned)const{return false;}bool m_cleanupDone=false;AuraMap m_ownedAuras;AuraList list;void _AddAura(UnitAura*,Unit*);void _RemoveNoStackAurasDueToAura(Aura*,bool){}bool IsInWorld(){return true;}bool IsDuringRemoveFromWorld(){return false;}unsigned GetGUID(){return 1;}Unit*ToPlayer(){return this;}AuraList&GetSingleCastAuras(){return list;}
};
unsigned Aura::GetCasterGUID()const{return caster->GetGUID();}void Aura::Remove(){removed=true;caster->list.remove(this);}
namespace AscensionFreePick{bool Applies(Unit* player){return player!=nullptr;}}
@NATIVE@
int main()
{
 std::vector<SpellInfo>ranks={@ROWS@};
 for (auto&first:ranks)for (auto&second:ranks)
 {
  Unit caster,otherCaster,a,b,c;SpellInfo unrelated{116,0,116};
  Aura old{&first,&caster},fresh{&second,&caster},foreign{&first,&otherCaster},other{&unrelated,&caster};
  assert(first.IsSingleTarget()&&second.IsSingleTarget()&&!unrelated.IsSingleTarget());
  a._AddAura(&old,&caster);c._AddAura(&foreign,&otherCaster);a._AddAura(&other,&caster);b._AddAura(&fresh,&caster);
  assert(old.removed&&!fresh.removed&&!foreign.removed&&!other.removed&&caster.list.size()==1&&otherCaster.list.size()==1);
  caster.list.clear();b._AddAura(&fresh,&caster);assert(!fresh.removed&&caster.list.size()==1);
  Aura rejected{&first,&caster};rejected.removed=true;b._AddAura(&rejected,&caster);assert(caster.list.size()==1);
 }
}

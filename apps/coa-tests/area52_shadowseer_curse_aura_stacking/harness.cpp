#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
using int32=std::int32_t;using uint8=std::uint8_t;using uint32=std::uint32_t;
@CONSTANTS@
constexpr unsigned MAX_SPELL_EFFECTS=3,UNIT_AURA_TYPE=0,DYNOBJ_AURA_TYPE=1;
struct SpellInfo{SpellSpecificType _spellSpecific=SPELL_SPECIFIC_NORMAL;unsigned Dispel=0,Id=0,attrs=0,attrs3=0,SpellFamilyName=5;std::array<unsigned,3>SpellFamilyFlags{};SpellInfo const*root=nullptr;struct Effect{unsigned TriggerSpell=0,ApplyAuraName=0;bool IsTargetingArea()const{return false;}};std::array<Effect,3>Effects;SpellInfo const*GetFirstRankSpell()const{return root?root:this;}bool IsRankOf(SpellInfo const*)const;bool IsDifferentRankOf(SpellInfo const*)const;bool IsMultiSlotAura()const;bool IsPassive()const{return attrs&SPELL_ATTR0_PASSIVE;}bool HasAttribute(unsigned flag)const{return flag==SPELL_ATTR3_DOT_STACKING_RULE?bool(attrs3&flag):false;}bool HasAura(unsigned type)const{for(auto const&e:Effects)if(e.ApplyAuraName==type)return true;return false;}SpellSpecificType LoadSpellSpecific()const;SpellSpecificType GetSpellSpecific()const;bool IsAuraExclusiveBySpecificWith(SpellInfo const*)const;bool IsAuraExclusiveBySpecificPerCasterWith(SpellInfo const*)const;bool IsChanneled()const{return false;}};
namespace AscensionFreePick{bool Enabled(){return true;}}
struct Guid{unsigned value=0;bool IsEmpty()const{return !value;}explicit operator bool()const{return value;}bool operator==(Guid const&)const=default;};
struct Vehicle{void*GetPassenger(unsigned){assert(false);return nullptr;}unsigned GetAvailableSeatCount(){assert(false);return 0;}};
struct Aura;struct Application{Aura*GetBase()const{return nullptr;}};struct Owner{Owner*ToUnit(){return this;}Vehicle*GetVehicleKit(){return nullptr;}bool HasAura(unsigned)const{return false;}std::map<unsigned,Application*>const&GetAppliedAuras()const{static std::map<unsigned,Application*>empty;return empty;}};using Unit=Owner;
struct AuraEffect{int GetAmount()const{return 0;}};
struct Aura{SpellInfo const*m_spellInfo;unsigned caster=1;Guid m_castItemGuid;SpellInfo const*GetSpellInfo()const{return m_spellInfo;}unsigned GetId()const{return m_spellInfo->Id;}unsigned GetCasterGUID()const{return caster;}unsigned GetType()const{return UNIT_AURA_TYPE;}bool IsPassive()const{return m_spellInfo->IsPassive();}Guid GetCastItemGUID()const{return m_castItemGuid;}bool IsArea()const{return false;}bool AscensionSharesSpecificSlot(Aura const*)const;Owner const*GetCaster()const{static Owner caster;return &caster;}Owner*GetOwner()const{static Owner owner;return &owner;}AuraEffect*GetEffect(unsigned)const{return nullptr;}bool CanStackWith(Aura const*)const;};
int TrackedResourceType(SpellInfo const*){return 0;}
struct Manager{unsigned CheckSpellGroupStackRules(SpellInfo const*a,SpellInfo const*b)const{return a->GetFirstRankSpell()->Id==1490&&b->GetFirstRankSpell()->Id==1490?SPELL_GROUP_STACK_RULE_EXCLUSIVE_SAME_EFFECT:SPELL_GROUP_STACK_RULE_DEFAULT;}}manager,*sSpellMgr=&manager;
@FUNCTIONS@
int main(){std::map<unsigned,SpellInfo>rows;@SETUP@ for(auto const&[id,left]:rows)for(auto const&[otherId,right]:rows){(void)id;(void)otherId;Aura a{&left,1,{}},b{&right,1,{}};assert(a.CanStackWith(&a));assert(!a.CanStackWith(&b)&&!b.CanStackWith(&a));b.caster=2;assert(!a.CanStackWith(&b)&&!b.CanStackWith(&a));}SpellInfo other;other.Id=9999;other._spellSpecific=other.LoadSpellSpecific();Aura a{&rows.at(1490),1,{}},b{&other,1,{}};assert(a.CanStackWith(&b)&&b.CanStackWith(&a));other.Dispel=2;other._spellSpecific=other.LoadSpellSpecific();assert(other._spellSpecific==SPELL_SPECIFIC_CURSE);assert(!a.CanStackWith(&b)&&!b.CanStackWith(&a));b.caster=2;assert(a.CanStackWith(&b)&&b.CanStackWith(&a));}

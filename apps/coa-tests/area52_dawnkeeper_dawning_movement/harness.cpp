#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using AuraType=unsigned;using SpellImplicitTargetInfo=unsigned;
constexpr unsigned EFFECT_0=0,TARGET_UNIT_CASTER=1,MAX_SPELLMOD=50,SPELL_AURA_313=313,SPELL_EFFECT_APPLY_AURA=6,UNIT_STATE_CASTING=1,CURRENT_GENERIC_SPELL=0,CURRENT_CHANNELED_SPELL=1,SPELL_STATE_FINISHED=2,AURA_REMOVE_BY_EXPIRE=0;
@CONSTANTS@
bool roll_chance_i(int){assert(false);return false;}
template<class T,class U>void AddPct(T&n,U p){n+=n*p/100;}
struct flag96{unsigned a=0,b=0,c=0;unsigned operator[](unsigned i)const{return i==0?a:i==1?b:c;}explicit operator bool()const{return a||b||c;}flag96 operator&(flag96 const&o)const{return {a&o.a,b&o.b,c&o.c};}};
struct SpellInfo{unsigned Id=0,root=0,SpellFamilyName=0,SchoolMask=0;flag96 SpellFamilyFlags;bool channel=false;unsigned SpellIconID=0;struct Effect{unsigned Effect=0,ApplyAuraName=0,TargetA=0;flag96 SpellClassMask;};Effect Effects[3]{};bool IsAffected(uint32,flag96 const&)const;bool IsChanneled()const{return channel;}bool IsPositive()const{return true;}bool IsActionAllowedChannel()const{return false;}};
@AFFECTED@
struct Unit;using Player=Unit;struct AuraEffect;struct Spell;
struct Aura{unsigned id=854149,charges=1;bool removed=false;SpellInfo info;bool IsUsingCharges()const{return true;}unsigned GetCharges()const{return charges;}unsigned GetStackAmount()const{return 1;}SpellInfo const*GetSpellInfo()const{return &info;}AuraEffect const*GetEffect(unsigned)const{return nullptr;}bool DropCharge(unsigned){assert(charges);--charges;removed=!charges;return removed;}};
struct SpellModifier{unsigned spellId=854149;Aura*ownerAura=nullptr;flag96 mask{512,0,0};};
struct AuraEffect{unsigned type=313;int amount=35;flag96 mask{512,0,0};bool IsAffectedOnSpell(SpellInfo const*s)const{return s->IsAffected(6,mask);}int GetAmount()const{return amount;}};
struct Spell{using UsedSpellMods=std::set<Aura*>;UsedSpellMods m_appliedMods;SpellInfo const*m_spellInfo=nullptr;unsigned state=0;unsigned getState()const{return state;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}bool IsChannelActive()const{return true;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;using SpellModContainer=std::vector<SpellModifier*>;unsigned health=100,maximum=100,klass=0;bool realm=true,casting=true;std::set<unsigned>auras;AuraEffectList movement;std::array<Spell*,2>m_currentSpells{};std::array<SpellModContainer,MAX_SPELLMOD>m_spellMods;AuraEffect dawn;Unit const*ToPlayer()const{return this;}Unit*ToPlayer(){return this;}bool IsPlayer()const{return true;}unsigned getClass()const{return klass;}bool HasAura(unsigned id)const{return auras.contains(id);}Aura const*GetAura(unsigned)const{return nullptr;}AuraEffect const*GetAuraEffect(unsigned id,unsigned)const{return id==979164&&auras.contains(id)?&dawn:nullptr;}AuraEffect*GetAuraEffectDummy(unsigned)const{return nullptr;}bool HasManastormMovementGrace()const{return false;}bool HasFormLandingGrace()const{return false;}bool HasUnitState(unsigned)const{return casting;}AuraEffectList const&GetAuraEffectsByType(unsigned)const{return movement;}bool HealthBelowPct(unsigned n)const{return health*100<maximum*n;}bool CanCastSpellWhileMoving(SpellInfo const*)const;bool HasAuraTypeWithAffectMask(AuraType,SpellInfo const*)const;bool IsMovementPreventedByCasting()const;void ApplyModToSpell(SpellModifier*,Spell*);void RemoveSpellMods(Spell*);void RestoreSpellMods(Spell*,uint32,Aura*);float LowHealth(Unit*victim,SpellInfo const*spellProto,float heal);};
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->realm;}}
namespace Area52MysticRealm{bool profile=true;bool UsesFreePickEngine(){return profile;}}
namespace Area52DragonReview{bool BurningRushAllowsMovement(bool,bool,unsigned){return false;}}
struct Manager{std::map<unsigned,SpellInfo>rows;unsigned GetSpellTwinSource(unsigned id)const{return id;}unsigned GetFirstSpellInChain(unsigned id)const{return rows.at(id).root;}void const*GetSpellProcEntryForActor(unsigned,Unit const*)const{return nullptr;}}manager,*sSpellMgr=&manager;
float Unit::LowHealth(Unit*victim,SpellInfo const*spellProto,float heal){@WEAK@return heal;}
@NATIVE@
void Metadata(SpellInfo*spellInfo){switch(spellInfo->Id){@METADATA@default:break;}}
int main(){@SETUP@
SpellInfo helper;helper.Id=854149;Metadata(&helper);assert(helper.Effects[0].TargetA==1&&helper.Effects[0].Effect==6&&helper.Effects[0].ApplyAuraName==313&&helper.Effects[0].SpellClassMask.a==512);Area52MysticRealm::profile=false;SpellInfo legacy;legacy.Id=854149;Metadata(&legacy);assert(!legacy.Effects[0].Effect);Area52MysticRealm::profile=true;
Unit owner,target;target.maximum=10000;AuraEffect move;owner.movement={&move};
for(auto const&[id,info]:manager.rows)if(info.root==596){Spell cast;cast.m_spellInfo=&info;owner.m_currentSpells[0]=&cast;assert(owner.CanCastSpellWhileMoving(&info));assert(!owner.IsMovementPreventedByCasting());owner.movement.clear();assert(!owner.CanCastSpellWhileMoving(&info)&&owner.IsMovementPreventedByCasting());owner.movement={&move};cast.state=2;assert(owner.IsMovementPreventedByCasting());owner.m_currentSpells[0]=nullptr;}
assert(!owner.CanCastSpellWhileMoving(&manager.rows.at(635)));assert(!owner.CanCastSpellWhileMoving(nullptr));owner.casting=false;assert(!owner.IsMovementPreventedByCasting());owner.casting=true;
owner.auras={53576,979164};for(auto const&[id,info]:manager.rows)if(info.root==25914){for(unsigned hp:{0u,3499u,3500u,3501u,10000u}){target.health=hp;assert(owner.LowHealth(&target,&info,1000)==(hp<3500?1350:1000));}target.health=1;assert(owner.LowHealth(&owner,&info,1000)==1000);owner.auras.insert(986033);assert(owner.LowHealth(&target,&info,1000)==1000);owner.auras.erase(986033);owner.auras.erase(53576);assert(owner.LowHealth(&target,&info,1000)==1000);owner.auras.insert(53576);owner.realm=false;assert(owner.LowHealth(&target,&info,1000)==1000);owner.realm=true;}
Aura aura;aura.info.Id=854149;SpellModifier mod{854149,&aura},duplicate{854149,&aura};Spell cast;cast.m_spellInfo=&manager.rows.at(596);owner.m_spellMods[0]={&mod};owner.m_spellMods[1]={&duplicate};owner.ApplyModToSpell(&mod,&cast);owner.ApplyModToSpell(&duplicate,&cast);assert(cast.m_appliedMods.size()==1);owner.RestoreSpellMods(&cast,0,nullptr);owner.RemoveSpellMods(&cast);assert(aura.charges==1&&!aura.removed);owner.ApplyModToSpell(&mod,&cast);owner.RemoveSpellMods(&cast);assert(aura.removed&&aura.charges==0);owner.ApplyModToSpell(&mod,&cast);assert(cast.m_appliedMods.empty());
}

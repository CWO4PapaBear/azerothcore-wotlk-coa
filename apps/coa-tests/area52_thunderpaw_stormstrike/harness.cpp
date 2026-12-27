
#include <array>
#include <cassert>
#include <cstdint>
#include "Area52FollowupProcRules.h"
using uint32=std::uint32_t;
constexpr int SPELL_AURA_OVERRIDE_CLASS_SCRIPTS=112,SPELL_SCHOOL_MASK_SHADOW=32,EFFECT_0=0,EFFECT_1=1,SPELLMOD_RANGE=5,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4,UNIT_AURA_TYPE=0,SPELL_AURA_ABILITY_PERIODIC_CRIT=341,SPELL_AURA_MOD_DAMAGE_FROM_CASTER=271;
constexpr unsigned SPELL_ATTR3_SUPPRESS_CASTER_PROCS=1,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=2;
struct flag96 {uint32 a,b,c;flag96(uint32 x=0,uint32 y=0,uint32 z=0):a(x),b(y),c(z){}explicit operator bool()const{return a||b||c;}flag96 operator&(flag96 const& other)const{return {a&other.a,b&other.b,c&other.c};}};
struct Effect {int EffectIndex=0,Effect=0,ApplyAuraName=0,MiscValue=0,BasePoints=0;flag96 SpellClassMask;};
struct Duration {uint32 Id=0;};
struct Durations {Duration three{27};Duration const* LookupEntry(uint32 id){assert(id==27);return &three;}}sSpellDurationStore;
struct SpellInfo {
    uint32 Id=0,SpellFamilyName=0,AttributesEx3=0,AttributesEx4=0,school=0;
    flag96 SpellFamilyFlags;
    std::array<Effect,3> Effects;
    Duration const* DurationEntry=nullptr;
    uint32 GetSchoolMask()const{return school;}
    bool IsAffected(uint32,flag96 const&)const;
float Speed=0.0f;uint32 EquippedItemSubClassMask=0;};
bool Area52WindMetadataEnabled=false;
@METADATA@
@AFFECTED@
struct Player;
struct Unit {uint32 guid=0;Player* ToPlayer()const;uint32 GetGUID()const{return guid;}};
struct Player:Unit {};
Player* Unit::ToPlayer()const{return const_cast<Player*>(static_cast<Player const*>(this));}
namespace AscensionFreePick {bool Applies(Player const*){return Area52WindMetadataEnabled;}}
struct Base {Unit* owner=nullptr;int GetType()const{return UNIT_AURA_TYPE;}Unit* GetUnitOwner()const{return owner;}};
struct AuraEffect {
    SpellInfo const* m_spellInfo;int m_effIndex=0;Unit* owner;Base base;
    uint32 GetId()const{return m_spellInfo->Id;}
    int GetEffIndex()const{return m_effIndex;}int GetAuraType()const{return m_spellInfo->Effects[m_effIndex].ApplyAuraName;}
    int GetMiscValue()const{return m_spellInfo->Effects[m_effIndex].MiscValue;}
    Base const* GetBase()const{return &base;}
    uint32 GetCasterGUID()const{return owner->GetGUID();}
    Unit* GetCaster()const{return owner;}
    bool IsAffectedOnSpell(SpellInfo const*)const;
};
namespace Area52TrickShots {bool Owns(Player*){return false;}bool Focused(Player*,SpellInfo const*){return false;}bool Multi(Player*,SpellInfo const*){return false;}}
namespace Area52HunterEpics {bool BeastPeriodicPermission(AuraEffect const*,SpellInfo const*){return false;}bool SpotPermission(AuraEffect const*,SpellInfo const*){return false;}}
namespace Area52BeastCleave {bool PermissionAffectsSpell(AuraEffect const*,SpellInfo const*){return false;}}
namespace Area52WrathPetEffects {bool BloodshedAffectsSpell(AuraEffect const*,SpellInfo const*){return false;}}
bool Area52FanaticismMarkAffected(Unit const*,SpellInfo const*){return false;}
@NATIVE@
void check(SpellInfo const& target)
{
    Player owner,foreign;owner.guid=41;foreign.guid=42;
    for (bool enabled:{false,true})
    {
        Area52WindMetadataEnabled=enabled;
        SpellInfo helper;helper.Id=965660;helper.SpellFamilyName=11;
        helper.Effects[0].ApplyAuraName=271;helper.Effects[0].MiscValue=28;
        ConfigureArea52WindTalents(&helper);
        assert(helper.SpellFamilyName==(enabled?0u:11u));
        AuraEffect effect{&helper,0,&owner,{&owner}};
        bool eligible=(target.school&28) && (enabled||target.SpellFamilyName==11);
        assert(effect.IsAffectedOnSpell(&target)==eligible);
        assert(!effect.IsAffectedOnSpell(nullptr));
        SpellInfo const* spellProto=&target;
        Unit const* caster=&owner;
        auto own=@PREDICATE@;
        assert(own(&effect)==eligible);
        caster=&foreign;
        auto wrong=@PREDICATE@;
        assert(!wrong(&effect));
    }
}
int main(){@CASES@}

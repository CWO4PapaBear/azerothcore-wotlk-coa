#include <algorithm>
#include <cmath>
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint8=std::uint8_t;
using uint32=std::uint32_t;
using int32=std::int32_t;
@ENUMS@
constexpr int SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4;
constexpr int SPELLMOD_FLAT=107,SPELLMOD_PCT=108,EFFECT_0=0,EFFECT_1=1;
constexpr uint32 SPELL_ATTR3_SUPPRESS_CASTER_PROCS=1,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=2;
struct flag96 {
    uint32 values[3];
    flag96(uint32 a=0,uint32 b=0,uint32 c=0):values{a,b,c}{}
    explicit operator bool()const{return values[0]||values[1]||values[2];}
    uint32 operator[](unsigned i)const{return values[i];}
    flag96 operator&(flag96 const& rhs)const{return {values[0]&rhs.values[0],values[1]&rhs.values[1],values[2]&rhs.values[2]};}
};
struct Unit;struct Player;
struct Effect {
    int EffectIndex=0;
    uint32 Effect=0,ApplyAuraName=0;
    int BasePoints=0,DieSides=0,MiscValue=0;
    flag96 SpellClassMask;
    int CalcValue(Player*)const{return BasePoints+(DieSides?1:0);}
};
struct FixtureDuration {uint32 ID=0;int32_t Duration=0;};
struct FixtureDurationStore {FixtureDuration three{27,3000};FixtureDuration const* LookupEntry(uint32 id){assert(id==27);return &three;}} sSpellDurationStore;
struct Spell;struct FixtureRange {float RangeMax[2];};
struct SpellInfo {
    FixtureRange const* RangeEntry=nullptr;uint32 DmgClass=1;float GetMaxRange(bool,Unit*,Spell*)const;
    FixtureDuration const* DurationEntry=nullptr;
    uint32 Id=0,SpellFamilyName=0,AttributesEx3=0,AttributesEx4=0;
    flag96 SpellFamilyFlags;
    std::array<Effect,3> Effects;
    bool IsAffected(uint32,flag96 const&)const;
float Speed=0.0f;uint32 EquippedItemSubClassMask=0;};
bool Area52WindMetadataEnabled=false;
constexpr int SPELL_AURA_NONE=0;
@METADATA@
@AFFECTED@
struct Aura {bool IsUsingCharges(){return false;}int GetStackAmount(){return 1;}};
struct SpellModifier {int type,value;uint32 spellId;int op;Aura* ownerAura=nullptr;};
struct Unit {Player* owner=nullptr;Player* ToPlayer()const{return owner;}Player* GetSpellModOwner()const{return owner;}float ApplyEffectModifiers(SpellInfo const*,uint8,float)const;bool HasAura(uint32)const{return false;}uint32 getClass()const{return 10;}bool IsPlayer()const{return owner!=nullptr;}bool IsControlledByPlayer()const{return false;}bool HealthBelowPct(int)const{return false;}};
namespace AscensionFreePick {bool Applies(void const*){return true;}}
bool AuraAlsoModifiesCastingTime(Aura*){return false;}
bool Area52ToxicAmmoApplies(Player*,void*,Unit const*){return false;}
float CalculatePct(float base,float amount){return base*amount/100;}
struct Manager {SpellInfo const* GetSpellInfo(uint32){return nullptr;}}manager,*sSpellMgr=&manager;
struct Player {
    void ApplySpellMod(uint32 id,int op,float& value,void*){ApplySpellMod(id,op,value);}
    SpellInfo const* activeTalent=nullptr;
    SpellInfo const* activeTarget=nullptr;
    void ApplySpellMod(uint32 id,int op,float& value){assert(activeTarget && activeTalent && activeTarget->Id==id);for(int i=0;i<3;++i)value=apply(*activeTalent,*activeTarget,value,op,i,1);}
    bool HasSpellModApplied(SpellModifier*,void*){return true;}
    void ApplyModToSpell(SpellModifier*,void*){}
    bool IsFriendlyTo(Unit const*){return false;}
    bool MatchesSpellInteraction(uint32,uint32){return false;}
    float apply(SpellInfo const& talent,SpellInfo const& target,float basevalue,int operation,int index,int copies){
        using T=float;
        float totalmul=1;
        int32 totalflat=0,shadowReach=0,similarRange=0;
        int op=operation;
        uint32 spellId=target.Id;
        Unit const* victim=nullptr;
        void* spell=nullptr;
        bool temporaryPet=false;
        @AGGREGATION@
        auto const& effect=talent.Effects[index];
        if (copies && effect.Effect && (effect.ApplyAuraName==107 || effect.ApplyAuraName==108) &&
            effect.MiscValue==op && target.IsAffected(talent.SpellFamilyName,effect.SpellClassMask)) {
            SpellModifier mod{int(effect.ApplyAuraName),(effect.BasePoints+(effect.DieSides?1:0))*copies,talent.Id,op};
            calculateSpellMod(&mod);
        }
        {
@FINAL@
        }
        return basevalue;
    }
};
@EFFECT_ROUTE@
constexpr unsigned SPELLFAMILY_MAGE=3;
@MAX_RANGE@
int main(){
    {SpellInfo leap;leap.Id=86358;leap.Speed=30.0f;bool previous=Area52WindMetadataEnabled;Area52WindMetadataEnabled=false;ConfigureArea52WindTalents(&leap);assert(leap.Speed==30.0f);Area52WindMetadataEnabled=true;ConfigureArea52WindTalents(&leap);assert(leap.Speed==21.0f);Area52WindMetadataEnabled=previous;}
@CASES@}

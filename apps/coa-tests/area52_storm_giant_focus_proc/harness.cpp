#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <set>
#include <utility>
#include <vector>
using uint16=std::uint16_t;using uint8=std::uint8_t;using uint32=std::uint32_t;using uint64=std::uint64_t;using int32=std::int32_t;
using Milliseconds=std::chrono::milliseconds;using SpellGroup=uint32;
@ENUMS@
constexpr int SPELLMOD_RANGE=5,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4;
constexpr uint32 SPELL_ATTR3_SUPPRESS_CASTER_PROCS=1,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=2;
constexpr int EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,SPELL_AURA_PROC_TRIGGER_SPELL=42,SPELL_AURA_MOD_CRIT_DAMAGE_BONUS=163,SPELL_AURA_MOD_CRIT_PERCENT_VERSUS=168,SPELLMOD_CRIT_DAMAGE_BONUS=15,ASCENSION_CONDITIONAL_CRIT_DAMAGE=1;
constexpr uint32 SPELL_SCHOOL_MASK_NORMAL=1,SPELL_SCHOOL_MASK_MAGIC=126;
struct flag96 {uint32 value[3]{};flag96(uint32 a=0,uint32 b=0,uint32 c=0):value{a,b,c}{}explicit operator bool()const{return value[0]||value[1]||value[2];}flag96&operator|=(flag96 const&rhs){for(unsigned i=0;i<3;++i)value[i]|=rhs.value[i];return *this;}uint32& operator[](unsigned i){return value[i];}uint32 operator[](unsigned i)const{return value[i];}};
struct Effect {uint32 Effect=0,ApplyAuraName=0,TriggerSpell=0;int BasePoints=0,MiscValue=0,EffectIndex=0;flag96 SpellClassMask{};bool IsEffect()const{return Effect!=0;}bool IsAura()const{return Effect==6;}bool IsAura(uint32 type)const{return Effect==6&&ApplyAuraName==type;}};
struct FixtureDuration {uint32 ID=0;int32_t Duration=0;};
struct FixtureDurationStore {FixtureDuration three{27,3000};FixtureDuration const* LookupEntry(uint32 id){assert(id==27);return &three;}} sSpellDurationStore;
struct SpellInfo {
    FixtureDuration const* DurationEntry=nullptr;uint32 ProcFlags=0,ProcCharges=0,SpellFamilyName=0;flag96 SpellFamilyFlags;uint32 AttributesEx3=0,AttributesEx4=0;uint32 Id=0,ProcChance=0,DmgClass=SPELL_DAMAGE_CLASS_MAGIC,school=8;std::array<Effect,3> Effects;uint32 GetSchoolMask()const{return school;}SpellInfo const* GetFirstRankSpell()const{return this;}float Speed=0.0f;uint32 EquippedItemSubClassMask=0;};
struct SpellProcEntry {Milliseconds Cooldown{0};float Chance=0,ProcsPerMinute=0;uint32 SchoolMask=0,SpellFamilyName=0,Charges=0,ProcFlags=0,SpellTypeMask=0,SpellPhaseMask=0,HitMask=0,AttributesMask=0,DisableEffectsMask=0;flag96 SpellFamilyMask;};
bool Area52WindMetadataEnabled=true;
constexpr unsigned SPELLFAMILY_SHAMAN=11,MAX_SPELL_EFFECTS=3;
constexpr int SPELL_AURA_NONE=0;
@METADATA@
@AURA_CONSTANTS@
static bool isTriggerAura[TOTAL_AURAS],isAlwaysTriggeredAura[TOTAL_AURAS];
static uint32 spellTypeMask[TOTAL_AURAS];
@INIT@
struct Aura {
    uint32 stacks=1,caster=1;bool removed=false,charges=false;
    uint32 GetStackAmount()const{return stacks;}bool IsUsingCharges()const{return charges;}uint32 GetCharges()const{return 0;}
    void ModStackAmount(int delta){stacks+=delta;}void Remove(){removed=true;}
    void ConsumeProcCharges(SpellProcEntry const*);
};
@CONSUME@
struct Player;struct AuraEffect;struct ProcEventInfo;
struct Unit {
    Player* player=nullptr;uint32 guid=1;
    std::map<uint32,Aura> auras;std::set<uint32> spells;std::vector<uint32> casts;
    std::vector<AuraEffect const*> modifiers;
    Player* ToPlayer()const{return player;}bool IsPlayer()const{return player!=nullptr;}uint32 GetGUID()const{return guid;}
    Aura const* GetAura(uint32 spell,uint32 owner)const{auto it=auras.find(spell);return it!=auras.end()&&it->second.caster==owner?&it->second:nullptr;}
    bool HasAura(uint32 spell,uint32 owner=1)const{return GetAura(spell,owner)!=nullptr;}bool HasActiveSpell(uint32 spell)const{return spells.contains(spell);}
    void RemoveAurasDueToSpell(uint32 spell,uint32 owner){if (GetAura(spell,owner))auras.erase(spell);}
    void CastSpell(Unit* target,uint32 spell,bool triggered,void*,AuraEffect const*){assert(target==this&&triggered);casts.push_back(spell);if (spell==453313){uint32 const previous=auras.contains(spell)?auras.at(spell).stacks:0;auto& aura=auras[spell];aura.stacks=std::min(50u,previous+1);aura.caster=1;}else {assert(spell==453314);auras[spell]={1,1};}}
    Player* GetSpellModOwner()const{return player;}
    template<class Predicate>int32 GetTotalAuraModifier(unsigned,Predicate)const;
    int32 GetTotalAuraModifierByMiscMask(unsigned,uint32)const;
    int32 GetTotalCritDamageBonusAuraModifier(uint32,SpellDmgClass)const;
    int32 GetAscensionConditionalCombatModifier(Unit const*,SpellInfo const*,int)const{return 0;}
    uint32 GetCreatureTypeMask()const{return 1;}
    bool AutoCritEligible(AuraEffect const*,uint32);
    static uint32 SpellCriticalDamageBonus(Unit const*,SpellInfo const*,uint32,Unit const*);
};
struct Player:Unit {bool area=true,world=true;bool IsInWorld()const{return world;}Player(){player=this;}bool MatchesSpellInteraction(uint32,uint32)const;template<class T>void ApplySpellMod(uint32,int,T&){} };
namespace AscensionFreePick {bool Applies(Player const* player){return player&&player->area;}}
namespace Area52TrickShots {bool Owns(Player const*){return false;}}
struct SpellMgr {
    std::map<uint32,SpellInfo> info;std::map<uint32,SpellProcEntry> original;std::map<uint32,uint32> roots;
    uint32 GetSpellTwinSource(uint32 id)const{return id;}
    uint32 GetFirstSpellInChain(uint32 id)const{auto it=roots.find(id);return it==roots.end()?id:it->second;}
    SpellInfo const* GetSpellInfo(uint32 id)const{auto it=info.find(id);return it==info.end()?nullptr:&it->second;}
    SpellProcEntry const* GetSpellProcEntry(uint32 id,bool)const{auto it=original.find(id);return it==original.end()?nullptr:&it->second;}
    SpellProcEntry const* GetSpellProcEntryForActor(uint32,Player const*)const;
    void GenerateFocus(std::vector<SpellInfo const*>const&mSpellInfoMap){auto&mSpellProcMap=original;std::map<uint32,uint32>_spellTwinSources;unsigned count=0;
@GEN@
assert(count==1);}
    bool IsSpellMemberOfSpellGroup(uint32,SpellGroup)const{return false;}
}manager,*sSpellMgr=&manager;
bool Player::MatchesSpellInteraction(uint32 spell,uint32 original)const{return manager.GetFirstSpellInChain(spell)==original||(spell==997083&&original==403);}
@DISPATCH@
struct DamageInfo {uint32 damage=100,absorbed=0;DamageEffectType type=SPELL_DIRECT_DAMAGE;uint32 GetDamage()const{return damage;}uint32 GetAbsorb()const{return absorbed;}DamageEffectType GetDamageType()const{return type;}};
struct ProcEventInfo {
    Unit* actor=nullptr;Unit* target=nullptr;SpellInfo* info=nullptr;DamageInfo* damage=nullptr;
    uint32 flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG,type=PROC_SPELL_TYPE_DAMAGE,phase=PROC_SPELL_PHASE_HIT,hit=PROC_HIT_CRITICAL;
    Unit* GetActor()const{return actor;}Unit* GetActionTarget()const{return target;}SpellInfo const* GetSpellInfo()const{return info;}DamageInfo* GetDamageInfo()const{return damage;}
    uint32 GetSchoolMask()const{return info?info->GetSchoolMask():0;}uint32 GetTypeMask()const{return flags;}uint32 GetSpellTypeMask()const{return type;}uint32 GetSpellPhaseMask()const{return phase;}uint32 GetHitMask()const{return hit;}
};
bool eligible(SpellProcEntry const& procEntry,ProcEventInfo& eventInfo){@FLAGS@ @SCHOOL@ @PHASE@}
struct AuraEffect {SpellInfo const* info;int32 amount=50,misc=126,miscB=0;SpellInfo const* GetSpellInfo()const{return info;}uint32 GetId()const{return info->Id;}int32 GetAmount()const{return amount;}int32 GetMiscValue()const{return misc;}int32 GetMiscValueB()const{return miscB;}};
template<class Predicate>int32 Unit::GetTotalAuraModifier(unsigned type,Predicate predicate)const{if (type!=163)return 0;int32 sum=0;for(auto* effect:modifiers)if (predicate(effect))sum+=effect->amount;return sum;}
int32 Unit::GetTotalAuraModifierByMiscMask(unsigned type,uint32 mask)const{return GetTotalAuraModifier(type,[mask](AuraEffect const* effect){return effect->GetMiscValue()&mask;});}
@CRIT_AURA@
template<class T,class N>void AddPct(T& value,N percent){value+=T(value*percent/100);}
template<class T,class N>T CalculatePct(T value,N percent){return T(value*percent/100);}
@CRIT@
struct AutoDamageInfo {struct Part {uint32 damageSchoolMask;}damages[1];};
bool Unit::AutoCritEligible(AuraEffect const* effect,uint32 school){AutoDamageInfo storage{{{school}}};auto* damageInfo=&storage;unsigned i=0;auto predicate=@AUTO@;return predicate(effect);}
#define PrepareAuraScript(...)
#define AuraCheckProcFn(...) 1
#define AuraEffectProcFn(method,slot,type) (10+slot)
struct AuraScript {
    Unit* owner=nullptr;SpellInfo const* info=nullptr;uint32 caster=1;bool prevented=false;int DoCheckProc=0,OnEffectProc=0;
    virtual bool Load(){return true;}virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}
    Unit* GetUnitOwner(){return owner;}Unit* GetTarget(){return owner;}uint32 GetCasterGUID()const{return caster;}uint32 GetId()const{return info->Id;}
    void PreventDefaultAction(){prevented=true;}
    bool ValidateSpellInfo(std::initializer_list<uint32> ids){for(auto id:ids)if (!manager.GetSpellInfo(id))return false;return true;}
};
@NATIVE@
@FOCUS@
bool cleanup(Player* player){using AscensionFreePick::Applies;@GUARD@ bool changed=false;@CLEANUP@ return changed;}
struct Legacy {
    Player* owner;uint32 GetId()const{return 16580;}
    bool check(ProcEventInfo& event){@LEGACY_CHECK@ return false;}
    void proc(){Unit* owner=this->owner;@LEGACY_PROC@}
};
int main(){
    {Player owner;auto& original=manager.original[33757];original.Cooldown=Milliseconds(3000);original.Chance=20;original.ProcFlags=20;
     auto* adjusted=manager.GetSpellProcEntryForActor(33757,&owner);assert(adjusted&&adjusted->Cooldown.count()==2000&&adjusted->Chance==20&&adjusted->ProcFlags==20);
     assert(original.Cooldown.count()==3000);owner.area=false;assert(manager.GetSpellProcEntryForActor(33757,&owner)==&original);assert(manager.GetSpellProcEntryForActor(33757,nullptr)==&original);}
    @SETUP@
    SpellInfo original=manager.info[453313];Area52WindMetadataEnabled=false;ConfigureArea52WindTalents(&original);assert(original.Effects[0].ApplyAuraName==107);Area52WindMetadataEnabled=true;ConfigureArea52WindTalents(&manager.info[453313]);assert(manager.info[453313].Effects[0].ApplyAuraName==4);
    for(uint32 id:{16578u,16579u,16580u})manager.original[id].Chance=id==16580?15:manager.info[id].ProcChance;
    Unit target,foreign;
    for(uint32 id:{16578u,16579u,16580u}){
        Player player;player.auras[id]={1,1};DamageInfo damage;SpellInfo cast;cast.Id=133;ProcEventInfo event;event.actor=&player;event.target=&target;event.info=&cast;event.damage=&damage;
        auto* entry=manager.GetSpellProcEntryForActor(id,&player);assert(entry&&entry->Chance==manager.info[id].ProcChance);
        aura_area52_lightning_mastery_generation generation;generation.owner=&player;generation.info=&manager.info[id];assert(generation.Load()&&generation.Validate(generation.info));generation.Register();assert(generation.DoCheckProc==1&&generation.OnEffectProc==10);
        for(DamageEffectType type:{SPELL_DIRECT_DAMAGE,DOT}){damage.type=type;event.flags=type==DOT?PROC_FLAG_DONE_PERIODIC:PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;assert(eligible(*entry,event)&&generation.Check(event));AuraEffect effect{generation.info};generation.Proc(&effect,event);assert(player.casts.back()==453313);assert(player.auras.at(453313).stacks==(type==DOT?2u:1u));}
        damage.type=SPELL_DIRECT_DAMAGE;event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;damage.damage=0;damage.absorbed=100;assert(generation.Check(event));damage.absorbed=0;assert(!generation.Check(event));damage.damage=100;
        event.hit=PROC_HIT_NORMAL;assert(!eligible(*entry,event)&&!generation.Check(event));event.hit=PROC_HIT_CRITICAL;event.actor=&foreign;assert(!generation.Check(event));event.actor=&player;event.damage=nullptr;event.type=PROC_SPELL_TYPE_HEAL;assert(!eligible(*entry,event)&&!generation.Check(event));event.damage=&damage;event.type=PROC_SPELL_TYPE_DAMAGE;damage.type=DIRECT_DAMAGE;event.flags=PROC_FLAG_DONE_MELEE_AUTO_ATTACK;assert(!eligible(*entry,event)&&!generation.Check(event));damage.type=SPELL_DIRECT_DAMAGE;event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
        generation.caster=2;assert(!generation.Check(event));generation.caster=1;
        if (id==16580){Legacy legacy{&player};assert(legacy.check(event));auto before=player.casts.size();AuraEffect effect{generation.info};generation.Proc(&effect,event);legacy.proc();assert(player.casts.size()==before+1);}
        player.area=false;assert(!generation.Load());assert(manager.GetSpellProcEntryForActor(id,&player)==&manager.original[id]);
    }
    Player player;SpellInfo cast;cast.Id=403;DamageInfo damage;ProcEventInfo event;event.actor=&player;event.target=&target;event.info=&cast;event.damage=&damage;
    aura_area52_raw_power raw;raw.owner=&player;raw.info=&manager.info[453313];assert(raw.Load()&&raw.Validate(raw.info));raw.Register();assert(raw.DoCheckProc==1&&raw.OnEffectProc==11);
    for(uint32 stacks:{0u,1u,2u,25u,49u,50u}){
        player.auras.erase(453313);if (stacks)player.auras[453313]={stacks,1};auto* entry=manager.GetSpellProcEntryForActor(453313,&player);assert(entry&&entry->Chance==2*stacks&&(entry->DisableEffectsMask&1));
    }
    for(uint32 spell:{403u,421u,49238u,49271u,997083u}){cast.Id=spell;assert(raw.Check(event));}
    cast.Id=133;assert(!raw.Check(event));cast.Id=45284;assert(!raw.Check(event));cast.Id=403;player.auras[453313]={25,1};Aura inFlight=player.auras[453313];AuraEffect effect{raw.info};raw.Proc(&effect,event);assert(raw.prevented&&!player.HasAura(453313)&&player.HasAura(453314));auto* consumed=manager.GetSpellProcEntryForActor(453313,&player);assert(consumed&&consumed->Chance==0);inFlight.ConsumeProcCharges(consumed);assert(!inFlight.removed);
    player.auras={{453313,{5,1}},{453314,{1,1}}};assert(cleanup(&player));assert(!player.HasAura(453313)&&!player.HasAura(453314));assert(!cleanup(&player));player.auras={{16578,{1,1}},{453313,{5,1}}};assert(!cleanup(&player)&&player.HasAura(453313));player.auras.erase(16578);player.spells={453313};player.auras[453314]={1,1};assert(!cleanup(&player)&&player.HasAura(453313)&&player.HasAura(453314));
    AuraEffect critical{&manager.info[453314]};player.modifiers={&critical};SpellInfo bolt;bolt.Id=403;bolt.DmgClass=SPELL_DAMAGE_CLASS_MAGIC;bolt.school=8;assert(Unit::SpellCriticalDamageBonus(&player,&bolt,100,nullptr)==225);assert(!player.AutoCritEligible(&critical,8));player.area=false;assert(Unit::SpellCriticalDamageBonus(&player,&bolt,100,nullptr)==175);assert(player.GetTotalCritDamageBonusAuraModifier(8,SPELL_DAMAGE_CLASS_MELEE)==50);
    {
        @FOCUS_SETUP@
        Player owner;SpellInfo spell;spell.Id=403;spell.SpellFamilyName=11;DamageInfo hitDamage;Unit enemy;
        ProcEventInfo hit;hit.actor=&owner;hit.target=&enemy;hit.info=&spell;hit.damage=&hitDamage;
        for(unsigned id:{16164u,816164u}){
            spell_sha_elemental_focus script;script.owner=&owner;script.info=&manager.info[id];assert(script.Load());
            auto const* adjusted=manager.GetSpellProcEntryForActor(id,&owner);
            assert(adjusted&&adjusted->Chance==(id==16164?50:100)&&adjusted->SchoolMask==28&&adjusted->SpellFamilyName==0);
            assert(adjusted->Cooldown==manager.original[id].Cooldown);
            for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,28u}){
                spell.school=school;hit.hit=PROC_HIT_CRITICAL;hit.phase=PROC_SPELL_PHASE_HIT;hit.type=PROC_SPELL_TYPE_DAMAGE;hit.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
                assert(eligible(*adjusted,hit)==bool(school&28));
                hit.hit=PROC_HIT_NORMAL;assert(!eligible(*adjusted,hit));hit.hit=PROC_HIT_CRITICAL;
            }
            spell.school=8;hit.type=PROC_SPELL_TYPE_HEAL;assert(!eligible(*adjusted,hit));hit.type=PROC_SPELL_TYPE_DAMAGE;
            hit.flags=PROC_FLAG_DONE_PERIODIC;assert(!eligible(*adjusted,hit));hit.flags=PROC_FLAG_DONE_MELEE_AUTO_ATTACK;assert(!eligible(*adjusted,hit));hit.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
            hit.phase=PROC_SPELL_PHASE_CAST;assert(!eligible(*adjusted,hit));hit.phase=PROC_SPELL_PHASE_HIT;
            spell.SpellFamilyFlags[0]=0;assert(script.CheckProc(hit));spell.SpellFamilyFlags[0]=0x200000;assert(!script.CheckProc(hit));spell.SpellFamilyFlags[0]=0x1000000;assert(!script.CheckProc(hit));spell.SpellFamilyFlags[0]=0;
            owner.area=false;assert(manager.GetSpellProcEntryForActor(id,&owner)==&manager.original[id]);assert(script.Load()==(id==16164));owner.area=true;
            if (id==816164){script.owner=nullptr;assert(!script.Load());script.owner=&owner;}
        }
        owner.auras={{16246,{1,1}}};assert(cleanup(&owner)&&!owner.HasAura(16246));assert(!cleanup(&owner));
        for(unsigned id:{16164u,816164u}){owner.auras={{id,{1,1}},{16246,{1,1}}};assert(!cleanup(&owner)&&owner.HasAura(16246));}
        owner.auras={{16246,{1,1}}};owner.spells={16246};assert(!cleanup(&owner)&&owner.HasAura(16246));owner.spells.clear();
        owner.world=false;assert(!cleanup(&owner)&&owner.HasAura(16246));owner.world=true;owner.area=false;assert(!cleanup(&owner)&&owner.HasAura(16246));owner.area=true;
        owner.auras={{16246,{1,2}}};assert(!cleanup(&owner)&&owner.auras.contains(16246));
    }

}

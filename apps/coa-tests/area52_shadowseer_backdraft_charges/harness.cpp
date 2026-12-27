#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
#include <set>
using uint8=uint8_t;using uint32=uint32_t;using int32=int32_t;using uint64=uint64_t;using int64=int64_t;
struct flag96{std::array<uint32,3> v;flag96(uint32 a=0,uint32 b=0,uint32 c=0):v{a,b,c}{}uint32& operator[](unsigned i){return v[i];}uint32 operator[](unsigned i)const{return v[i];}bool any()const{return v[0]||v[1]||v[2];}bool overlaps(flag96 b)const{return (v[0]&b.v[0])||(v[1]&b.v[1])||(v[2]&b.v[2]);}};
constexpr uint32 PROC_FLAG_DONE_MELEE_AUTO_ATTACK=4,BASE_ATTACK=0,SPELLFAMILY_PALADIN=10,SPELL_SCHOOL_MASK_MAGIC=126,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0,PROC_ATTR_REQ_EXP_OR_HONOR=1,PROC_ATTR_REQ_MANA_COST=4,PROC_FLAG_KILLED=1,PROC_FLAG_KILL=2,PROC_FLAG_DEATH=1u<<20,SPELL_PROC_FLAG_MASK=0x15510,PERIODIC_PROC_FLAG_MASK=262144,REQ_SPELL_PHASE_PROC_FLAG_MASK=0x15510,TAKEN_HIT_PROC_FLAG_MASK=131072,DONE_HIT_PROC_FLAG_MASK=0x15510,PROC_SPELL_PHASE_CAST=1,PROC_HIT_NORMAL=1,PROC_HIT_CRITICAL=2,PROC_HIT_ABSORB=1024;
constexpr unsigned SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=1,SPELL_ATTR3_CAN_PROC_FROM_PROCS=2,SPELL_ATTR3_NOT_A_PROC=4,PROC_ATTR_REQ_SPELLMOD=8,PROC_ATTR_TRIGGERED_CAN_PROC=2,PROC_ATTR_CANT_PROC_FROM_ITEM_CAST=256,PROC_ATTR_USE_STACKS_FOR_CHARGES=16,AUTO_ATTACK_PROC_FLAG_MASK=68;
struct SpellInfo{uint32 Id=0,family=7,ManaCost=1,ManaCostPercentage=0;flag96 mask;unsigned attrs=0;unsigned school=127;unsigned GetSchoolMask()const{return school;}bool HasAttribute(unsigned v)const{return attrs&v;}bool IsAffected(uint32 fam,flag96 flags)const{return (!fam||fam==family)&&(!flags.any()||flags.overlaps(mask));}};
struct Aura;struct Spell;struct SpellModifier;
struct Player{void ApplyModToSpell(SpellModifier*,Spell*);bool area=true;std::map<uint32,std::vector<uint32>> origins;std::map<uint32,uint32> cooldown;int changes=0,resets=0;Player* ToPlayer(){return this;}Player const* ToPlayer()const{return this;}bool isHonorOrXPTarget(Player*){return true;}bool IsValidAttackTarget(Player*){return true;}float GetExactDist(Player*){return 30;}std::vector<uint32> GetSpellInteractionOrigins(uint32 id)const{auto i=origins.find(id);return i==origins.end()?std::vector<uint32>{}:i->second;}bool MatchesSpellInteraction(uint32 a,uint32 b)const{return a==b;}uint32 GetSpellCooldownDelay(uint32 id){return cooldown[id];}void ModifySpellCooldown(uint32 id,int32 delta){cooldown[id]+=delta;++changes;}};
using Unit=Player;
namespace AscensionFreePick{bool enabled=false;bool Enabled(){return enabled;}bool Applies(Player const*p){return p&&p->area;}}
namespace AscensionMysticEnchant{bool DefiasPistolProcEligible(Player const*,uint32){return false;}}
struct DamageInfo{uint32 GetDamage()const{return 100;}uint32 GetAttackType()const{return 0;}uint32 GetSchoolMask()const{return 8;}uint32 GetDamageType()const{return 1;}};
struct SpellProcEntry{uint32 ProcFlags=0,AttributesMask=0,SchoolMask=0,SpellFamilyName=0;flag96 SpellFamilyMask;uint32 SpellTypeMask=0,SpellPhaseMask=1,HitMask=0,DisableEffectsMask=0,Chance=100,Charges=1;};
struct Aura;struct Spell{std::set<Aura*>m_appliedMods;bool triggered=false;void* m_CastItem=nullptr;SpellInfo* info=nullptr;SpellInfo const* origin=nullptr;bool IsTriggered()const{return triggered;}SpellInfo const* GetSpellInfo()const{return info;}SpellInfo const* GetTriggeredByAuraSpellInfo()const{return origin;}};
struct ProcEventInfo{Player* actor;SpellInfo* spell;uint32 type=65536,school=64,spelltype=1,phase=1,hit=1;DamageInfo damage;Spell* cast=nullptr;Spell const* GetProcSpell(){return cast;}Player* GetActor(){return actor;}Player* GetActionTarget(){return actor;}DamageInfo const* GetDamageInfo(){return &damage;}SpellInfo const* GetSpellInfo(){return spell;}uint32 GetTypeMask(){return type;}uint32 GetSchoolMask(){return school;}uint32 GetSpellTypeMask(){return spelltype;}uint32 GetSpellPhaseMask(){return phase;}uint32 GetHitMask(){return hit;}};
constexpr unsigned PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS=16,PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS=256,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_POS=1024,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_NEG=4096,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS=16384,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG=65536;
struct SpellMgr{std::map<uint32,SpellInfo> spells;std::map<uint32,uint32> next;SpellProcEntry baseline;SpellProcEntry const* GetSpellProcEntry(uint32 spellId,bool allowPlayerScopedOverrides=true)const{
@LOOKUP@
return spellId==34936||spellId==71162||spellId==71165||spellId==17941||spellId==965738||spellId==54274||spellId==54276||spellId==54277?&baseline:nullptr;}SpellInfo const* GetSpellInfo(uint32 id)const{auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return id==2||id==3?1:id;}uint32 GetNextSpellInChain(uint32 id){return next[id];}SpellProcEntry const* GetSpellProcEntryForActor(uint32,Player const*)const;bool CanSpellTriggerProcOnEvent(SpellProcEntry const&,ProcEventInfo&)const;};

SpellMgr mgr;SpellMgr* sSpellMgr=&mgr;
void ResetAscensionCooldown(Player*p,uint32 id,bool){p->cooldown[id]=0;++p->resets;}
@ACTORLOOKUP@
@PROC@

using TimePoint=unsigned;struct AuraApplication{};
#define ASSERT(x) assert(x)
struct Aura{Player actor;Player* GetCaster(){return &actor;}unsigned id=12536,m_procCharges=1,updates=0;bool removed=false,prepare=true,m_isUsingCharges=true;SpellInfo info;SpellInfo const* m_spellInfo=&info;unsigned GetId(){return id;}bool IsUsingCharges(){return m_isUsingCharges;}unsigned GetCharges(){return m_procCharges;}unsigned GetType(){return 1;}Player*GetUnitOwner(){return &actor;}void SetCharges(uint8);void Remove(){removed=true;}void ModStackAmount(int){}bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return prepare;}void SetNeedClientUpdateForTargets(){++updates;}void AddProcCooldown(SpellProcEntry const*,TimePoint){}SpellInfo const* GetSpellInfo(){return &info;}void PrepareProcToTrigger(AuraApplication*,ProcEventInfo&,TimePoint);void ConsumeProcCharges(SpellProcEntry const*);unsigned ModAllowed(SpellProcEntry const* procEntry,ProcEventInfo& eventInfo){@MODGATE@ return 1;}bool TriggerAllowed(SpellProcEntry const* procEntry,ProcEventInfo& eventInfo){@TRIGGER@ return true;}};
constexpr unsigned UNIT_AURA_TYPE=1;namespace Area52TrickClient{void AuraChanged(Player*,unsigned){}}
struct SpellModifier{Aura* ownerAura=nullptr;};
@EXTRA@
@PREPARE@
@CONSUME@

bool CostEligible(SpellInfo const* spellInfo){auto GetMiscValue=[](){return 127u;};@COST@ return true;}
int main()
{
    Player player;
    SpellInfo mindBlast;
    mindBlast.Id=8092;
    mindBlast.family=6;
    mindBlast.mask=flag96(8192,0,0);
    mindBlast.school=32;
    mindBlast.ManaCost=100;
    ProcEventInfo event{&player,&mindBlast};
    Spell cast;
    cast.info=&mindBlast;
    event.cast=&cast;
    auto& proc=mgr.baseline;
    proc.ProcFlags=65536;
    proc.SpellFamilyName=6;
    proc.SpellFamilyMask=flag96(8192,0,0);
    proc.SpellTypeMask=1;
    proc.SpellPhaseMask=1;
    proc.HitMask=0;
    proc.AttributesMask=0;
    proc.DisableEffectsMask=3;
    proc.Chance=100;
    proc.Charges=1;
    AuraApplication app;
    for(unsigned hit:{0u,1u,2u,4u,16u,1024u})
    {
        event.hit=hit;
        Aura aura;
        aura.id=965738;
        assert(mgr.CanSpellTriggerProcOnEvent(proc,event));
        assert(aura.TriggerAllowed(&proc,event));
        aura.PrepareProcToTrigger(&app,event,0);
        assert(aura.m_procCharges==0&&!aura.removed);
        aura.ConsumeProcCharges(&proc);
        assert(aura.removed);
    }
    event.phase=2;
    assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));
    event.phase=1;
    event.type=262144;
    assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));
    event.type=65536;
    mindBlast.family=5;
    assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));
    mindBlast.family=6;
    mindBlast.mask=flag96(32768,0,0);
    assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));
    mindBlast.mask=flag96(8192,0,0);
    Aura triggered;
    triggered.id=965738;
    cast.triggered=true;
    assert(!triggered.TriggerAllowed(&proc,event));
    cast.triggered=false;
    Aura rejected;
    rejected.id=965738;
    rejected.prepare=false;
    rejected.PrepareProcToTrigger(&app,event,0);
    rejected.ConsumeProcCharges(&proc);
    assert(rejected.m_procCharges==1&&!rejected.removed);
    Aura exempt;
    exempt.id=965738;
    mindBlast.attrs=SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES;
    exempt.PrepareProcToTrigger(&app,event,0);
    exempt.ConsumeProcCharges(&proc);
    assert(exempt.m_procCharges==1&&!exempt.removed);
    SpellInfo shadowburn;shadowburn.Id=17877;shadowburn.family=5;shadowburn.mask=flag96(128,0,0);shadowburn.school=36;
    ProcEventInfo burnEvent{&player,&shadowburn};Spell burnCast;burnCast.info=&shadowburn;burnEvent.cast=&burnCast;
    proc.SpellFamilyName=5;proc.SpellFamilyMask=flag96(128,0,0);proc.AttributesMask=PROC_ATTR_REQ_SPELLMOD;proc.Charges=3;
    for(unsigned id:{54274u,54276u,54277u}){
        Aura buff;buff.id=id;buff.m_procCharges=3;SpellModifier mod{&buff};burnCast.m_appliedMods.clear();assert(!buff.ModAllowed(&proc,burnEvent));player.ApplyModToSpell(&mod,&burnCast);assert(buff.ModAllowed(&proc,burnEvent));
        burnCast.triggered=true;assert(!buff.TriggerAllowed(&proc,burnEvent));burnCast.triggered=false;assert(buff.TriggerAllowed(&proc,burnEvent));
        for(unsigned n=3;n>0;--n){buff.PrepareProcToTrigger(&app,burnEvent,0);assert(buff.GetCharges()==n-1);buff.ConsumeProcCharges(&proc);assert(buff.removed==(n==1));}
        Aura refreshed;refreshed.id=id;refreshed.m_procCharges=1;refreshed.PrepareProcToTrigger(&app,burnEvent,0);assert(!refreshed.GetCharges());refreshed.SetCharges(3);refreshed.ConsumeProcCharges(&proc);assert(refreshed.GetCharges()==3&&!refreshed.removed);
        Aura failed;failed.id=id;failed.m_procCharges=3;failed.prepare=false;failed.PrepareProcToTrigger(&app,burnEvent,0);assert(failed.GetCharges()==3);shadowburn.attrs=SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES;failed.prepare=true;failed.PrepareProcToTrigger(&app,burnEvent,0);assert(failed.GetCharges()==3);shadowburn.attrs=0;
    }

    SpellInfo bolt;
    bolt.Id = 686; bolt.family = 5; bolt.mask = flag96(1, 0, 0); bolt.ManaCost = 100;
    SpellInfo seed;
    seed.Id = 27243; seed.family = 5; seed.mask = flag96(0, 16, 0); seed.ManaCost = 100;
    proc.SpellFamilyName = 5; proc.SpellFamilyMask = flag96(1, 16, 0);
    proc.AttributesMask = PROC_ATTR_REQ_SPELLMOD; proc.Charges = 1; proc.DisableEffectsMask = 0;
    for (SpellInfo* source : {&bolt, &seed})
    {
        Spell normal; normal.info = source;
        ProcEventInfo next{&player, source}; next.cast = &normal;
        Aura trance; trance.id = 17941;
        assert(mgr.CanSpellTriggerProcOnEvent(proc, next));
        assert(!trance.ModAllowed(&proc, next));
        SpellModifier mod{&trance}; player.ApplyModToSpell(&mod, &normal);
        assert(trance.ModAllowed(&proc, next) && trance.TriggerAllowed(&proc, next));
        trance.PrepareProcToTrigger(&app, next, 0);
        assert(trance.GetCharges() == 0 && !trance.removed);
        trance.ConsumeProcCharges(&proc); assert(trance.removed);
        next.phase = 2; assert(!mgr.CanSpellTriggerProcOnEvent(proc, next)); next.phase = 1;
        normal.triggered = true; assert(!trance.TriggerAllowed(&proc, next)); normal.triggered = false;
        Aura failed; failed.id = 17941; failed.prepare = false;
        failed.PrepareProcToTrigger(&app, next, 0); failed.ConsumeProcCharges(&proc);
        assert(failed.GetCharges() == 1 && !failed.removed);
    }

    proc.SpellFamilyName = 5; proc.SpellFamilyMask = flag96(0, 192, 0);
    proc.AttributesMask = PROC_ATTR_REQ_SPELLMOD; proc.Charges = 3; proc.DisableEffectsMask = 0;
    for (uint32 helper : {71162u, 71165u})
    {
        auto const* scoped = mgr.GetSpellProcEntryForActor(helper, &player);
        assert(scoped && !(scoped->AttributesMask & PROC_ATTR_REQ_SPELLMOD));
        for (uint32 root : {686u, 29722u, 6353u, 954611u})
        {
            SpellInfo source; source.Id = root; source.family = 5; source.school = 4;
            source.mask = root == 686 ? flag96(1,0,0) : root == 29722 ? flag96(0,64,0) :
                root == 6353 ? flag96(0,128,0) : flag96(0,0,256);
            Spell normal; normal.info = &source;
            ProcEventInfo next{&player,&source}; next.cast = &normal;
            for (uint32 hit : {0u,1u,2u,4u,16u,1024u})
            {
                next.hit = hit;
                Aura buff; buff.id = helper; buff.m_procCharges = 3;
                assert(normal.m_appliedMods.empty() && buff.ModAllowed(scoped,next));
                assert(mgr.CanSpellTriggerProcOnEvent(*scoped,next) && buff.TriggerAllowed(scoped,next));
                for (uint32 n = 3; n; --n)
                {
                    buff.PrepareProcToTrigger(&app,next,0);
                    assert(buff.GetCharges() == n-1); buff.ConsumeProcCharges(scoped);
                    assert(buff.removed == (n == 1));
                }
            }
            Aura cancelled; cancelled.id = helper; cancelled.m_procCharges = 3; cancelled.prepare = false;
            cancelled.PrepareProcToTrigger(&app,next,0); assert(cancelled.GetCharges() == 3);
            normal.triggered = true; assert(!cancelled.TriggerAllowed(scoped,next)); normal.triggered = false;
        }
    }

    proc.SpellFamilyName = 5; proc.SpellFamilyMask = flag96(1,64,0);
    proc.AttributesMask = PROC_ATTR_REQ_SPELLMOD; proc.Charges = 1;
    for (uint32 root : {686u,29722u})
    {
        SpellInfo source; source.Id = root; source.family = 5; source.school = 4;
        source.mask = root == 686 ? flag96(1,0,0) : flag96(0,64,0);
        Spell normal; normal.info = &source;
        ProcEventInfo next{&player,&source}; next.cast = &normal;
        for (uint32 hit : {0u,1u,2u,4u,16u,1024u})
        {
            next.hit = hit; normal.m_appliedMods.clear();
            Aura buff; buff.id = 34936;
            assert(mgr.CanSpellTriggerProcOnEvent(proc,next));
            assert(!buff.ModAllowed(&proc,next));
            SpellModifier modifier{&buff}; player.ApplyModToSpell(&modifier,&normal);
            assert(buff.ModAllowed(&proc,next) && buff.TriggerAllowed(&proc,next));
            buff.PrepareProcToTrigger(&app,next,0); assert(buff.GetCharges() == 0);
            buff.ConsumeProcCharges(&proc); assert(buff.removed);
        }
        Aura cancelled; cancelled.id = 34936; cancelled.prepare = false;
        cancelled.PrepareProcToTrigger(&app,next,0); assert(cancelled.GetCharges() == 1);
        normal.triggered = true; assert(!cancelled.TriggerAllowed(&proc,next)); normal.triggered = false;
        source.attrs = SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES; cancelled.prepare = true;
        cancelled.PrepareProcToTrigger(&app,next,0); assert(cancelled.GetCharges() == 1);
    }

}

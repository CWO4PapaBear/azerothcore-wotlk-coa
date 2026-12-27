namespace Area52Shadowseer { template<class... Args> bool InnerFocusBlocks(Args...) { return false; } }

#include <array>
#include <iostream>
#include <algorithm>
#include <cstdio>
#include <cassert>
#include <cmath>
#include <chrono>
#include <cstdint>
#include <map>
#include <unordered_map>
#include <vector>
#include <set>
#include <string>
#include <string_view>
#include <span>
#include <cstring>
#include <cstdlib>
#include <fstream>
#include <list>
#include <utility>
using uint64=std::uint64_t;using uint8=std::uint8_t;using int8=std::int8_t;using uint16=std::uint16_t;using uint32=std::uint32_t;using int32=std::int32_t;
using Milliseconds=std::chrono::milliseconds;
@ENUMS@
constexpr int EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,MAX_SPELL_EFFECTS=3,SPELL_SCHOOL_MASK_ALL=127,SPELL_SCHOOL_MASK_MAGIC=126,BASE_ATTACK=0,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0,SPELLFAMILY_PALADIN=10;

#define ASSERT(value,...) assert(value)
template<class... Args>void discard(Args const&...){}
#define LOG_ERROR(...) discard(__VA_ARGS__)
#define LOG_INFO(...) discard(__VA_ARGS__)
template<class T>void EndianConvert(T&){static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__);}
@READER@
struct flag96 {uint32 v[3]{};flag96(uint32 a=0,uint32 b=0,uint32 c=0):v{a,b,c}{}explicit operator bool()const{return v[0]||v[1]||v[2];}flag96& operator|=(flag96 const& rhs){for(unsigned i=0;i<3;++i)v[i]|=rhs.v[i];return *this;}flag96 operator&(flag96 const& rhs)const{return {v[0]&rhs.v[0],v[1]&rhs.v[1],v[2]&rhs.v[2]};}uint32& operator[](unsigned i){return v[i];}uint32 operator[](unsigned i)const{return v[i];}};
struct SpellChainNode;
constexpr uint32 SPELL_ATTR3_CAN_PROC_FROM_PROCS=0x04000000;
struct SpellInfo {SpellChainNode const* ChainEntry=nullptr;
    uint32 Id=0,AttributesEx3=0,ProcFlags=0,ProcCharges=0,ProcChance=0,ManaCost=0,ManaCostPercentage=0,SpellFamilyName=0;
    flag96 SpellFamilyFlags;
    struct Effect {uint32 Effect=0,ApplyAuraName=0;flag96 SpellClassMask;bool IsEffect()const{return Effect!=0;}bool IsAura()const{return Effect==6;}bool IsAura(uint32 type)const{return Effect==6&&ApplyAuraName==type;}};
    std::array<Effect,3> Effects;
    SpellInfo const* first=nullptr;SpellInfo const* next=nullptr;
    SpellInfo const* GetFirstRankSpell()const;SpellInfo const* GetNextRankSpell()const;
    bool IsAffected(uint32,flag96 const&)const;
};

struct SpellChainNode {SpellInfo const* first=nullptr;SpellInfo const* last=nullptr;SpellInfo const* prev=nullptr;SpellInfo const* next=nullptr;uint8 rank=0;};
SpellInfo const* SpellInfo::GetFirstRankSpell()const{return ChainEntry?ChainEntry->first:first;}
SpellInfo const* SpellInfo::GetNextRankSpell()const{return ChainEntry?ChainEntry->next:next;}

@AFFECTED@
struct SpellProcEntry {uint32 SchoolMask=0,SpellFamilyName=0,ProcFlags=0,SpellTypeMask=0,SpellPhaseMask=0,HitMask=0,AttributesMask=0,DisableEffectsMask=0,Charges=0;float ProcsPerMinute=0,Chance=0;Milliseconds Cooldown{0};flag96 SpellFamilyMask;};
struct Unit;
struct Player {
    bool realm=true,honor=true;
    std::map<uint32,std::vector<uint32>> origins;
    bool isHonorOrXPTarget(Unit*)const{return honor;}
    std::vector<uint32> GetSpellInteractionOrigins(uint32 id)const{auto it=origins.find(id);return it==origins.end()?std::vector<uint32>{}:it->second;}
    bool MatchesSpellInteraction(uint32,uint32)const{return false;}
};
struct Unit {float distance=100;bool valid=true;Player* player=nullptr;Unit()=default;Unit(Player*p):player(p){}Player* ToPlayer()const{return player;}bool IsValidAttackTarget(Unit*)const{return valid;}float GetExactDist(Unit*)const{return distance;}};
namespace AscensionFreePick {bool Enabled(){return true;}bool Applies(Player const* p){return p&&p->realm;}}
namespace AscensionMysticEnchant {bool DefiasPistolProcEligible(Player*,uint32){return false;}}
struct DamageInfo {unsigned amount=100,school=8;int kind=SPELL_DIRECT_DAMAGE;uint32 GetDamage()const{return amount;}int GetAttackType()const{return BASE_ATTACK;}uint32 GetSchoolMask()const{return school;}int GetDamageType()const{return kind;}};
constexpr unsigned SPELL_SCHOOL_MASK_HOLY=2;
struct HealInfo{unsigned GetHeal()const{return 0;}};
struct ProcEventInfo {HealInfo const*GetHealInfo()const{return nullptr;}
    void const* GetProcSpell() const { return nullptr; }
    Unit* actor=nullptr;Unit* target=nullptr;SpellInfo const* info=nullptr;DamageInfo damage;
    uint32 flags=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS,type=PROC_SPELL_TYPE_NO_DMG_HEAL,phase=PROC_SPELL_PHASE_CAST,hit=PROC_HIT_NORMAL,school=1;
    Unit* GetActor()const{return actor;}Unit* GetActionTarget()const{return target;}SpellInfo const* GetSpellInfo()const{return info;}DamageInfo const* GetDamageInfo()const{return &damage;}
    uint32 GetTypeMask()const{return flags;}uint32 GetSpellTypeMask()const{return type;}uint32 GetSpellPhaseMask()const{return phase;}uint32 GetHitMask()const{return hit;}uint32 GetSchoolMask()const{return school;}
};
struct Field {double value=0;template<class T>T Get()const{return T(value);}};
struct Query {std::vector<std::array<Field,16>> rows;unsigned index=0;Field* Fetch(){return rows.at(index).data();}bool NextRow(){return ++index<rows.size();}};

struct TalentEntry {std::array<uint32,5> RankID;};
struct TalentStore {
    std::map<uint32,TalentEntry> records;
    uint32 GetNumRows()const{return records.empty()?0:records.rbegin()->first+1;}
    TalentEntry const* LookupEntry(uint32 id)const{auto it=records.find(id);return it==records.end()?nullptr:&it->second;}
    void Load(){ClientDBC dbc;assert(dbc.Load("/data/dbc/Talent.dbc",9));for(uint32 i=0;i<dbc.GetRecordCount();++i){auto row=dbc.GetRecord(i);auto& entry=records[row.GetUInt32(0)];for(unsigned rank=0;rank<5;++rank)entry.RankID[rank]=row.GetUInt32(4+rank);}}
}sTalentStore;
constexpr int MAX_TALENT_RANK=5;
constexpr uint32 SPELL_RANK_FIRST_SPELL=1,SPELL_RANK_SPELL=2,SPELL_RANK_RANK=3;
uint32 getMSTime(){return 0;}uint32 GetMSTimeDiffToNow(uint32){return 0;}
std::string GetClientDBCPath(char const* file){return std::string("/data/dbc/")+file;}
Query rankQuery;
using QueryResult=Query*;
struct Database {QueryResult Query(char const*){rankQuery.index=0;return &rankQuery;}}WorldDatabase;

static bool isTriggerAura[TOTAL_AURAS];
static bool isAlwaysTriggeredAura[TOTAL_AURAS];
static uint32 spellTypeMask[TOTAL_AURAS];
@TRIGGER_DATA@
@FAMILY@
struct SpellBonusEntry {float direct_damage=0,dot_damage=0,ap_bonus=0,ap_dot_bonus=0;};
struct SpellMgr {
    using SpellBonusMap=std::map<uint32,SpellBonusEntry>;
    SpellBonusMap mSpellBonusMap;
    uint32 GetFirstSpellInChain(uint32 id)const{auto* spell=GetSpellInfo(id);return spell?spell->GetFirstRankSpell()->Id:0;}
    SpellBonusEntry const* GetSpellBonusData(uint32)const;

    using SpellChainMap=std::map<uint32,SpellChainNode>;
    SpellChainMap mSpellChains;
    std::map<uint32,SpellInfo*> mSpellInfoMap;
    void UnloadSpellInfoChains();void LoadSpellTalentRanks();void LoadSpellRanks();
    std::vector<std::vector<uint32>> LoadClientSpellRankChains()const;
    void LoadSpellData(){ClientDBC dbc;assert(dbc.Load("/data/dbc/Spell.dbc",234));for(uint32 i=0;i<dbc.GetRecordCount();++i){auto r=dbc.GetRecord(i);auto& spell=info[r.GetUInt32(0)];spell.Id=r.GetUInt32(0);spell.ProcFlags=r.GetUInt32(34);spell.ProcChance=r.GetUInt32(35);spell.ProcCharges=r.GetUInt32(36);spell.ManaCost=r.GetUInt32(42);spell.ManaCostPercentage=r.GetUInt32(204);spell.SpellFamilyName=r.GetUInt32(208);spell.SpellFamilyFlags=flag96(r.GetUInt32(209),r.GetUInt32(210),r.GetUInt32(211));for(unsigned e=0;e<3;++e)spell.Effects[e]={r.GetUInt32(71+e),r.GetUInt32(95+e),flag96(r.GetUInt32(122+e*3),r.GetUInt32(123+e*3),r.GetUInt32(124+e*3))};spell.first=&spell;mSpellInfoMap[spell.Id]=&spell;}}

    std::map<uint32,SpellInfo> info;std::map<uint32,SpellProcEntry> procs;
    SpellInfo const* GetSpellInfo(uint32 id)const{auto it=info.find(id);return it==info.end()?nullptr:&it->second;}
    SpellProcEntry const* GetSpellProcEntry(uint32 spellId,bool=false)const{@REACH_LOOKUP@ auto id=spellId;auto it=procs.find(id);return it==procs.end()?nullptr:&it->second;}
    SpellProcEntry const* GetSpellProcEntryForActor(uint32 spellId, Player const* actor)const{(void)actor;@SCOPED@ return GetSpellProcEntry(spellId);}
    bool CanSpellTriggerProcOnEvent(SpellProcEntry const&,ProcEventInfo&)const;
    void LoadCaptured(Query* result){procs.clear();auto& mSpellProcMap=procs;std::unordered_map<uint32,SpellProcEntry> procRows;uint32 count=0;
@LOADER@
        assert(count==29);
    }
void GenerateDefaults()
    {
        auto& mSpellProcMap=procs;
        std::map<uint32,uint32> _spellTwinSources;
        std::vector<SpellInfo const*> mSpellInfoMap;
        for (auto const& [id,spell] : info) mSpellInfoMap.push_back(&spell);
        uint32 count=0;
        @AUTO@
    }
}manager;
@NATIVE_RANKS@
@BONUS_LOOKUP@
@GATE@
int main()
{
    manager.LoadSpellData();sTalentStore.Load();
@RANK_ROWS@
    manager.LoadSpellRanks();
@BENEDICTION_METADATA@
@BONUS_ROWS@
    std::set<uint32> scope={@SCOPE_IDS@},seen;
    std::ofstream receipt(std::getenv("STORM_RANK_OUTPUT"));assert(receipt);
    receipt<<"[";bool comma=false;
    for(uint32 id:scope){auto* spell=manager.GetSpellInfo(id);assert(spell);for(auto* rank=spell->GetFirstRankSpell();rank;rank=rank->GetNextRankSpell()){if(!seen.insert(rank->Id).second)continue;receipt<<(comma?",":"")<<"["<<rank->GetFirstRankSpell()->Id<<","<<rank->Id<<","<<(rank->ChainEntry?unsigned(rank->ChainEntry->rank):1)<<"]";comma=true;}}
    receipt<<"]";

    Query query;
@ROWS@
    manager.LoadCaptured(&query);
    auto count=manager.procs.size();assert(count>=26);
    query.index=0;manager.LoadCaptured(&query);assert(manager.procs.size()==count);
    InitTriggerAuraData();
    for(uint32 id:{15259u,15307u,15308u})manager.info[id].Effects[1].SpellClassMask=flag96(0x00808000,0x00080000,0x40);
    manager.info[965738].ProcCharges=1;
    manager.GenerateDefaults();
    count=manager.procs.size();manager.GenerateDefaults();assert(manager.procs.size()==count);
    Player owner;Unit actor{&owner},target;ProcEventInfo event;event.actor=&actor;event.target=&target;
    auto const* reach=manager.GetSpellProcEntry(817323);assert(reach);
    assert(reach->Chance==33&&reach->Cooldown==Milliseconds(15000)&&reach->DisableEffectsMask==1);
    event.info=manager.GetSpellInfo(686);event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_HIT;
    event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;event.hit=PROC_HIT_NORMAL;event.school=32;
    for(float distance:{0.f,19.f,20.f,20.01f,100.f}){
        actor.distance=distance;assert(manager.CanSpellTriggerProcOnEvent(*reach,event)==(distance>20));
    }
    actor.distance=21;
    for(unsigned school:{1u,4u,8u,16u,32u,64u,36u}){event.damage.school=school;event.school=school;assert(manager.CanSpellTriggerProcOnEvent(*reach,event)==(school!=1));}
    event.damage.school=32;event.school=32;event.damage.amount=0;assert(!manager.CanSpellTriggerProcOnEvent(*reach,event));event.damage.amount=100;
    event.damage.kind=2;assert(!manager.CanSpellTriggerProcOnEvent(*reach,event));event.damage.kind=SPELL_DIRECT_DAMAGE;
    event.flags=PROC_FLAG_DONE_PERIODIC;assert(!manager.CanSpellTriggerProcOnEvent(*reach,event));event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
    for(unsigned hit:{uint32(PROC_HIT_NORMAL),uint32(PROC_HIT_CRITICAL),uint32(PROC_HIT_MISS),uint32(PROC_HIT_ABSORB)}){event.hit=hit;assert(manager.CanSpellTriggerProcOnEvent(*reach,event)==(hit==PROC_HIT_NORMAL||hit==PROC_HIT_CRITICAL));}
    event.hit=PROC_HIT_NORMAL;event.type=PROC_SPELL_TYPE_HEAL;assert(!manager.CanSpellTriggerProcOnEvent(*reach,event));event.type=PROC_SPELL_TYPE_DAMAGE;
    owner.realm=false;assert(!manager.CanSpellTriggerProcOnEvent(*reach,event));owner.realm=true;
    actor.valid=false;assert(!manager.CanSpellTriggerProcOnEvent(*reach,event));actor.valid=true;
    event.actor=nullptr;assert(!manager.CanSpellTriggerProcOnEvent(*reach,event));event.actor=&actor;
    event.target=nullptr;assert(!manager.CanSpellTriggerProcOnEvent(*reach,event));event.target=&target;
    event.damage={};actor.distance=100;
    auto const& ward = manager.procs.at(6346);
    assert(ward.ProcFlags == (PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS | PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS | PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG | PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG) && ward.Charges == 1 && ward.Chance == 100 && ward.HitMask == PROC_HIT_IMMUNE);
    event.info = manager.GetSpellInfo(5782);event.school = 32;event.type = PROC_SPELL_TYPE_NO_DMG_HEAL;event.phase = PROC_SPELL_PHASE_HIT;event.hit = PROC_HIT_IMMUNE;
    for (uint32 flags : {uint32(PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG), uint32(PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG)})
    {
        event.flags = flags;
        assert(manager.CanSpellTriggerProcOnEvent(ward, event));
        event.hit=PROC_HIT_NORMAL;assert(!manager.CanSpellTriggerProcOnEvent(ward,event));event.hit=PROC_HIT_IMMUNE;
    }

    for(auto [id,chance]:{std::pair{15259u,2u},std::pair{15307u,4u},std::pair{15308u,6u}})
    {
        auto const& proc=manager.procs.at(id);
        assert(proc.Chance==chance);
        assert(proc.SpellFamilyName==6);
        assert(proc.SpellFamilyMask[0]==0x00808000&&proc.SpellFamilyMask[1]==0x00080000&&proc.SpellFamilyMask[2]==0x40);
        for(unsigned spell:{589u,15407u,49821u})
        {
            event.info=manager.GetSpellInfo(spell);assert(event.info);
            event.flags=PROC_FLAG_DONE_PERIODIC;event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_HIT;event.school=32;event.hit=PROC_HIT_NORMAL;
            if (!manager.CanSpellTriggerProcOnEvent(proc,event))
                std::cerr << "failed talent=" << id << " spell=" << spell << " flags=" << proc.ProcFlags
                    << " family=" << event.info->SpellFamilyName << " mask=" << event.info->SpellFamilyFlags[0]
                    << "," << event.info->SpellFamilyFlags[1] << "," << event.info->SpellFamilyFlags[2] << std::endl;
            assert(manager.CanSpellTriggerProcOnEvent(proc,event));
            event.hit=PROC_HIT_CRITICAL;assert(manager.CanSpellTriggerProcOnEvent(proc,event));
        }
        event.info=manager.GetSpellInfo(686);assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        event.info=manager.GetSpellInfo(589);event.type=PROC_SPELL_TYPE_HEAL;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
    }

    for (auto [id, chance] : {std::pair{18094u, 4u}, std::pair{18095u, 8u}})
    {
        auto const& nightfall = manager.procs.at(id);
        assert(nightfall.Chance == chance && nightfall.Cooldown == Milliseconds(5000));
        assert(nightfall.SpellPhaseMask == PROC_SPELL_PHASE_HIT && nightfall.Charges == 0);
        for (uint32 root : {172u, 689u, 1120u, 47897u, 47960u})
            for (auto* rank = manager.GetSpellInfo(root); rank; rank = rank->GetNextRankSpell())
            {
                event.info = rank;
                event.type = PROC_SPELL_TYPE_DAMAGE;
                event.phase = PROC_SPELL_PHASE_HIT;
                event.school = 32;
                for (uint32 flags : {uint32(PROC_FLAG_DONE_PERIODIC), uint32(PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG)})
                {
                    event.flags = flags;
                    assert(manager.CanSpellTriggerProcOnEvent(nightfall, event));
                }
                event.phase = PROC_SPELL_PHASE_CAST;
                assert(!manager.CanSpellTriggerProcOnEvent(nightfall, event));
                event.phase = PROC_SPELL_PHASE_HIT;
                event.type = PROC_SPELL_TYPE_HEAL;
                assert(!manager.CanSpellTriggerProcOnEvent(nightfall, event));
            }
    }

    auto const& free=manager.procs.at(965738);
    assert(free.Charges==1&&free.Chance==100&&free.SpellPhaseMask==PROC_SPELL_PHASE_CAST&&free.DisableEffectsMask==3);
    event.info=manager.GetSpellInfo(8092);event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_CAST;
    assert(manager.CanSpellTriggerProcOnEvent(free,event));
    event.phase=PROC_SPELL_PHASE_HIT;assert(!manager.CanSpellTriggerProcOnEvent(free,event));
    event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_CAST;event.hit=PROC_HIT_NORMAL;
    for(unsigned id:{47258u,47259u,47260u}){
        auto const* scoped=manager.GetSpellProcEntryForActor(id,&owner);assert(scoped);
        for(unsigned cast:{17962u,8092u,30283u,17877u}){event.info=manager.GetSpellInfo(cast);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(*scoped,event));}
        assert(scoped->Chance==100);event.phase=PROC_SPELL_PHASE_HIT;assert(!manager.CanSpellTriggerProcOnEvent(*scoped,event));event.phase=PROC_SPELL_PHASE_CAST;
        owner.realm=false;assert(manager.GetSpellProcEntryForActor(id,&owner)==manager.GetSpellProcEntry(id));owner.realm=true;assert(manager.GetSpellProcEntryForActor(id,nullptr)==manager.GetSpellProcEntry(id));
    }

    for(unsigned id:{54274u,54276u,54277u}){
        auto const* original=manager.GetSpellProcEntry(id);auto const* adjusted=manager.GetSpellProcEntryForActor(id,&owner);assert(original&&adjusted);
        assert(!(original->SpellFamilyMask[0]&128));assert(adjusted->SpellFamilyMask[0]==(original->SpellFamilyMask[0]|128));assert(adjusted->AttributesMask&PROC_ATTR_REQ_SPELLMOD);assert(adjusted->Charges==original->Charges&&adjusted->Cooldown==original->Cooldown);
        event.info=manager.GetSpellInfo(17877);event.phase=PROC_SPELL_PHASE_CAST;assert(manager.CanSpellTriggerProcOnEvent(*adjusted,event));
        owner.realm=false;assert(manager.GetSpellProcEntryForActor(id,&owner)==original);owner.realm=true;
    }

    for (uint32 helper : {71162u, 71165u})
    {
        auto const* original = manager.GetSpellProcEntry(helper);
        auto const* adjusted = manager.GetSpellProcEntryForActor(helper, &owner);
        assert(original && adjusted);
        assert((adjusted->SpellFamilyMask[0] & 1) && (adjusted->SpellFamilyMask[2] & 256));
        assert(!(adjusted->AttributesMask & PROC_ATTR_REQ_SPELLMOD));
        assert(adjusted->Chance == 100 && adjusted->Charges == 3);
        assert(adjusted->SpellPhaseMask == PROC_SPELL_PHASE_CAST);
        assert(adjusted->Cooldown == original->Cooldown && adjusted->ProcFlags == original->ProcFlags);
        event.flags = PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
        event.type = PROC_SPELL_TYPE_DAMAGE; event.phase = PROC_SPELL_PHASE_CAST; event.hit = 0;
        for (uint32 root : {686u, 29722u, 6353u, 954611u})
            for (auto* rank = manager.GetSpellInfo(root); rank; rank = rank->GetNextRankSpell())
            {
                event.info = rank;
                assert(manager.CanSpellTriggerProcOnEvent(*adjusted, event));
                event.phase = PROC_SPELL_PHASE_HIT;
                assert(!manager.CanSpellTriggerProcOnEvent(*adjusted, event));
                event.phase = PROC_SPELL_PHASE_CAST;
            }
        for (uint32 wrong : {172u, 8092u, 589u, 17877u, 47897u})
        {
            event.info = manager.GetSpellInfo(wrong);
            assert(!manager.CanSpellTriggerProcOnEvent(*adjusted, event));
        }
        owner.realm = false; assert(manager.GetSpellProcEntryForActor(helper,&owner) == original);
        owner.realm = true; assert(manager.GetSpellProcEntryForActor(helper,nullptr) == original);
    }

    for (auto [id, chance] : {std::pair{34935u, 8u}, std::pair{34938u, 16u}, std::pair{34939u, 25u}})
    {
        auto const& backlash = manager.procs.at(id);
        assert(backlash.Chance == chance && backlash.Cooldown == Milliseconds(8000));
        assert(backlash.ProcFlags == 680 && backlash.Charges == 0);
        event.info = nullptr; event.type = PROC_SPELL_TYPE_DAMAGE;
        event.phase = PROC_SPELL_PHASE_HIT; event.school = 1;
        for (uint32 flags : {uint32(PROC_FLAG_TAKEN_MELEE_AUTO_ATTACK),
            uint32(PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS), uint32(PROC_FLAG_TAKEN_RANGED_AUTO_ATTACK),
            uint32(PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS)})
        {
            event.flags = flags;
            for (uint32 hit : {uint32(PROC_HIT_NORMAL), uint32(PROC_HIT_CRITICAL), uint32(PROC_HIT_ABSORB)})
            {
                event.hit = hit; assert(manager.CanSpellTriggerProcOnEvent(backlash, event));
            }
            for (uint32 hit : {uint32(PROC_HIT_MISS), uint32(PROC_HIT_DODGE), uint32(PROC_HIT_PARRY)})
            {
                event.hit = hit; assert(!manager.CanSpellTriggerProcOnEvent(backlash, event));
            }
        }
        event.hit = PROC_HIT_NORMAL; event.flags = PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG;
        assert(!manager.CanSpellTriggerProcOnEvent(backlash, event));
        event.flags = PROC_FLAG_DONE_MELEE_AUTO_ATTACK;
        assert(!manager.CanSpellTriggerProcOnEvent(backlash, event));
    }
    auto const& backlashCharge = manager.procs.at(34936);
    assert(backlashCharge.Charges == 1 && backlashCharge.AttributesMask == PROC_ATTR_REQ_SPELLMOD);
    event.flags = PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
    event.type = PROC_SPELL_TYPE_DAMAGE; event.phase = PROC_SPELL_PHASE_CAST; event.hit = 0;
    for (uint32 root : {686u, 29722u})
        for (auto* rank = manager.GetSpellInfo(root); rank; rank = rank->GetNextRankSpell())
        {
            event.info = rank; assert(manager.CanSpellTriggerProcOnEvent(backlashCharge, event));
            event.phase = PROC_SPELL_PHASE_HIT;
            assert(!manager.CanSpellTriggerProcOnEvent(backlashCharge, event));
            event.phase = PROC_SPELL_PHASE_CAST;
        }
    for (uint32 wrong : {172u, 8092u, 17877u, 6353u})
    {
        event.info = manager.GetSpellInfo(wrong);
        assert(!manager.CanSpellTriggerProcOnEvent(backlashCharge, event));
    }

    for (auto [id,chance] : {std::pair{17793u,20u},std::pair{17796u,40u},std::pair{17801u,60u},std::pair{17802u,80u},std::pair{17803u,100u}})
    {
        auto const& improved = manager.procs.at(id);
        assert(improved.Chance == chance && improved.SpellFamilyName == 5);
        event.flags = PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
        event.type = PROC_SPELL_TYPE_DAMAGE; event.phase = PROC_SPELL_PHASE_HIT;
        for (auto* bolt = manager.GetSpellInfo(686);bolt;bolt=bolt->GetNextRankSpell())
        {
            event.info = bolt;
            for (uint32 hit : {uint32(PROC_HIT_NORMAL),uint32(PROC_HIT_CRITICAL)})
            {
                event.hit = hit; assert(manager.CanSpellTriggerProcOnEvent(improved,event));
            }
            event.hit = PROC_HIT_MISS; assert(!manager.CanSpellTriggerProcOnEvent(improved,event));
        }
        event.hit = PROC_HIT_NORMAL;
        for (uint32 wrong : {172u,8092u,17877u,29722u})
        {
            event.info = manager.GetSpellInfo(wrong);
            assert(!manager.CanSpellTriggerProcOnEvent(improved,event));
        }
    }

    for (auto* rank = manager.GetSpellInfo(34914); rank; rank = rank->GetNextRankSpell())
    {
        auto const& touch = manager.procs.at(rank->Id);
        assert(touch.Chance == 100 && touch.Charges == 0 && touch.Cooldown == Milliseconds(0));
        event.flags = PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG;
        event.type = PROC_SPELL_TYPE_DAMAGE;
        event.phase = PROC_SPELL_PHASE_HIT;
        event.school = 32;
        for (auto* mind = manager.GetSpellInfo(8092); mind; mind = mind->GetNextRankSpell())
        {
            event.info = mind;
            for (uint32 hit : {uint32(PROC_HIT_NORMAL), uint32(PROC_HIT_CRITICAL)})
            {
                event.hit = hit;
                assert(manager.CanSpellTriggerProcOnEvent(touch, event));
            }
            event.hit = PROC_HIT_MISS;
            assert(!manager.CanSpellTriggerProcOnEvent(touch, event));
        }
        event.hit = PROC_HIT_NORMAL;
        for (uint32 wrong : {686u, 589u, 32379u, 34914u, 172u})
        {
            event.info = manager.GetSpellInfo(wrong);
            assert(!manager.CanSpellTriggerProcOnEvent(touch, event));
        }
        event.info = manager.GetSpellInfo(8092);
        event.flags = PROC_FLAG_TAKEN_PERIODIC;
        assert(!manager.CanSpellTriggerProcOnEvent(touch, event));
    }

    auto const& embrace = manager.procs.at(15286);
    assert(embrace.Chance == 100 && embrace.Charges == 0 && embrace.Cooldown == Milliseconds(0));
    event.type = PROC_SPELL_TYPE_DAMAGE;
    event.phase = PROC_SPELL_PHASE_HIT;
    event.school = 32;
    for (uint32 root : {8092u, 32379u, 589u, 34914u})
        for (auto* rank = manager.GetSpellInfo(root); rank; rank = rank->GetNextRankSpell())
        {
            event.info = rank;
            event.flags = root == 589 || root == 34914 ? PROC_FLAG_DONE_PERIODIC :
                PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
            for (uint32 hit : {uint32(PROC_HIT_NORMAL), uint32(PROC_HIT_CRITICAL)})
            {
                event.hit = hit;
                assert(manager.CanSpellTriggerProcOnEvent(embrace, event));
            }
            event.hit = PROC_HIT_MISS;
            assert(!manager.CanSpellTriggerProcOnEvent(embrace, event));
        }
    event.hit = PROC_HIT_NORMAL;
    for (uint32 wrong : {686u, 172u, 17877u, 47897u, 27243u})
    {
        event.info = manager.GetSpellInfo(wrong);
        event.flags = PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
        assert(!manager.CanSpellTriggerProcOnEvent(embrace, event));
    }

    for (uint32 id : {20101u, 20102u, 20103u})
    {
        auto const& benediction = manager.procs.at(id);
        if (benediction.ProcFlags != PROC_FLAG_KILL || benediction.Chance != 101 ||
            benediction.Charges != 0 || benediction.Cooldown != Milliseconds(5000))
            std::fprintf(stderr, "Benediction %u flags=%llu chance=%f charges=%u cooldown=%lld\n", id,
                static_cast<unsigned long long>(benediction.ProcFlags), double(benediction.Chance),
                unsigned(benediction.Charges), static_cast<long long>(benediction.Cooldown.count()));
        assert(benediction.ProcFlags == PROC_FLAG_KILL && benediction.Chance == 101 &&
            benediction.Charges == 0 && benediction.Cooldown == Milliseconds(5000));
        event.flags = PROC_FLAG_KILL;
        event.type = PROC_SPELL_TYPE_DAMAGE;
        event.phase = PROC_SPELL_PHASE_HIT;
        event.hit = PROC_HIT_NORMAL;
        event.info = nullptr;
        assert(manager.CanSpellTriggerProcOnEvent(benediction, event));
        event.info = manager.GetSpellInfo(686);
        assert(manager.CanSpellTriggerProcOnEvent(benediction, event));
        event.flags = PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
        assert(!manager.CanSpellTriggerProcOnEvent(benediction, event));
    }

}

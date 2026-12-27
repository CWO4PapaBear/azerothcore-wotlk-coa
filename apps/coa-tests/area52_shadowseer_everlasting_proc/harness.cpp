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
constexpr unsigned SPELL_SCHOOL_MASK_HOLY=2;
constexpr int EFFECT_1=1,EFFECT_2=2,MAX_SPELL_EFFECTS=3,SPELL_SCHOOL_MASK_ALL=127,SPELL_SCHOOL_MASK_MAGIC=126,BASE_ATTACK=0,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0,SPELLFAMILY_PALADIN=10;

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
std::map<uint32,uint32> nativeRoots;
struct Player {
    bool realm=true,honor=true;
    std::map<uint32,std::vector<uint32>> origins;
    bool isHonorOrXPTarget(Unit*)const{return honor;}
    std::vector<uint32> GetSpellInteractionOrigins(uint32 id)const{auto it=origins.find(id);return it==origins.end()?std::vector<uint32>{}:it->second;}
    bool MatchesSpellInteraction(uint32 id,uint32 root)const{auto i=nativeRoots.find(id);return (i==nativeRoots.end()?id:i->second)==root;}
};
struct Unit {Player* player=nullptr;Player* ToPlayer()const{return player;}bool IsValidAttackTarget(Unit*)const{return true;}float GetExactDist(Unit*)const{return 100;}};
namespace AscensionFreePick {bool Enabled(){return true;}bool Applies(Player const* p){return p&&p->realm;}}
namespace AscensionMysticEnchant {bool DefiasPistolProcEligible(Player*,uint32){return false;}}
struct DamageInfo {uint32 GetDamage()const{return 100;}int GetAttackType()const{return BASE_ATTACK;}uint32 GetSchoolMask()const{return 8;}int GetDamageType()const{return SPELL_DIRECT_DAMAGE;}};
struct HealInfo{uint32 GetHeal()const{return 0;}};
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
    SpellProcEntry const* GetSpellProcEntry(uint32 id,bool=false)const{auto it=procs.find(id);return it==procs.end()?nullptr:&it->second;}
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

{
 nativeRoots[57]=57;nativeRoots[89]=89;nativeRoots[130]=130;nativeRoots[172]=172;nativeRoots[6222]=172;nativeRoots[6223]=172;nativeRoots[7648]=172;nativeRoots[11671]=172;nativeRoots[11672]=172;nativeRoots[25311]=172;nativeRoots[27216]=172;nativeRoots[47812]=172;nativeRoots[47813]=172;nativeRoots[348]=348;nativeRoots[707]=348;nativeRoots[1094]=348;nativeRoots[2941]=348;nativeRoots[11665]=348;nativeRoots[11667]=348;nativeRoots[11668]=348;nativeRoots[25309]=348;nativeRoots[27215]=348;nativeRoots[47810]=348;nativeRoots[47811]=348;nativeRoots[370]=370;nativeRoots[8012]=370;nativeRoots[527]=527;nativeRoots[988]=527;nativeRoots[543]=543;nativeRoots[8457]=543;nativeRoots[8458]=543;nativeRoots[10223]=543;nativeRoots[10225]=543;nativeRoots[27128]=543;nativeRoots[43010]=543;nativeRoots[589]=589;nativeRoots[594]=589;nativeRoots[970]=589;nativeRoots[992]=589;nativeRoots[2767]=589;nativeRoots[10892]=589;nativeRoots[10893]=589;nativeRoots[10894]=589;nativeRoots[25367]=589;nativeRoots[25368]=589;nativeRoots[48124]=589;nativeRoots[48125]=589;nativeRoots[603]=603;nativeRoots[30910]=603;nativeRoots[47867]=603;nativeRoots[686]=686;nativeRoots[695]=686;nativeRoots[705]=686;nativeRoots[1088]=686;nativeRoots[1106]=686;nativeRoots[7641]=686;nativeRoots[11659]=686;nativeRoots[11660]=686;nativeRoots[11661]=686;nativeRoots[25307]=686;nativeRoots[27209]=686;nativeRoots[47808]=686;nativeRoots[47809]=686;nativeRoots[687]=687;nativeRoots[696]=687;nativeRoots[706]=687;nativeRoots[1086]=687;nativeRoots[11733]=687;nativeRoots[11734]=687;nativeRoots[11735]=687;nativeRoots[27260]=687;nativeRoots[47793]=687;nativeRoots[47889]=687;nativeRoots[689]=689;nativeRoots[699]=689;nativeRoots[709]=689;nativeRoots[7651]=689;nativeRoots[11699]=689;nativeRoots[11700]=689;nativeRoots[27219]=689;nativeRoots[27220]=689;nativeRoots[47857]=689;nativeRoots[691]=691;nativeRoots[693]=693;nativeRoots[20752]=693;nativeRoots[20755]=693;nativeRoots[20756]=693;nativeRoots[20757]=693;nativeRoots[27238]=693;nativeRoots[47884]=693;nativeRoots[697]=697;nativeRoots[698]=698;nativeRoots[712]=712;nativeRoots[755]=755;nativeRoots[3698]=755;nativeRoots[3699]=755;nativeRoots[3700]=755;nativeRoots[11693]=755;nativeRoots[11694]=755;nativeRoots[11695]=755;nativeRoots[27259]=755;nativeRoots[47856]=755;nativeRoots[1120]=1120;nativeRoots[8288]=1120;nativeRoots[8289]=1120;nativeRoots[11675]=1120;nativeRoots[27217]=1120;nativeRoots[47855]=1120;nativeRoots[1122]=1122;nativeRoots[1243]=1243;nativeRoots[1244]=1243;nativeRoots[1245]=1243;nativeRoots[2791]=1243;nativeRoots[10937]=1243;nativeRoots[21562]=1243;nativeRoots[10938]=1243;nativeRoots[21564]=1243;nativeRoots[25389]=1243;nativeRoots[25392]=1243;nativeRoots[48161]=1243;nativeRoots[48162]=1243;nativeRoots[1454]=1454;nativeRoots[1459]=1459;nativeRoots[1460]=1459;nativeRoots[1461]=1459;nativeRoots[10156]=1459;nativeRoots[10157]=1459;nativeRoots[23028]=1459;nativeRoots[27126]=1459;nativeRoots[27127]=1459;nativeRoots[42995]=1459;nativeRoots[43002]=1459;nativeRoots[1490]=1490;nativeRoots[11721]=1490;nativeRoots[11722]=1490;nativeRoots[27228]=1490;nativeRoots[47865]=1490;nativeRoots[1706]=1706;nativeRoots[1949]=1949;nativeRoots[11683]=1949;nativeRoots[11684]=1949;nativeRoots[27213]=1949;nativeRoots[47823]=1949;nativeRoots[1953]=1953;nativeRoots[2139]=2139;nativeRoots[2362]=2362;nativeRoots[17727]=2362;nativeRoots[17728]=2362;nativeRoots[28172]=2362;nativeRoots[47886]=2362;nativeRoots[47888]=2362;nativeRoots[2825]=2825;nativeRoots[3026]=3026;nativeRoots[3716]=3716;nativeRoots[7809]=3716;nativeRoots[7810]=3716;nativeRoots[7811]=3716;nativeRoots[11774]=3716;nativeRoots[11775]=3716;nativeRoots[27270]=3716;nativeRoots[47984]=3716;nativeRoots[4526]=4526;nativeRoots[4987]=4987;nativeRoots[6201]=6201;nativeRoots[6202]=6201;nativeRoots[5699]=6201;nativeRoots[11729]=6201;nativeRoots[11730]=6201;nativeRoots[27230]=6201;nativeRoots[47871]=6201;nativeRoots[47878]=6201;nativeRoots[5720]=5720;nativeRoots[5723]=5723;nativeRoots[5740]=5740;nativeRoots[6219]=5740;nativeRoots[11677]=5740;nativeRoots[11678]=5740;nativeRoots[27212]=5740;nativeRoots[47819]=5740;nativeRoots[47820]=5740;nativeRoots[5782]=5782;nativeRoots[6213]=5782;nativeRoots[6215]=5782;nativeRoots[5857]=5857;nativeRoots[11681]=5857;nativeRoots[11682]=5857;nativeRoots[27214]=5857;nativeRoots[47822]=5857;nativeRoots[6143]=6143;nativeRoots[8461]=6143;nativeRoots[8462]=6143;nativeRoots[10177]=6143;nativeRoots[28609]=6143;nativeRoots[32796]=6143;nativeRoots[43012]=6143;nativeRoots[6203]=6203;nativeRoots[6229]=6229;nativeRoots[11739]=6229;nativeRoots[11740]=6229;nativeRoots[28610]=6229;nativeRoots[47890]=6229;nativeRoots[47891]=6229;nativeRoots[6262]=6262;nativeRoots[6263]=6263;nativeRoots[6346]=6346;nativeRoots[6353]=6353;nativeRoots[17924]=6353;nativeRoots[27211]=6353;nativeRoots[30545]=6353;nativeRoots[47824]=6353;nativeRoots[47825]=6353;nativeRoots[6358]=6358;nativeRoots[6360]=6360;nativeRoots[7813]=6360;nativeRoots[11784]=6360;nativeRoots[11785]=6360;nativeRoots[27275]=6360;nativeRoots[6366]=6366;nativeRoots[17951]=6366;nativeRoots[17952]=6366;nativeRoots[17953]=6366;nativeRoots[27250]=6366;nativeRoots[60219]=6366;nativeRoots[60220]=6366;nativeRoots[7720]=7720;nativeRoots[7812]=7812;nativeRoots[19438]=7812;nativeRoots[19440]=7812;nativeRoots[19441]=7812;nativeRoots[19442]=7812;nativeRoots[19443]=7812;nativeRoots[27273]=7812;nativeRoots[47985]=7812;nativeRoots[47986]=7812;nativeRoots[7814]=7814;nativeRoots[7815]=7814;nativeRoots[7816]=7814;nativeRoots[11778]=7814;nativeRoots[11779]=7814;nativeRoots[11780]=7814;nativeRoots[27274]=7814;nativeRoots[47991]=7814;nativeRoots[47992]=7814;nativeRoots[7870]=7870;nativeRoots[8092]=8092;nativeRoots[8102]=8092;nativeRoots[8103]=8092;nativeRoots[8104]=8092;nativeRoots[8105]=8092;nativeRoots[8106]=8092;nativeRoots[10945]=8092;nativeRoots[10946]=8092;nativeRoots[10947]=8092;nativeRoots[25372]=8092;nativeRoots[25375]=8092;nativeRoots[48126]=8092;nativeRoots[48127]=8092;nativeRoots[8273]=8273;nativeRoots[10060]=10060;nativeRoots[11232]=11232;nativeRoots[12500]=11232;nativeRoots[12501]=11232;nativeRoots[11732]=11732;nativeRoots[12051]=12051;nativeRoots[12472]=12472;nativeRoots[14751]=14751;nativeRoots[15090]=15090;nativeRoots[15259]=15259;nativeRoots[15307]=15259;nativeRoots[15308]=15259;nativeRoots[15260]=15260;nativeRoots[15327]=15260;nativeRoots[15328]=15260;nativeRoots[15286]=15286;nativeRoots[15290]=15290;nativeRoots[15407]=15407;nativeRoots[17311]=15407;nativeRoots[17312]=15407;nativeRoots[17313]=15407;nativeRoots[17314]=15407;nativeRoots[18807]=15407;nativeRoots[25387]=15407;nativeRoots[48155]=15407;nativeRoots[48156]=15407;nativeRoots[15473]=15473;nativeRoots[17322]=17322;nativeRoots[17323]=17322;nativeRoots[817323]=17322;nativeRoots[17735]=17735;nativeRoots[17750]=17735;nativeRoots[17751]=17735;nativeRoots[17752]=17735;nativeRoots[27271]=17735;nativeRoots[33701]=17735;nativeRoots[47989]=17735;nativeRoots[47990]=17735;nativeRoots[17767]=17767;nativeRoots[17850]=17767;nativeRoots[17851]=17767;nativeRoots[17852]=17767;nativeRoots[17853]=17767;nativeRoots[17854]=17767;nativeRoots[27272]=17767;nativeRoots[47987]=17767;nativeRoots[47988]=17767;nativeRoots[17778]=17778;nativeRoots[17779]=17778;nativeRoots[17780]=17778;nativeRoots[17788]=17788;nativeRoots[17789]=17788;nativeRoots[17790]=17788;nativeRoots[17793]=17793;nativeRoots[17796]=17793;nativeRoots[17801]=17793;nativeRoots[17802]=17793;nativeRoots[17803]=17793;nativeRoots[17800]=17800;nativeRoots[17810]=17810;nativeRoots[17811]=17810;nativeRoots[17812]=17810;nativeRoots[17877]=17877;nativeRoots[18867]=17877;nativeRoots[18868]=17877;nativeRoots[18869]=17877;nativeRoots[18870]=17877;nativeRoots[18871]=17877;nativeRoots[27263]=17877;nativeRoots[30546]=17877;nativeRoots[47826]=17877;nativeRoots[47827]=17877;nativeRoots[17941]=17941;nativeRoots[17959]=17959;nativeRoots[59738]=17959;nativeRoots[59739]=17959;nativeRoots[59740]=17959;nativeRoots[59741]=17959;nativeRoots[18094]=18094;nativeRoots[18095]=18094;nativeRoots[18135]=18135;nativeRoots[18136]=18135;nativeRoots[818136]=18135;nativeRoots[18271]=18271;nativeRoots[18272]=18271;nativeRoots[18273]=18271;nativeRoots[18662]=18662;nativeRoots[18692]=18692;nativeRoots[18693]=18692;nativeRoots[18703]=18703;nativeRoots[18704]=18703;nativeRoots[18727]=18727;nativeRoots[18729]=18729;nativeRoots[18730]=18730;nativeRoots[18735]=18735;nativeRoots[18736]=18736;nativeRoots[18738]=18738;nativeRoots[18739]=18739;nativeRoots[18741]=18741;nativeRoots[18742]=18742;nativeRoots[19007]=19007;nativeRoots[19244]=19244;nativeRoots[19647]=19244;nativeRoots[19474]=19474;nativeRoots[19482]=19482;nativeRoots[19505]=19505;nativeRoots[19731]=19505;nativeRoots[19734]=19505;nativeRoots[19736]=19505;nativeRoots[27276]=19505;nativeRoots[27277]=19505;nativeRoots[48011]=19505;nativeRoots[20101]=20101;nativeRoots[20102]=20101;nativeRoots[20103]=20101;nativeRoots[20310]=20310;nativeRoots[20707]=20707;nativeRoots[20758]=20758;nativeRoots[20759]=20759;nativeRoots[20760]=20760;nativeRoots[20761]=20761;nativeRoots[20762]=20762;nativeRoots[20763]=20763;nativeRoots[20764]=20764;nativeRoots[20765]=20765;nativeRoots[20882]=20882;nativeRoots[21949]=21949;nativeRoots[22699]=22699;nativeRoots[22703]=22703;nativeRoots[23468]=23468;nativeRoots[23469]=23469;nativeRoots[23470]=23470;nativeRoots[23471]=23471;nativeRoots[23472]=23472;nativeRoots[23473]=23473;nativeRoots[23474]=23474;nativeRoots[23475]=23475;nativeRoots[23476]=23476;nativeRoots[23477]=23477;nativeRoots[23598]=23598;nativeRoots[27235]=27235;nativeRoots[27236]=27236;nativeRoots[27237]=27237;nativeRoots[27239]=27239;nativeRoots[27240]=27240;nativeRoots[27243]=27243;nativeRoots[47835]=27243;nativeRoots[47836]=27243;nativeRoots[27285]=27285;nativeRoots[47833]=27285;nativeRoots[47834]=27285;nativeRoots[28176]=28176;nativeRoots[28189]=28176;nativeRoots[47892]=28176;nativeRoots[47893]=28176;nativeRoots[28305]=28305;nativeRoots[28865]=28865;nativeRoots[29341]=29341;nativeRoots[29722]=29722;nativeRoots[300946]=29722;nativeRoots[300947]=29722;nativeRoots[300948]=29722;nativeRoots[300949]=29722;nativeRoots[32231]=29722;nativeRoots[47837]=29722;nativeRoots[47838]=29722;nativeRoots[29858]=29858;nativeRoots[30146]=30146;nativeRoots[30283]=30283;nativeRoots[30413]=30283;nativeRoots[30414]=30283;nativeRoots[47846]=30283;nativeRoots[47847]=30283;nativeRoots[30288]=30288;nativeRoots[30289]=30288;nativeRoots[30290]=30288;nativeRoots[30672]=30672;nativeRoots[30673]=30672;nativeRoots[30674]=30672;nativeRoots[31260]=31260;nativeRoots[31308]=31308;nativeRoots[31584]=31584;nativeRoots[31585]=31584;nativeRoots[31586]=31584;nativeRoots[31818]=31818;nativeRoots[32182]=32182;nativeRoots[32233]=32233;nativeRoots[32374]=32374;nativeRoots[32375]=32375;nativeRoots[32379]=32379;nativeRoots[32996]=32379;nativeRoots[48157]=32379;nativeRoots[48158]=32379;nativeRoots[32409]=32409;nativeRoots[32519]=32519;nativeRoots[32520]=32519;nativeRoots[32521]=32519;nativeRoots[32553]=32553;nativeRoots[32592]=32592;nativeRoots[32783]=32783;nativeRoots[32835]=32835;nativeRoots[33186]=33186;nativeRoots[33190]=33186;nativeRoots[33786]=33786;nativeRoots[34433]=34433;nativeRoots[34650]=34650;nativeRoots[34914]=34914;nativeRoots[34916]=34914;nativeRoots[34917]=34914;nativeRoots[48159]=34914;nativeRoots[48160]=34914;nativeRoots[34935]=34935;nativeRoots[34938]=34935;nativeRoots[34939]=34935;nativeRoots[34936]=34936;nativeRoots[34947]=34947;nativeRoots[34956]=34956;nativeRoots[34957]=34957;nativeRoots[34958]=34958;nativeRoots[35661]=35661;nativeRoots[35662]=35662;nativeRoots[35663]=35663;nativeRoots[35664]=35664;nativeRoots[35695]=35695;nativeRoots[35697]=35697;nativeRoots[35779]=35779;nativeRoots[38082]=38082;nativeRoots[39897]=39897;nativeRoots[41967]=41967;nativeRoots[42223]=42223;nativeRoots[42224]=42223;nativeRoots[42225]=42223;nativeRoots[42226]=42223;nativeRoots[42218]=42223;nativeRoots[47817]=42223;nativeRoots[47818]=42223;nativeRoots[42227]=42227;nativeRoots[43836]=43836;nativeRoots[47198]=47198;nativeRoots[47199]=47198;nativeRoots[47200]=47198;nativeRoots[47201]=47201;nativeRoots[47202]=47201;nativeRoots[47203]=47201;nativeRoots[47236]=47236;nativeRoots[47237]=47236;nativeRoots[47238]=47236;nativeRoots[47245]=47245;nativeRoots[47246]=47245;nativeRoots[47258]=47258;nativeRoots[47259]=47258;nativeRoots[47260]=47258;nativeRoots[47383]=47383;nativeRoots[71162]=47383;nativeRoots[71165]=47383;nativeRoots[47422]=47422;nativeRoots[47573]=47573;nativeRoots[47577]=47573;nativeRoots[47578]=47573;nativeRoots[47585]=47585;nativeRoots[47872]=47872;nativeRoots[47873]=47873;nativeRoots[47874]=47874;nativeRoots[47875]=47875;nativeRoots[47876]=47876;nativeRoots[47877]=47877;nativeRoots[47882]=47882;nativeRoots[47883]=47883;nativeRoots[47897]=47897;nativeRoots[61290]=47897;nativeRoots[954958]=47897;nativeRoots[954959]=47897;nativeRoots[954960]=47897;nativeRoots[954961]=47897;nativeRoots[954962]=47897;nativeRoots[47960]=47960;nativeRoots[61291]=47960;nativeRoots[954963]=47960;nativeRoots[954964]=47960;nativeRoots[954965]=47960;nativeRoots[954966]=47960;nativeRoots[954967]=47960;nativeRoots[48018]=48018;nativeRoots[48020]=48020;nativeRoots[48045]=48045;nativeRoots[53023]=48045;nativeRoots[954944]=48045;nativeRoots[954945]=48045;nativeRoots[954946]=48045;nativeRoots[954947]=48045;nativeRoots[954948]=48045;nativeRoots[48090]=48090;nativeRoots[48091]=48091;nativeRoots[48093]=48093;nativeRoots[48181]=48181;nativeRoots[59161]=48181;nativeRoots[59163]=48181;nativeRoots[59164]=48181;nativeRoots[48210]=48210;nativeRoots[49766]=49766;nativeRoots[49821]=49821;nativeRoots[53022]=49821;nativeRoots[954949]=49821;nativeRoots[954950]=49821;nativeRoots[954951]=49821;nativeRoots[954952]=49821;nativeRoots[954953]=49821;nativeRoots[50796]=50796;nativeRoots[59170]=50796;nativeRoots[59171]=50796;nativeRoots[59172]=50796;nativeRoots[53646]=53646;nativeRoots[54049]=54049;nativeRoots[54050]=54049;nativeRoots[54051]=54049;nativeRoots[54052]=54049;nativeRoots[54053]=54049;nativeRoots[54274]=54274;nativeRoots[54276]=54276;nativeRoots[54277]=54277;nativeRoots[54424]=54424;nativeRoots[57564]=54424;nativeRoots[57565]=54424;nativeRoots[57566]=54424;nativeRoots[57567]=54424;nativeRoots[54501]=54501;nativeRoots[54718]=54718;nativeRoots[55146]=55146;nativeRoots[55147]=55147;nativeRoots[55148]=55148;nativeRoots[55149]=55149;nativeRoots[55150]=55150;nativeRoots[55151]=55151;nativeRoots[55171]=55171;nativeRoots[55172]=55172;nativeRoots[55175]=55175;nativeRoots[55176]=55176;nativeRoots[55178]=55178;nativeRoots[55180]=55180;nativeRoots[55188]=55188;nativeRoots[55189]=55189;nativeRoots[55190]=55190;nativeRoots[55191]=55191;nativeRoots[55194]=55194;nativeRoots[55195]=55195;nativeRoots[57669]=57669;nativeRoots[57723]=57723;nativeRoots[57724]=57724;nativeRoots[57989]=57989;nativeRoots[58381]=58381;nativeRoots[59782]=59782;nativeRoots[60069]=60069;nativeRoots[60955]=60955;nativeRoots[60956]=60956;nativeRoots[61013]=61013;nativeRoots[61782]=61782;nativeRoots[61993]=61993;nativeRoots[62330]=62330;nativeRoots[62388]=62388;nativeRoots[63230]=63230;nativeRoots[63311]=63311;nativeRoots[63619]=63619;nativeRoots[64085]=64085;nativeRoots[72734]=72734;nativeRoots[84541]=84541;nativeRoots[84866]=84866;nativeRoots[85059]=85059;nativeRoots[86395]=86395;nativeRoots[86397]=86397;nativeRoots[86401]=86401;nativeRoots[91234]=91234;nativeRoots[92166]=92166;nativeRoots[92170]=92170;nativeRoots[92171]=92171;nativeRoots[92172]=92171;nativeRoots[92173]=92171;nativeRoots[92174]=92171;nativeRoots[92175]=92171;nativeRoots[92176]=92171;nativeRoots[92177]=92171;nativeRoots[92556]=92556;nativeRoots[92560]=92560;nativeRoots[92839]=92839;nativeRoots[92840]=92840;nativeRoots[273453]=273453;nativeRoots[273454]=273454;nativeRoots[273455]=273455;nativeRoots[273456]=273456;nativeRoots[273457]=273457;nativeRoots[273458]=273458;nativeRoots[273459]=273459;nativeRoots[273751]=273751;nativeRoots[273760]=273760;nativeRoots[276071]=276071;nativeRoots[276073]=276073;nativeRoots[410605]=410605;nativeRoots[411113]=411113;nativeRoots[411114]=411114;nativeRoots[411115]=411115;nativeRoots[411116]=411116;nativeRoots[414494]=414494;nativeRoots[414495]=414495;nativeRoots[414497]=414497;nativeRoots[414498]=414498;nativeRoots[414499]=414499;nativeRoots[500914]=500914;nativeRoots[652374]=652374;nativeRoots[701521]=701521;nativeRoots[760122]=760122;nativeRoots[760142]=760122;nativeRoots[760143]=760122;nativeRoots[760144]=760122;nativeRoots[760145]=760122;nativeRoots[760146]=760122;nativeRoots[760147]=760122;nativeRoots[760148]=760122;nativeRoots[760185]=760185;nativeRoots[760186]=760186;nativeRoots[760204]=760204;nativeRoots[760205]=760204;nativeRoots[760206]=760204;nativeRoots[760207]=760204;nativeRoots[760208]=760204;nativeRoots[760209]=760204;nativeRoots[760210]=760210;nativeRoots[760211]=760210;nativeRoots[760212]=760210;nativeRoots[760213]=760210;nativeRoots[760214]=760210;nativeRoots[760215]=760210;nativeRoots[760216]=760216;nativeRoots[761000]=761000;nativeRoots[780999]=780999;nativeRoots[781300]=781300;nativeRoots[781301]=781301;nativeRoots[781504]=781504;nativeRoots[781505]=781505;nativeRoots[801044]=801044;nativeRoots[811116]=811116;nativeRoots[814751]=814751;nativeRoots[814752]=814752;nativeRoots[815408]=815408;nativeRoots[817324]=817324;nativeRoots[820040]=820040;nativeRoots[828176]=828176;nativeRoots[830288]=830288;nativeRoots[830289]=830289;nativeRoots[830290]=830290;nativeRoots[832410]=832410;nativeRoots[854748]=854748;nativeRoots[886395]=886395;nativeRoots[917778]=917778;nativeRoots[917779]=917778;nativeRoots[918094]=918094;nativeRoots[954512]=954512;nativeRoots[954611]=954611;nativeRoots[954689]=954689;nativeRoots[954705]=954705;nativeRoots[954706]=954706;nativeRoots[954799]=954799;nativeRoots[954806]=954806;nativeRoots[954933]=954933;nativeRoots[957339]=957339;nativeRoots[965567]=965567;nativeRoots[965568]=965568;nativeRoots[965738]=965738;nativeRoots[965739]=965739;nativeRoots[965811]=965811;nativeRoots[965813]=965813;nativeRoots[965815]=965815;nativeRoots[965910]=965910;nativeRoots[965911]=965910;nativeRoots[966092]=966092;nativeRoots[966093]=966092;nativeRoots[966095]=966095;nativeRoots[966096]=966096;nativeRoots[973827]=973827;nativeRoots[975013]=975013;nativeRoots[975058]=975058;nativeRoots[977713]=977713;nativeRoots[977714]=977714;nativeRoots[977715]=977715;nativeRoots[977851]=977851;nativeRoots[977859]=977859;nativeRoots[978011]=978011;nativeRoots[982873]=982873;nativeRoots[982874]=982874;nativeRoots[991234]=991234;nativeRoots[997103]=997103;nativeRoots[997104]=997103;nativeRoots[997105]=997103;nativeRoots[997106]=997103;nativeRoots[997107]=997103;nativeRoots[997108]=997103;nativeRoots[997109]=997103;nativeRoots[997110]=997103;nativeRoots[997111]=997103;nativeRoots[997112]=997103;nativeRoots[1100172]=1100172;nativeRoots[1106222]=1100172;nativeRoots[1106223]=1100172;nativeRoots[1107648]=1100172;nativeRoots[1111671]=1100172;nativeRoots[1111672]=1100172;nativeRoots[1125311]=1100172;nativeRoots[1127216]=1100172;nativeRoots[1147812]=1100172;nativeRoots[1147813]=1100172;nativeRoots[1117877]=1117877;nativeRoots[1118867]=1117877;nativeRoots[1118868]=1117877;nativeRoots[1118869]=1117877;nativeRoots[1118870]=1117877;nativeRoots[1118871]=1117877;nativeRoots[1127263]=1117877;nativeRoots[1130546]=1117877;nativeRoots[1147826]=1117877;nativeRoots[1147827]=1117877;nativeRoots[1129341]=1129341;nativeRoots[1132375]=1132375;nativeRoots[1132592]=1132592;nativeRoots[1138082]=1138082;nativeRoots[1139897]=1139897;nativeRoots[1148210]=1148210;nativeRoots[1172734]=1172734;nativeRoots[1191234]=1191234;nativeRoots[1191235]=1191235;nativeRoots[1398160]=1398160;nativeRoots[1398212]=1398212;nativeRoots[1436397]=1436397;nativeRoots[1436401]=1436401;nativeRoots[2108015]=2108015;nativeRoots[2140123]=2140123;nativeRoots[2304799]=2304799;nativeRoots[2304806]=2304806;nativeRoots[3108015]=3108015;nativeRoots[3140123]=3140123;nativeRoots[3304806]=3304806;
 Player who;Unit actor{&who};ProcEventInfo event;event.actor=&actor;event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_NORMAL;
 for (uint32 id:{47201u,47202u,47203u})
 {
  auto const&proc=manager.procs.at(id);assert(proc.ProcFlags==(PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS|PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG));assert(proc.Chance==(id==47201?33:id==47202?66:100));assert(!proc.Charges&&proc.Cooldown==Milliseconds(0)&&proc.SpellPhaseMask==PROC_SPELL_PHASE_HIT&&proc.SpellTypeMask==0);
  for (uint32 type:{uint32(PROC_SPELL_TYPE_DAMAGE),uint32(PROC_SPELL_TYPE_NO_DMG_HEAL)}){event.type=type;event.info=manager.GetSpellInfo(84866);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(686);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(695);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(705);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(1088);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(1106);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(7641);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(11659);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(11660);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(11661);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(25307);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(27209);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(47808);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(47809);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(172);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(6222);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(6223);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(7648);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11671);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11672);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(25311);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27216);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47812);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47813);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1454);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(687);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(696);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(706);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1086);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11733);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11734);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11735);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27260);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47793);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47889);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1243);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1244);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1245);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(2791);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10937);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(21562);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10938);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(21564);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(25389);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(25392);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48161);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48162);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(8092);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(8102);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(8103);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(8104);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(8105);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(8106);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10945);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10946);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10947);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(25372);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(25375);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48126);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48127);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(6201);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(6202);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(5699);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11729);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11730);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27230);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47871);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47878);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(689);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(699);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(709);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(7651);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(11699);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(11700);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(27219);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(27220);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(47857);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(2139);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(527);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(988);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(712);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1953);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(589);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(594);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(970);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(992);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(2767);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10892);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10893);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10894);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(25367);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(25368);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48124);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48125);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1459);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1460);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1461);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10156);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10157);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(23028);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27126);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27127);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(42995);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(43002);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(17877);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(18867);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(18868);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(18869);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(18870);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(18871);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27263);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(30546);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47826);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47827);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(15473);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1490);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11721);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11722);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27228);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47865);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(12051);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(2362);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(17727);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(17728);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(28172);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47886);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47888);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47897);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(61290);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954958);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954959);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954960);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954961);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954962);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(15286);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(5782);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(6213);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(6215);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(12472);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(14751);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(30283);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(30413);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(30414);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47846);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47847);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(10060);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(4987);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(755);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(3698);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(3699);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(3700);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11693);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11694);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11695);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27259);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47856);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(130);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(693);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(20752);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(20755);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(20756);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(20757);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27238);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47884);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(32379);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(32996);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48157);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48158);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(28176);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(28189);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47892);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47893);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47585);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(29858);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(6229);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11739);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(11740);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(28610);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47890);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47891);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(2825);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(27243);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47835);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47836);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(34914);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(34916);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(34917);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48159);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48160);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48181);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(59161);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(59163);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(59164);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(6346);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1706);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48018);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(92166);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954705);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(697);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(1120);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(8288);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(8289);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(11675);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(27217);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(47855);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==true);event.info=manager.GetSpellInfo(15407);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(17311);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(17312);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(17313);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(17314);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(18807);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(25387);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48155);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48156);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760216);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(691);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760122);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760142);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760143);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760144);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760145);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760146);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760147);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(760148);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954512);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(34433);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(48045);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(53023);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954944);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954945);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954946);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954947);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(954948);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(603);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(30910);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(47867);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(698);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);event.info=manager.GetSpellInfo(86395);assert(event.info);assert(manager.CanSpellTriggerProcOnEvent(proc,event)==false);}
  event.info=manager.GetSpellInfo(689);event.type=PROC_SPELL_TYPE_NO_DMG_HEAL;assert(manager.CanSpellTriggerProcOnEvent(proc,event));event.phase=PROC_SPELL_PHASE_CAST;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.phase=PROC_SPELL_PHASE_HIT;event.flags=PROC_FLAG_DONE_PERIODIC;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
  for (uint32 hit:{uint32(PROC_HIT_MISS),uint32(PROC_HIT_IMMUNE)}){event.hit=hit;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));}event.hit=PROC_HIT_NORMAL;
 }
}

}

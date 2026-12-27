namespace Area52Shadowseer { bool blocked=false;template<class... Args> bool InnerFocusBlocks(Args...) { return blocked; } }

#include <array>
#include <iostream>
#include <algorithm>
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
using uint64=std::uint64_t;using uint8=std::uint8_t;using int8=std::int8_t;using uint16=std::uint16_t;constexpr unsigned SPELL_SCHOOL_MASK_HOLY=2;
using uint32=std::uint32_t;using int32=std::int32_t;
using Milliseconds=std::chrono::milliseconds;
@ENUMS@
constexpr int MAX_SPELL_EFFECTS=3,SPELL_SCHOOL_MASK_ALL=127,SPELL_SCHOOL_MASK_MAGIC=126,BASE_ATTACK=0,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0,SPELLFAMILY_PALADIN=10;

#define ASSERT(value,...) assert(value)
template<class... Args>void discard(Args const&...){}
#define LOG_ERROR(...) discard(__VA_ARGS__)
#define LOG_INFO(...) discard(__VA_ARGS__)
template<class T>void EndianConvert(T&){static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__);}
@READER@
struct flag96 {uint32 v[3]{};flag96(uint32 a=0,uint32 b=0,uint32 c=0):v{a,b,c}{}explicit operator bool()const{return v[0]||v[1]||v[2];}flag96& operator|=(flag96 const& rhs){for(unsigned i=0;i<3;++i)v[i]|=rhs.v[i];return *this;}flag96 operator&(flag96 const& rhs)const{return {v[0]&rhs.v[0],v[1]&rhs.v[1],v[2]&rhs.v[2]};}uint32& operator[](unsigned i){return v[i];}uint32 operator[](unsigned i)const{return v[i];}};
struct SpellChainNode;
struct SpellInfo {SpellChainNode const* ChainEntry=nullptr;
    uint32 Id=0,ProcFlags=0,ProcCharges=0,ProcChance=0,ManaCost=0,ManaCostPercentage=0,SpellFamilyName=0;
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
    bool MatchesSpellInteraction(uint32,uint32)const;
};
struct Unit {Player* player=nullptr;Player* ToPlayer()const{return player;}bool IsValidAttackTarget(Unit*)const{return true;}float GetExactDist(Unit*)const{return 100;}};
namespace AscensionFreePick {bool Enabled(){return true;}bool Applies(Player const* p){return p&&p->realm;}}
namespace AscensionMysticEnchant {bool DefiasPistolProcEligible(Player*,uint32){return false;}}
struct DamageInfo {uint32 value=100;uint32 GetDamage()const{return value;}int GetAttackType()const{return BASE_ATTACK;}uint32 GetSchoolMask()const{return 8;}int GetDamageType()const{return SPELL_DIRECT_DAMAGE;}};
struct HealInfo{uint32 value=100;uint32 GetHeal()const{return value;}};
struct ProcEventInfo {HealInfo heal;bool hasHeal=true;HealInfo const*GetHealInfo()const{return hasHeal?&heal:nullptr;}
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
    SpellProcEntry const* GetSpellProcEntry(uint32 id)const{auto it=procs.find(id);return it==procs.end()?nullptr:&it->second;}
    bool CanSpellTriggerProcOnEvent(SpellProcEntry const&,ProcEventInfo&)const;
    void LoadCaptured(Query* result){procs.clear();auto& mSpellProcMap=procs;std::unordered_map<uint32,SpellProcEntry> procRows;uint32 count=0;
@LOADER@
        assert(count==27);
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

bool Player::MatchesSpellInteraction(uint32 id,uint32 root)const{auto const*info=manager.GetSpellInfo(id);return info&&info->GetFirstRankSpell()->Id==root;}
int main()
{
    manager.LoadSpellData();
    sTalentStore.Load();
@RANK_ROWS@
    manager.LoadSpellRanks();
@BONUS_ROWS@
    std::set<uint32> scope={@SCOPE_IDS@},seen;
    std::ofstream receipt(std::getenv("STORM_RANK_OUTPUT"));assert(receipt);
    receipt<<"[";bool comma=false;
    for(uint32 id:scope){auto* spell=manager.GetSpellInfo(id);assert(spell);for(auto* rank=spell->GetFirstRankSpell();rank;rank=rank->GetNextRankSpell()){if(!seen.insert(rank->Id).second)continue;receipt<<(comma?",":"")<<"["<<rank->GetFirstRankSpell()->Id<<","<<rank->Id<<","<<(rank->ChainEntry?unsigned(rank->ChainEntry->rank):1)<<"]";comma=true;}}
    receipt<<"]";
    Query query;
@ROWS@
    manager.LoadCaptured(&query);
    auto count=manager.procs.size();assert(count>=27);
    query.index=0;manager.LoadCaptured(&query);assert(manager.procs.size()==count);
    InitTriggerAuraData();
    manager.GenerateDefaults();
    count=manager.procs.size();manager.GenerateDefaults();assert(manager.procs.size()==count);
    assert(!manager.procs.contains(854149));
    std::ofstream procs("/results/procs-effective-dawnkeeper.json");
    procs<<"[";bool procComma=false;for(auto const&[id,proc]:manager.procs){procs<<(procComma?",":"")<<id;procComma=true;}procs<<"]";
    Player owner;Unit actor{&owner},target;ProcEventInfo event;event.actor=&actor;event.target=&target;
    for(unsigned id:{979202u,81520u,53651u})
    {
        auto const& proc=manager.procs.at(id);
        assert(proc.Chance==100);
        if (id==979202)assert(proc.SpellFamilyName==0&&!proc.SpellFamilyMask);
        else assert(proc.SpellFamilyName==10&&bool(proc.SpellFamilyMask));
        for(unsigned heal:{635u,19750u,25914u,596u,33110u})
        {
            event.info=manager.GetSpellInfo(heal);assert(event.info);
            event.flags=id==53651?PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_POS:PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;
            event.type=PROC_SPELL_TYPE_HEAL;event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_NORMAL;
            assert(manager.CanSpellTriggerProcOnEvent(proc,event));
            event.hit=PROC_HIT_CRITICAL;assert(manager.CanSpellTriggerProcOnEvent(proc,event));
            event.type=PROC_SPELL_TYPE_DAMAGE;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
            event.type=PROC_SPELL_TYPE_HEAL;event.flags=PROC_FLAG_DONE_PERIODIC;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
            event.flags=id==53651?PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_POS:PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;
            event.phase=PROC_SPELL_PHASE_CAST;if(id!=53651)assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        }
    }
    for(unsigned id:{81520u,53651u})
    {
        auto const& proc=manager.procs.at(id);
        event.flags=id==53651?PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_POS:PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;
        event.type=PROC_SPELL_TYPE_HEAL;event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_NORMAL;
        owner.realm=false;event.info=manager.GetSpellInfo(635);assert(manager.CanSpellTriggerProcOnEvent(proc,event));
        event.info=manager.GetSpellInfo(596);assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        owner.realm=true;assert(manager.CanSpellTriggerProcOnEvent(proc,event));
        event.actor=nullptr;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.actor=&actor;
    }
    for(auto[id,chance]:{std::pair{20210u,33u},std::pair{20212u,66u},std::pair{20213u,100u}})
    {
        auto const& proc=manager.procs.at(id);assert(proc.Chance==chance);
        for(unsigned heal:{635u,19750u,25914u})
        {
            event.info=manager.GetSpellInfo(heal);event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;
            event.type=PROC_SPELL_TYPE_HEAL;event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_CRITICAL;
            assert(manager.CanSpellTriggerProcOnEvent(proc,event));
            event.hit=PROC_HIT_NORMAL;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        }
    }
    for(auto[id,chance]:{std::pair{31833u,33u},std::pair{31835u,66u},std::pair{31836u,100u}})
    {
        auto const&proc=manager.procs.at(id);assert(proc.Chance==chance);
        for(auto const&[spell,info]:manager.info)if(info.GetFirstRankSpell()->Id==635||info.GetFirstRankSpell()->Id==596)
        {
            event.info=&info;event.actor=&actor;owner.realm=true;event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;
            event.type=PROC_SPELL_TYPE_MASK_ALL;event.phase=PROC_SPELL_PHASE_CAST;event.hit=0;event.hasHeal=false;
            assert(manager.CanSpellTriggerProcOnEvent(proc,event));
            event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_NORMAL;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
            event.phase=PROC_SPELL_PHASE_CAST;event.flags=PROC_FLAG_DONE_PERIODIC;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        }
        event.info=manager.GetSpellInfo(19750);event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        event.info=manager.GetSpellInfo(596);owner.realm=false;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));owner.realm=true;
    }
    for(unsigned id:{63730u,63733u,63737u})
    {
        auto const&proc=manager.procs.at(id);assert(proc.Chance==100&&proc.Cooldown==Milliseconds(100));
        for(auto const&[spell,info]:manager.info)
        {
            auto root=info.GetFirstRankSpell()->Id;
            if (root!=32546&&root!=2061&&root!=635&&root!=19750&&root!=139&&root!=585)continue;
            event.info=&info;event.actor=&actor;owner.realm=true;event.hasHeal=true;event.heal.value=100;event.damage.value=100;
            event.flags=root==585?PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG:PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;
            event.type=root==585?PROC_SPELL_TYPE_DAMAGE:root==139?PROC_SPELL_TYPE_NO_DMG_HEAL:PROC_SPELL_TYPE_HEAL;
            event.phase=root==139?PROC_SPELL_PHASE_CAST:PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_NORMAL;
            assert(manager.CanSpellTriggerProcOnEvent(proc,event));
            Area52Shadowseer::blocked=true;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));Area52Shadowseer::blocked=false;
            event.flags=PROC_FLAG_DONE_PERIODIC;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        }
        event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;event.type=PROC_SPELL_TYPE_HEAL;event.phase=PROC_SPELL_PHASE_HIT;
        event.info=manager.GetSpellInfo(25914);assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        event.info=manager.GetSpellInfo(635);owner.realm=false;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));owner.realm=true;
        event.heal.value=0;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.heal.value=100;
        event.info=manager.GetSpellInfo(585);event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;event.type=PROC_SPELL_TYPE_DAMAGE;event.damage.value=0;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.damage.value=100;
    }
    for(unsigned id:{47509u,47511u,47515u,53501u,53502u,53503u})
    {
        auto const&proc=manager.procs.at(id);
        event.actor=&actor;owner.realm=true;event.info=manager.GetSpellInfo(139);event.school=2;
        event.type=PROC_SPELL_TYPE_HEAL;event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_CRITICAL;
        for(unsigned flags:{unsigned(PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS),unsigned(PROC_FLAG_DONE_PERIODIC)})
        {
            event.flags=flags;assert(manager.CanSpellTriggerProcOnEvent(proc,event));
            event.hit=PROC_HIT_NORMAL;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.hit=PROC_HIT_CRITICAL;
            event.school=32;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.school=2;
            event.type=PROC_SPELL_TYPE_DAMAGE;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.type=PROC_SPELL_TYPE_HEAL;
        }
        event.flags=PROC_FLAG_DONE_PERIODIC;owner.realm=false;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));owner.realm=true;
    }

{auto const&cap=manager.procs.at(20361);assert(cap.Chance==100&&cap.SpellPhaseMask==PROC_SPELL_PHASE_CAST);auto const&buff=manager.procs.at(20362);assert(buff.Charges==1&&buff.SpellPhaseMask==PROC_SPELL_PHASE_FINISH&&(buff.AttributesMask&PROC_ATTR_REQ_SPELLMOD));auto const&dawn=manager.procs.at(760191);assert(dawn.SpellTypeMask==PROC_SPELL_TYPE_HEAL&&dawn.SpellPhaseMask==PROC_SPELL_PHASE_HIT);}

    for(unsigned id:{51940u,51989u,52004u,52005u,52007u,52008u})
    {
        auto const&proc=manager.procs.at(id);assert(proc.Chance==100);
        event.actor=&actor;owner.realm=true;event.info=manager.GetSpellInfo(635);event.school=2;event.hasHeal=true;
        event.type=PROC_SPELL_TYPE_HEAL;event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_NORMAL;
        event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;assert(manager.CanSpellTriggerProcOnEvent(proc,event));
        event.flags=PROC_FLAG_DONE_PERIODIC;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
    }
    {
        auto const&proc=manager.procs.at(827790);assert(proc.Chance==manager.GetSpellInfo(827790)->ProcChance&&proc.Chance>0&&proc.Cooldown==Milliseconds(15000));
        event.actor=&actor;owner.realm=true;event.school=2;event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_NORMAL;
        for(bool damage:{false,true})
        {
            event.info=manager.GetSpellInfo(damage?585:635);event.type=damage?PROC_SPELL_TYPE_DAMAGE:PROC_SPELL_TYPE_HEAL;
            event.flags=damage?PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG:PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS;
            assert(manager.CanSpellTriggerProcOnEvent(proc,event));event.flags=PROC_FLAG_DONE_PERIODIC;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        }
    }
}

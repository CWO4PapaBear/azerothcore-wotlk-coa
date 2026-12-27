
#include <array>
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
using uint64=std::uint64_t;using uint8=std::uint8_t;using int8=std::int8_t;using uint16=std::uint16_t;using uint32=std::uint32_t;using int32=std::int32_t;
using Milliseconds=std::chrono::milliseconds;
@ENUMS@
constexpr int MAX_SPELL_EFFECTS=3,SPELL_SCHOOL_MASK_HOLY=2,SPELL_SCHOOL_MASK_ALL=127,SPELL_SCHOOL_MASK_MAGIC=126,BASE_ATTACK=0,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0,SPELLFAMILY_PALADIN=10;
constexpr int SPELL_AURA_ADD_PCT_MODIFIER=108,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_MOD_SPELL_CRIT_CHANCE=57,SPELL_AURA_MOD_SPELL_CRIT_CHANCE_SCHOOL=71;
#define ASSERT(value,...) assert(value)
template<class... Args>void discard(Args const&...){}
#define LOG_ERROR(...) discard(__VA_ARGS__)
#define LOG_INFO(...) discard(__VA_ARGS__)
template<class T>void EndianConvert(T&){static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__);}
@READER@
struct flag96 {uint32 v[3]{};flag96(uint32 a=0,uint32 b=0,uint32 c=0):v{a,b,c}{}explicit operator bool()const{return v[0]||v[1]||v[2];}flag96 operator&(flag96 const& rhs)const{return {v[0]&rhs.v[0],v[1]&rhs.v[1],v[2]&rhs.v[2]};}uint32& operator[](unsigned i){return v[i];}};
struct SpellChainNode;
struct SpellInfo {SpellChainNode const* ChainEntry=nullptr;
    uint32 Id=0,ProcFlags=0,ProcCharges=0,ProcChance=0,ManaCost=0,ManaCostPercentage=0,SpellFamilyName=0;
    flag96 SpellFamilyFlags;
    struct Effect {uint32 Effect=0,ApplyAuraName=0;bool IsAura()const{return Effect==6;}};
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
struct Unit {Player* player=nullptr;Player* ToPlayer()const{return player;}bool IsValidAttackTarget(Unit*)const{return true;}float GetExactDist(Unit*)const{return 100;}};
namespace AscensionFreePick {bool Enabled(){return true;}bool Applies(Player const* p){return p&&p->realm;}}
namespace AscensionMysticEnchant {bool DefiasPistolProcEligible(Player*,uint32){return false;}}
struct DamageInfo {uint32 GetDamage()const{return 100;}int GetAttackType()const{return BASE_ATTACK;}uint32 GetSchoolMask()const{return 8;}int GetDamageType()const{return SPELL_DIRECT_DAMAGE;}};
struct Spell{};struct HealInfo{unsigned GetHeal()const{return 0;}};
namespace Area52Shadowseer{bool InnerFocusBlocks(Player*,SpellInfo const*,Spell const*){return false;}}
struct ProcEventInfo {
    Unit* actor=nullptr;Unit* target=nullptr;SpellInfo const* info=nullptr;DamageInfo damage;
    uint32 flags=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS,type=PROC_SPELL_TYPE_NO_DMG_HEAL,phase=PROC_SPELL_PHASE_CAST,hit=PROC_HIT_NORMAL,school=1;
    Spell const*GetProcSpell()const{return nullptr;}HealInfo const*GetHealInfo()const{return nullptr;}Unit* GetActor()const{return actor;}Unit* GetActionTarget()const{return target;}SpellInfo const* GetSpellInfo()const{return info;}DamageInfo const* GetDamageInfo()const{return &damage;}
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
    void LoadSpellData(){ClientDBC dbc;assert(dbc.Load("/data/dbc/Spell.dbc",234));for(uint32 i=0;i<dbc.GetRecordCount();++i){auto r=dbc.GetRecord(i);auto& spell=info[r.GetUInt32(0)];spell.Id=r.GetUInt32(0);spell.ProcFlags=r.GetUInt32(34);spell.ProcChance=r.GetUInt32(35);spell.ProcCharges=r.GetUInt32(36);spell.ManaCost=r.GetUInt32(42);spell.ManaCostPercentage=r.GetUInt32(204);spell.SpellFamilyName=r.GetUInt32(208);spell.SpellFamilyFlags=flag96(r.GetUInt32(209),r.GetUInt32(210),r.GetUInt32(211));for(unsigned e=0;e<3;++e)spell.Effects[e]={r.GetUInt32(71+e),r.GetUInt32(95+e)};spell.first=&spell;mSpellInfoMap[spell.Id]=&spell;}}

    std::map<uint32,SpellInfo> info;std::map<uint32,SpellProcEntry> procs;
    SpellInfo const* GetSpellInfo(uint32 id)const{auto it=info.find(id);return it==info.end()?nullptr:&it->second;}
    SpellProcEntry const* GetSpellProcEntry(uint32 id)const{auto it=procs.find(id);return it==procs.end()?nullptr:&it->second;}
    bool CanSpellTriggerProcOnEvent(SpellProcEntry const&,ProcEventInfo&)const;
    void LoadCaptured(Query* result){procs.clear();auto& mSpellProcMap=procs;std::unordered_map<uint32,SpellProcEntry> procRows;uint32 count=0;
@LOADER@
assert(count==53);
    }
}manager;
@NATIVE_RANKS@
@BONUS_LOOKUP@
@GATE@
void WreckingMetadata(SpellInfo* info)
{
@WRECKING@
}

int main()
{
    manager.LoadSpellData();sTalentStore.Load();
    for(uint32 id:{46867u,56611u,56612u})WreckingMetadata(&manager.info.at(id));
@RANK_ROWS@
    manager.LoadSpellRanks();
@BONUS_ROWS@
    for(uint32 id:{978840u,979913u,979914u,979915u,979916u,979917u,979918u,979919u}){auto* bonus=manager.GetSpellBonusData(id);assert(bonus && std::abs(bonus->direct_damage-0.13f)<0.000001f && std::abs(bonus->ap_bonus-0.13f)<0.000001f);}
    auto bladeBonus=manager.mSpellBonusMap.at(978840);manager.mSpellBonusMap.erase(978840);
    for(uint32 id:{978840u,979913u,979914u,979915u,979916u,979917u,979918u,979919u})assert(!manager.GetSpellBonusData(id));
    manager.mSpellBonusMap[978840]=bladeBonus;

    std::set<uint32> scope={@SCOPE_IDS@},seen;
    std::ofstream receipt(std::getenv("STORM_RANK_OUTPUT"));assert(receipt);
    receipt<<"[";bool comma=false;
    for(uint32 id:scope){auto* spell=manager.GetSpellInfo(id);assert(spell);for(auto* rank=spell->GetFirstRankSpell();rank;rank=rank->GetNextRankSpell()){if(!seen.insert(rank->Id).second)continue;receipt<<(comma?",":"")<<"["<<rank->GetFirstRankSpell()->Id<<","<<rank->Id<<","<<(rank->ChainEntry?unsigned(rank->ChainEntry->rank):1)<<"]";comma=true;}}
    receipt<<"]";

    Query query;
@ROWS@
    manager.LoadCaptured(&query);auto count=manager.procs.size();assert(count>=34);
    query.index=0;manager.LoadCaptured(&query);assert(manager.procs.size()==count);
    Player owner;Unit actor{&owner},target;ProcEventInfo event;event.actor=&actor;event.target=&target;
    for (uint32 talent:{51521u,51522u})
    {
        auto const& proc=manager.procs.at(talent);
        assert(proc.Chance==(talent==51521?50:100));
        for (uint32 spell:{17364u,978823u})
        {
            event.info=manager.GetSpellInfo(spell);event.flags=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS;event.phase=PROC_SPELL_PHASE_CAST;
            assert(manager.CanSpellTriggerProcOnEvent(proc,event));
            event.phase=PROC_SPELL_PHASE_HIT;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        }
        event.phase=PROC_SPELL_PHASE_CAST;event.info=manager.GetSpellInfo(32175);assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        event.info=manager.GetSpellInfo(1464);assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
        SpellInfo recursive;recursive.Id=1999999;recursive.SpellFamilyName=4;event.info=&recursive;
        assert(!manager.CanSpellTriggerProcOnEvent(proc,event));owner.origins[recursive.Id]={978823,17364};assert(manager.CanSpellTriggerProcOnEvent(proc,event));owner.origins.clear();
        event.info=manager.GetSpellInfo(17364);event.flags=PROC_FLAG_DONE_MELEE_AUTO_ATTACK;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
    }
    for (uint32 talent : {46867u, 56611u, 56612u})
    {
        auto const& proc = manager.procs.at(talent);
        assert(proc.Chance == 100);
        event.type = PROC_SPELL_TYPE_DAMAGE;
        event.phase = PROC_SPELL_PHASE_HIT;
        event.hit = PROC_HIT_CRITICAL;
        event.info = nullptr;
        event.flags = PROC_FLAG_DONE_MELEE_AUTO_ATTACK | PROC_FLAG_DONE_MAINHAND_ATTACK;
        assert(manager.CanSpellTriggerProcOnEvent(proc, event));
        event.flags = PROC_FLAG_DONE_MELEE_AUTO_ATTACK | PROC_FLAG_DONE_OFFHAND_ATTACK;
        assert(!manager.CanSpellTriggerProcOnEvent(proc, event));
        event.info = manager.GetSpellInfo(6807);
        for (uint32 hand : {PROC_FLAG_DONE_MAINHAND_ATTACK, PROC_FLAG_DONE_OFFHAND_ATTACK})
        {
            event.flags = PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS | hand;
            assert(manager.CanSpellTriggerProcOnEvent(proc, event));
        }
        event.hit = PROC_HIT_NORMAL;
        assert(!manager.CanSpellTriggerProcOnEvent(proc, event));
        event.hit = PROC_HIT_CRITICAL;
        event.flags = PROC_FLAG_DONE_RANGED_AUTO_ATTACK | PROC_FLAG_DONE_OFFHAND_ATTACK;
        assert(!manager.CanSpellTriggerProcOnEvent(proc, event));
        event.flags = PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;
        assert(!manager.CanSpellTriggerProcOnEvent(proc, event));
    }
    event.hit = PROC_HIT_NORMAL;
    for (uint32 talent:{51525u,51526u,51527u})
    {
        auto const& proc=manager.procs.at(talent);assert(proc.Chance==(talent-51524)*5);
        event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_HIT;event.info=manager.GetSpellInfo(32175);
        for (uint32 flag:{PROC_FLAG_DONE_MELEE_AUTO_ATTACK,PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS}){event.flags=flag;assert(manager.CanSpellTriggerProcOnEvent(proc,event));}
        for (uint32 flag:{PROC_FLAG_DONE_PERIODIC,PROC_FLAG_DONE_RANGED_AUTO_ATTACK,PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG}){event.flags=flag;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));}
        event.flags=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS;event.type=PROC_SPELL_TYPE_HEAL;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_CAST;assert(!manager.CanSpellTriggerProcOnEvent(proc,event));
    }
    {
        auto const& proc = manager.procs.at(965986);
        assert(proc.Chance == 100 && proc.Cooldown.count() == 0 && proc.Charges == 0);
        assert(proc.ProcFlags == PROC_FLAG_DONE_MELEE_AUTO_ATTACK);
        event.type = PROC_SPELL_TYPE_DAMAGE;
        event.phase = PROC_SPELL_PHASE_HIT;
        event.info = nullptr;
        for (uint32 hand : {PROC_FLAG_DONE_MAINHAND_ATTACK, PROC_FLAG_DONE_OFFHAND_ATTACK})
        {
            event.flags = PROC_FLAG_DONE_MELEE_AUTO_ATTACK | hand;
            for (uint32 hit : {PROC_HIT_NORMAL, PROC_HIT_CRITICAL, PROC_HIT_ABSORB})
            {
                event.hit = hit;
                assert(manager.CanSpellTriggerProcOnEvent(proc, event));
            }
            for (uint32 hit : {PROC_HIT_MISS, PROC_HIT_DODGE, PROC_HIT_PARRY})
            {
                event.hit = hit;
                assert(!manager.CanSpellTriggerProcOnEvent(proc, event));
            }
        }
        event.hit = PROC_HIT_NORMAL;
        for (uint32 flags : {PROC_FLAG_DONE_PERIODIC, PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS,
            PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG, PROC_FLAG_DONE_RANGED_AUTO_ATTACK})
        {
            event.flags = flags;
            assert(!manager.CanSpellTriggerProcOnEvent(proc, event));
        }
    }
}

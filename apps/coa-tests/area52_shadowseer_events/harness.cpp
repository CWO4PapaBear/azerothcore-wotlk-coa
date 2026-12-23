#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <initializer_list>
#include <limits>
#include <map>
#include <memory>
#include <string>
#include <set>
#include <utility>
#include <vector>

using uint32 = std::uint32_t;
using uint8 = std::uint8_t;
using int32 = std::int32_t;
using int64 = std::int64_t;
constexpr unsigned SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_SCHOOL_MASK_MAGIC=126,SPELL_AURA_OBS_MOD_POWER=21;
constexpr unsigned EFFECT_0 = 0, EFFECT_1 = 1, EFFECT_2 = 2;
constexpr unsigned SPELL_AURA_NONE = 0, SPELL_AURA_DUMMY = 4, SPELL_AURA_ADD_FLAT_MODIFIER = 107;
constexpr unsigned SPELL_AURA_ADD_PCT_MODIFIER = 108;
constexpr unsigned SPELL_AURA_PERIODIC_DAMAGE = 3, SPELL_AURA_PERIODIC_LEECH = 53;
constexpr unsigned SPELL_EFFECT_SCHOOL_DAMAGE = 2, SPELL_EFFECT_HEALTH_LEECH = 9;
constexpr unsigned SPELL_EFFECT_ASCENSION_SPREAD_AURA_2 = 170;
constexpr unsigned SPELL_ATTR0_CU_SHARE_DAMAGE = 1, SPELL_ATTR2_ALLOW_DEAD_TARGET = 1;
constexpr unsigned GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR = 1, ALLSPELLHOOK_ON_CAST = 2;
constexpr unsigned ALLSPELLHOOK_ON_CALCULATED_TARGET = 3, ALLSPELLHOOK_ON_HIT_RESULT = 4;
constexpr unsigned POWER_MANA=0,SPELL_EFFECT_ENERGIZE=30,SPELL_EFFECT_ASCENSION_RESTORE_BASE_MANA_PCT=166;
constexpr unsigned SPELLMOD_DAMAGE=0,SPELLMOD_PCT=108,SPELLFAMILY_WARLOCK=5,SPELLFAMILY_DRUID=7,SMSG_SET_PCT_SPELL_MODIFIER=123;
constexpr unsigned GLOBALHOOK_ON_IS_AFFECTED_BY_SPELL_MOD_CHECK=7,SPELLMOD_CASTING_TIME=10,SPELLMOD_GLOBAL_COOLDOWN=21;
constexpr unsigned TARGET_UNIT_CASTER = 1, SPELL_MISS_NONE = 0, SPELLFAMILY_PRIEST = 6;
template<class A, class B> void AddPct(A& n, B pct) { n += n * pct / 100; }
struct Player;
struct Unit;
struct flag96 { unsigned a, b, c;unsigned& operator[](unsigned i){return i==0?a:i==1?b:c;}unsigned operator[](unsigned i)const{return i==0?a:i==1?b:c;} flag96(unsigned x = 0, unsigned y = 0, unsigned z = 0) : a(x), b(y), c(z) {} };
struct SpellImplicitTargetInfo { unsigned value; SpellImplicitTargetInfo(unsigned v = 0) : value(v) {} };
struct SpellEffectInfo {
    unsigned Effect = 6, ApplyAuraName = 42, TriggerSpell = 0;
    int MiscValue = 0, MiscValueB = 0;
    SpellImplicitTargetInfo TargetA;
    flag96 SpellClassMask;
    int amount = 0, BasePoints = 0, DieSides = 1;
    bool IsAura(unsigned type) const { return Effect == 6 && ApplyAuraName == type; }
    int CalcValue(Player*) const { return amount; }
};
struct SpellInfo {
    unsigned Id = 0, ProcCharges = 0, StackAmount = 1, AttributesEx2 = 0, AttributesCu = 0, MaxAffectedTargets = 5;
    std::array<SpellEffectInfo, 3> Effects;
    unsigned SpellFamilyName=5;
    unsigned family = 6;
    flag96 familyMask;
    bool IsAffected(unsigned f, flag96 mask) const {
        return family == f && ((familyMask.a & mask.a) || (familyMask.b & mask.b) || (familyMask.c & mask.c));
    }
    bool HasAttribute(unsigned a) const { return AttributesCu & a; }
    bool HasEffect(unsigned e) const { for (auto const& effect : Effects) if (effect.Effect == e) return true; return false; }
    bool HasAura(unsigned a) const { for (auto const& effect : Effects) if (effect.IsAura(a)) return true; return false; }
};
struct AuraEffect {
    int amount = 0;
    SpellInfo info;
    int GetAmount() const { return amount; }
    SpellInfo const* GetSpellInfo() const { return &info; }
    void ChangeAmount(int n) { amount = n; }
};
struct Aura {
    Unit* owner=nullptr;Unit* GetUnitOwner(){return owner;}
    unsigned stack = 1, casterGuid = 7;
    SpellInfo info;
    unsigned GetId() const{return info.Id;}unsigned GetCasterGUID()const{return casterGuid;}
    unsigned GetStackAmount() const { return stack; }
    SpellInfo const* GetSpellInfo() const { return &info; }
};
struct AuraApplication{Aura*base=nullptr;Aura*GetBase(){return base;}};using AuraRemoveMode=int;
struct SpellModifier {unsigned spellId=0,op=0,type=108;Aura*ownerAura=nullptr;int value=0;flag96 mask;};
struct Unit { bool pvp = false, alive = true; bool IsAlive() const { return alive; } virtual Player* ToPlayer() { return nullptr; }
    bool IsPet(){return false;}unsigned GetEntry(){return 0;}Unit*GetOwner(){return nullptr;}unsigned GetGUID(){return 0;}void CastSpell(Unit*,unsigned,bool){}void RemoveAurasDueToSpell(unsigned,unsigned){}
    bool IsCharmedOwnedByPlayerOrPlayer() const { return pvp; } };
namespace DataMap{struct Base{virtual ~Base()=default;};}
struct DataStore{std::unique_ptr<DataMap::Base> data;template<class T>T*Get(char const*){return dynamic_cast<T*>(data.get());}template<class T>T*GetDefault(char const*key){if(!data)data=std::make_unique<T>();return Get<T>(key);}};
namespace Area52SupplementalSpellMods{struct Entry{unsigned Modifier,Operation,Family;std::array<unsigned,3>Mask;};inline std::vector<Entry>Entries;}
struct Player : Unit {
    bool area = true, ready = true, collection = true, world = true;
    bool layout=true;DataStore CustomData;std::map<unsigned,std::vector<SpellModifier const*>>mods;std::vector<std::array<int,5>>sent;
    bool UsesAscensionSpellModifierLayout()const{return layout;}
    auto const&GetSpellModList(unsigned op){return mods[op];}
    void SendSpellModifier(unsigned opcode,unsigned bit,unsigned op,int value,unsigned family){sent.push_back({int(opcode),int(bit),int(op),value,int(family)});}
    flag96 packetMask(SpellModifier const* candidate,unsigned family);

    std::set<unsigned> owned, active, independent;
    std::map<unsigned, Aura> auras;
    std::map<std::pair<unsigned, unsigned>, AuraEffect> effects;
    std::map<unsigned, int> cooldowns;
    std::map<unsigned, unsigned> roots;
    std::vector<std::pair<Unit*, unsigned>> casts;
    std::vector<unsigned> removed;
    AuraEffect* reduction = nullptr;
    int recoil = 0;
    AuraEffect const* GetDummyAuraEffect(unsigned, unsigned, unsigned) { return reduction; }
    void CastCustomSpell(Unit* target, unsigned id, int* amount, void*, void*, bool) {
        assert(target == this && id == 32409); recoil += *amount;
    }
    Player* ToPlayer() override { return this; }
    bool HasAura(unsigned id) const { return auras.contains(id); }
    bool HasAura(unsigned id, unsigned caster) const { auto it = auras.find(id); return it != auras.end() && it->second.casterGuid == caster; }
    bool IsValidAttackTarget(Unit* target) const { return target && target != this; }
    bool HasActiveSpell(unsigned id) const { return active.contains(id); }
    bool IsInWorld() const { return world; }
    unsigned GetGUID() const { return 7; }
    Aura* GetAura(unsigned id, unsigned caster) { auto it = auras.find(id); return it == auras.end() || it->second.casterGuid != caster ? nullptr : &it->second; }
    AuraEffect* GetAuraEffect(unsigned id, unsigned index) {
        auto it = effects.find({id, index}); return it == effects.end() ? nullptr : &it->second;
    }
    bool MatchesSpellInteraction(unsigned id, unsigned root) { return id == root || roots[id] == root; }
    void CastSpell(Unit* target, unsigned id, bool) {
        casts.emplace_back(target, id);
        if (id == 977715 || id == 414497)
        {
            auto& aura = auras[id];
            aura.info.StackAmount = id == 977715 ? 10 : 5;
            aura.stack = std::min(aura.info.StackAmount, aura.stack + unsigned(aura.info.Id != 0));
            aura.info.Id = id;
        }
    }
    auto const& GetSpellCooldownMap() const { return cooldowns; }
    void ModifySpellCooldown(unsigned id, int delta) { cooldowns[id] = std::max(0, cooldowns[id] + delta); }
    void RemoveAurasDueToSpell(unsigned id, unsigned) { auras.erase(id); removed.push_back(id); }
};
struct Spell {
    Player* caster = nullptr;
    SpellInfo info;
    bool triggered = false;
    int castTime = 2000;
    SpellInfo const* origin = nullptr;
    SpellInfo const* GetTriggeredByAuraSpellInfo() const { return origin; }
    std::map<unsigned, unsigned> values;
    Unit* GetCaster() { return caster; }
    SpellInfo const* GetSpellInfo() const { return &info; }
    bool IsTriggered() const { return triggered; }
    int GetCastTime() const { return castTime; }
    unsigned GetScriptValue(unsigned key) const { auto it = values.find(key); return it == values.end() ? 0 : it->second; }
    void SetScriptValue(unsigned key, unsigned value) { values[key] = value; }
};
struct TargetInfo { int damage = 1000, damageBeforeTakenMods = 1000; float area52AgilityCriticalDamage = 1000; };
struct Manager {
    std::map<unsigned, SpellInfo> info;
    std::map<unsigned, unsigned> roots, next;
    SpellInfo const* GetSpellInfo(unsigned id) { auto it = info.find(id); return it == info.end() ? nullptr : &it->second; }
    unsigned GetFirstSpellInChain(unsigned id) { return roots.contains(id) ? roots[id] : id; }
    unsigned GetNextSpellInChain(unsigned id) { return next[id]; }
} manager;
auto sSpellMgr = &manager;
namespace AscensionFreePick {
bool enabled = true;
bool Applies(Player const* p) { return p && p->area; }
bool Enabled() { return enabled; }
}
namespace Area52MysticRealm { bool UsesFreePickEngine() { return AscensionFreePick::enabled; } }
namespace AscensionMysticEnchant {
bool GrantsActive(Player* p, unsigned id) { return p->owned.contains(id); }
bool CollectionLoaded(Player* p) { return p->collection; }
bool BuffSourcesReady(Player* p) { return p->ready; }
bool HasIndependentGrant(Player* p, unsigned id, unsigned) { return p->independent.contains(id); }
}
struct WorldScript { explicit WorldScript(char const*) {} virtual void OnAfterConfigLoad(bool) {} };
struct GlobalScript { GlobalScript(char const*, std::initializer_list<unsigned>) {}
    virtual void OnLoadSpellCustomAttr(SpellInfo*) {}
    virtual bool OnIsAffectedBySpellModCheck(SpellInfo const*,SpellInfo const*,SpellModifier const*){return true;} };
constexpr unsigned UNITHOOK_ON_PERIODIC_DAMAGE_RESULT = 8,UNITHOOK_ON_AURA_APPLY=9,UNITHOOK_ON_AURA_REMOVE=10;
struct UnitScript
{
    UnitScript(char const*, bool, std::initializer_list<unsigned>) { }
    virtual void OnPeriodicDamageResult(Unit*, Unit*, uint32, SpellInfo const*) { }
    virtual void OnAuraApply(Unit*,Aura*){}virtual void OnAuraRemove(Unit*,AuraApplication*,AuraRemoveMode){}
};
struct AllSpellScript { AllSpellScript(char const*, std::initializer_list<unsigned>) {}
    virtual void OnSpellCast(Spell*, Unit*, SpellInfo const*, bool) {}
    virtual void OnSpellCalculatedTarget(Spell*, Unit*, TargetInfo&) {}
    virtual void OnSpellHitResult(Spell*, Unit*, uint8, uint32, uint32, bool) {} };
bool darkEmbraceRegistered = false;
bool HasArea52DarkEmbraceHandlers() { return darkEmbraceRegistered; }
struct DamageInfo { unsigned amount = 100; unsigned GetDamage() const { return amount; } };
struct ProcEventInfo { Unit* actor = nullptr; DamageInfo* damage = nullptr; SpellInfo* info = nullptr;
    Spell const* proc=nullptr;Spell const*GetProcSpell()const{return proc;}
    Unit* GetActor() const { return actor; } DamageInfo const* GetDamageInfo() const { return damage; }
    SpellInfo const* GetSpellInfo() const { return info; } };
struct AuraScript { Unit* target = nullptr; unsigned DoCheckProc = 0; Unit* GetTarget() { return target; }
    virtual void Register() {} };
#define PrepareAuraScript(name) public:
#define AuraCheckProcFn(method) 0
PRODUCTION
BACKDRAFT_PRODUCTION
CLIENTMASK_PRODUCTION
int main()
{
    using namespace Area52Shadowseer;
    area52_shadowseer_configuration configuration; configuration.OnAfterConfigLoad(false);
    area52_shadowseer_metadata metadata;
    area52_shadowseer_casts handler;
    for (unsigned id : {Pure, Mindburn, Dusk, DuskStacks, DuskDamage, DuskCorruption})
    {
        manager.info[id].Id = id;
        if (id == Dusk) manager.info[id].Effects[1].ApplyAuraName = 107;
        metadata.OnLoadSpellCustomAttr(&manager.info[id]);
    }
    for (unsigned id : {15259u, 15307u, 15308u})
    {
        SpellInfo rank; rank.Id = id; metadata.OnLoadSpellCustomAttr(&rank);
        assert(rank.Effects[0].TargetA.value == 1);
        assert(rank.Effects[1].SpellClassMask.a == 0x00808000);
        assert(rank.Effects[1].SpellClassMask.b == 0x00080000);
        assert(rank.Effects[1].SpellClassMask.c == 0x40);
    }
    SpellInfo manaHelper; manaHelper.Id = 965811;
    manaHelper.Effects[0].Effect = 30;
    metadata.OnLoadSpellCustomAttr(&manaHelper); assert(manaHelper.Effects[0].Effect == 166);
    for (unsigned control : {0u, 1u, 2u})
    {
        SpellInfo wrong = manaHelper; wrong.Effects[0].Effect = 30;
        if (control == 0) wrong.Effects[0].MiscValue = 1;
        if (control == 1) wrong.Effects[0].Effect = 2;
        if (control == 2) MetadataEnabled = false;
        unsigned expected = wrong.Effects[0].Effect;
        metadata.OnLoadSpellCustomAttr(&wrong); assert(wrong.Effects[0].Effect == expected);
        MetadataEnabled = true;
    }
    SpellInfo freeCast; freeCast.Id = Darkness; metadata.OnLoadSpellCustomAttr(&freeCast);
    assert(freeCast.ProcCharges == 1);
    manager.info[966092].StackAmount = 3;
    manager.info[966092].Effects[1].ApplyAuraName = 4;
    assert(!Ready(966092)); darkEmbraceRegistered = true; assert(Ready(966092));
    SpellInfo cataclysm; cataclysm.Id = 917778;
    cataclysm.Effects[0].ApplyAuraName = 108;
    cataclysm.Effects[0].SpellClassMask = flag96(96, 4096, 33554688);
    metadata.OnLoadSpellCustomAttr(&cataclysm);
    assert(cataclysm.Effects[0].SpellClassMask[2] == 33554689);
    for (unsigned control : {0u, 1u, 2u})
    {
        SpellInfo wrong = cataclysm; wrong.Effects[0].SpellClassMask[2] &= ~1u;
        if (control == 0) wrong.Effects[0].MiscValue = 10;
        if (control == 1) wrong.Effects[0].ApplyAuraName = 107;
        if (control == 2) MetadataEnabled = false;
        metadata.OnLoadSpellCustomAttr(&wrong);
        assert(!(wrong.Effects[0].SpellClassMask[2] & 1));
        MetadataEnabled = true;
    }
    SpellInfo rare; rare.Id = 965910; rare.StackAmount = 3;
    rare.Effects[0].ApplyAuraName = 4; rare.Effects[1].ApplyAuraName = 108;
    metadata.OnLoadSpellCustomAttr(&rare); assert(rare.Effects[0].Effect == 0);
    assert(manager.info[Mindburn].Effects[2].TargetA.value == 1);
    assert(manager.info[DuskDamage].AttributesEx2 & SPELL_ATTR2_ALLOW_DEAD_TARGET);
    manager.info[PureStacks].StackAmount = 10;
    manager.info[977714].AttributesCu = 1;
    manager.info[978011].Effects[0].amount = -1000;
    manager.info[30283].Effects[2].Effect = 0;
    manager.info[30283].Effects[2].TriggerSpell = 977714;
    manager.info[DuskCorruption].Effects[0].Effect = 170;
    manager.info[DuskCorruption].Effects[0].TriggerSpell = 172;
    manager.info[DuskCorruption].Effects[0].MiscValue = 1;
    manager.info[Darkness].Id = Darkness;
    manager.info[DuskStacks].StackAmount = 5;
    assert(Ready(Pure) && Ready(Mindburn) && Ready(Dusk));
    Registered = false; assert(!Ready(Pure)); Registered = true;
    manager.info[30283].Effects[2].Effect = 32; assert(!Ready(Pure));
    manager.info[30283].Effects[2].Effect = 0;
    Player p; Spell spell; spell.caster = &p; spell.info.Id = 686; spell.info.Effects[0].Effect = 2;
    p.owned = {Pure, Mindburn, Dusk};
    for (unsigned id : p.owned) p.auras[id] = Aura{};
    handler.OnSpellCast(&spell, &p, &spell.info, false);
    assert(p.casts.size() == 1 && p.casts[0].second == PureStacks);
    p.casts.clear(); spell.triggered = true;
    handler.OnSpellCast(&spell, &p, &spell.info, false); assert(p.casts.empty()); spell.triggered = false;
    spell.values.clear(); p.active = {15308, 17877, 172};
    handler.OnSpellCast(&spell, &p, &spell.info, false);
    assert(p.casts.size() == 2 && p.casts[1].second == DuskStacks);
    p.casts.clear(); spell.values.clear(); spell.castTime = 0;
    handler.OnSpellCast(&spell, &p, &spell.info, false);
    assert(p.casts.size() == 1 && p.casts[0].second == PureStacks); spell.castTime = 2000;
    p.effects[{Mindburn, 1}].amount = 25; p.effects[{Mindburn, 2}].amount = 10;
    spell.info.Id = 17877; Unit victim; TargetInfo hit;
    handler.OnSpellCalculatedTarget(&spell, &victim, hit); assert(hit.damage == 1250);
    victim.pvp = true; hit = TargetInfo{};
    handler.OnSpellCalculatedTarget(&spell, &victim, hit); assert(hit.damage == 1100);
    p.active.erase(15308); hit = TargetInfo{};
    handler.OnSpellCalculatedTarget(&spell, &victim, hit); assert(hit.damage == 1000); p.active.insert(15308);
    manager.next[17877] = 18867; p.active.erase(17877); p.active.insert(18867);
    hit = TargetInfo{}; handler.OnSpellCalculatedTarget(&spell, &victim, hit); assert(hit.damage == 1100);
    p.roots[30413] = 30283; p.cooldowns = {{30413, 4000}, {1, 9000}};
    p.casts.clear(); handler.OnSpellHitResult(&spell, &victim, 0, 100, 0, false);
    assert(p.cooldowns[30413] == 4000);
    assert(p.casts[0].second == Darkness && p.casts[1].second == DuskDamage);
    spell.values.clear(); victim.pvp = false; p.casts.clear();
    p.auras[DuskStacks].stack = 5; p.auras[DuskStacks].info.StackAmount = 5;
    handler.OnSpellHitResult(&spell, &victim, 0, 100, 0, false);
    assert(p.cooldowns[30413] == 3000 && p.cooldowns[1] == 9000);
    assert(p.casts.size() == 3 && p.casts[2].second == 172 && !p.HasAura(DuskStacks));
    handler.OnSpellHitResult(&spell, &victim, 0, 100, 0, false);
    assert(p.casts.size() == 3 && p.cooldowns[30413] == 3000);
    spell.values.clear(); p.casts.clear(); handler.OnSpellHitResult(&spell, &victim, 0, 0, 0, false);
    assert(p.casts.size() == 1 && p.casts[0].second == DuskDamage && p.cooldowns[30413] == 3000);
    spell.values.clear(); p.casts.clear(); handler.OnSpellHitResult(&spell, &victim, 1, 0, 0, false);
    assert(p.casts.size() == 1 && p.casts[0].second == DuskDamage);
    p.auras[PureStacks] = Aura{}; p.auras[DuskStacks] = Aura{}; p.owned.clear();
    p.independent.insert(PureStacks); Synchronize(&p);
    assert(p.HasAura(PureStacks) && !p.HasAura(DuskStacks));
    p.independent.clear(); p.ready = false; Synchronize(&p); assert(p.HasAura(PureStacks));
    p.ready = true; Synchronize(&p); assert(!p.HasAura(PureStacks));
    p.casts.clear(); p.area = false; handler.OnSpellCast(&spell, &p, &spell.info, false); assert(p.casts.empty());
    AscensionFreePick::enabled = false; configuration.OnAfterConfigLoad(true); SpellInfo disabled; disabled.Id = Mindburn;
    metadata.OnLoadSpellCustomAttr(&disabled); assert(disabled.Effects[0].ApplyAuraName == 42);
    AscensionFreePick::enabled = true; configuration.OnAfterConfigLoad(true);
    Player ordered;
    ordered.owned = {Pure, Mindburn, Dusk};
    ordered.active = {15308, 17877, 172};
    for (unsigned id : ordered.owned) ordered.auras[id] = Aura{};
    ordered.auras[DuskStacks].stack = 5;
    ordered.auras[DuskStacks].info.StackAmount = 5;
    Spell castOrdered;
    castOrdered.caster = &ordered;
    castOrdered.info.Id = 17877;
    castOrdered.info.Effects[0].Effect = 2;
    handler.OnSpellHitResult(&castOrdered, &victim, 0, 100, 0, false);
    assert(!ordered.HasAura(DuskStacks));
    handler.OnSpellCast(&castOrdered, &ordered, &castOrdered.info, false);
    assert(ordered.auras[DuskStacks].stack == 1 && ordered.auras[PureStacks].stack == 1);
    auto countOrdered = ordered.casts.size();
    handler.OnSpellCast(&castOrdered, &ordered, &castOrdered.info, false);
    assert(ordered.casts.size() == countOrdered);
    Spell triggeredOrdered;
    triggeredOrdered.caster = &ordered;
    triggeredOrdered.info = castOrdered.info;
    triggeredOrdered.triggered = true;
    handler.OnSpellHitResult(&triggeredOrdered, &victim, 0, 100, 0, false);
    handler.OnSpellCast(&triggeredOrdered, &ordered, &triggeredOrdered.info, false);
    assert(ordered.casts.size() == countOrdered + 1);
    assert(ordered.casts.back().second == Darkness);
    assert(ordered.auras[DuskStacks].stack == 1 && ordered.auras[PureStacks].stack == 1);
    std::puts("PASS actual hit-before-final-cast callback order: full Dusk fanout consumes five, completed cast starts one new stack, duplicate stack callbacks excluded; triggered hit retains Mindburn reset without recursive fanout/stacks.");
    for (unsigned miss : {0u, 1u})
    {
        Spell child;
        child.caster = &ordered;
        child.info = castOrdered.info;
        child.triggered = true;
        child.origin = &manager.info[DuskStacks];
        ordered.casts.clear();
        handler.OnSpellHitResult(&child, &victim, miss, 0, 0, false);
        assert(ordered.casts.size() == unsigned(miss == 0));
        if (!miss) assert(ordered.casts.back().first == &victim && ordered.casts.back().second == 172);
        auto count = ordered.casts.size();
        handler.OnSpellHitResult(&child, &victim, miss, 0, 0, false);
        assert(ordered.casts.size() == count);
    }
    Spell deadChild;
    deadChild.caster = &ordered;
    deadChild.info = castOrdered.info;
    deadChild.triggered = true;
    deadChild.origin = &manager.info[DuskStacks];
    ordered.casts.clear(); victim.alive = false;
    handler.OnSpellHitResult(&deadChild, &victim, 0, 0, 0, false);
    assert(ordered.casts.empty()); victim.alive = true;
    manager.next[172] = 6222; ordered.active.insert(6222);
    assert(CorruptionPayload(&ordered) == 6222); ordered.active.erase(6222);
    std::puts("PASS empowered Dusk Corruption routing follows each resolved tagged child: absorbed hit eligible, miss/death/duplicate excluded, no renewed fanout and highest known Corruption rank.");
    aura_area52_darkness darknessFilter;
    darknessFilter.target = &ordered;
    DamageInfo procDamage;
    SpellInfo procInfo;
    procInfo.familyMask = flag96(32768, 0, 0);
    ProcEventInfo procEvent{&ordered, &procDamage, &procInfo};
    assert(darknessFilter.CheckProc(procEvent));
    procDamage.amount = 0; assert(!darknessFilter.CheckProc(procEvent)); procDamage.amount = 1;
    procEvent.actor = &victim; assert(!darknessFilter.CheckProc(procEvent)); procEvent.actor = &ordered;
    procInfo.familyMask = flag96(8192, 0, 0); assert(!darknessFilter.CheckProc(procEvent));
    procInfo.familyMask = flag96(0x00800000, 0, 0); assert(darknessFilter.CheckProc(procEvent));
    procInfo.familyMask = flag96(0, 0x00080000, 0); assert(darknessFilter.CheckProc(procEvent));
    procInfo.familyMask = flag96(0, 0, 0x40); assert(darknessFilter.CheckProc(procEvent));
    procEvent.damage = nullptr; assert(!darknessFilter.CheckProc(procEvent)); procEvent.damage = &procDamage;
    procEvent.info = nullptr; assert(!darknessFilter.CheckProc(procEvent));
    area52_shadowseer_death_recoil recoil;
    p.area = true; spell.info.Id = 32379; spell.values.clear(); victim.alive = true;
    recoil.OnSpellHitResult(&spell, &victim, 0, 650, 0, false); assert(p.recoil == 650);
    recoil.OnSpellHitResult(&spell, &victim, 0, 650, 0, false); assert(p.recoil == 650);
    spell.values.clear(); victim.alive = false;
    recoil.OnSpellHitResult(&spell, &victim, 0, 650, 0, false); assert(p.recoil == 650);
    victim.alive = true; recoil.OnSpellHitResult(&spell, &victim, 1, 650, 0, false); assert(p.recoil == 650);
    recoil.OnSpellHitResult(&spell, &victim, 0, 0, 0, false); assert(p.recoil == 650);
    AuraEffect reduction; reduction.amount = -40; p.reduction = &reduction;
    recoil.OnSpellHitResult(&spell, &victim, 0, 650, 0, false); assert(p.recoil == 1040);
    spell.values.clear(); p.area = false;
    recoil.OnSpellHitResult(&spell, &victim, 0, 650, 0, false); assert(p.recoil == 1040);
    std::puts("PASS resolved-hit Shadow Word Death recoil: surviving target, zero/absorbed damage, killing blow, miss, duplicate, reduction and disabled realm.");
    std::puts("PASS production Shadowseer cast/hit/target handlers: cast versus triggered/instant, all-rank prerequisites, PvE/PvP amounts, damage/miss/absorb eligibility, cooldown scope, full Dusk consume, duplicate fanout, ownership cleanup, independent grants, startup readiness and disabled realm.");
    Player backdraftOwner;backdraftOwner.owned={Dusk};backdraftOwner.active={17877,172};backdraftOwner.auras[Dusk]=Aura{};
    backdraftOwner.effects[{Dusk,1}].amount=2000;
    Aura backdraftBuff;backdraftBuff.owner=&backdraftOwner;SpellModifier backdraftMod;backdraftMod.ownerAura=&backdraftBuff;
    SpellInfo duskBurn;duskBurn.Id=17877;
    for(unsigned helper:{54274u,54276u,54277u})for(unsigned op:{10u,21u}){backdraftMod.spellId=helper;backdraftMod.op=op;assert(!metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));}
    backdraftOwner.effects[{Dusk,1}].amount=0;assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));backdraftOwner.effects[{Dusk,1}].amount=2000;
    backdraftOwner.active.erase(172);assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));backdraftOwner.active.insert(172);
    backdraftOwner.owned.clear();assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));backdraftOwner.owned.insert(Dusk);
    backdraftMod.type=107;assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));backdraftMod.type=108;
    backdraftMod.op=0;assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));backdraftMod.op=10;
    backdraftMod.spellId=999;assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));backdraftMod.spellId=54274;
    duskBurn.Id=8092;assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));duskBurn.Id=17877;
    backdraftMod.ownerAura=nullptr;assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));backdraftMod.ownerAura=&backdraftBuff;
    backdraftOwner.area=false;assert(metadata.OnIsAffectedBySpellModCheck(nullptr,&duskBurn,&backdraftMod));backdraftOwner.area=true;
    aura_area52_backdraft backdraftFilter;backdraftFilter.target=&backdraftOwner;ProcEventInfo backdraftEvent;Spell normal;backdraftEvent.proc=&normal;backdraftEvent.actor=&backdraftOwner;SpellInfo source;backdraftEvent.info=&source;
    for(unsigned root:{17962u,8092u,30283u,17877u}){source.Id=root;assert(backdraftFilter.CheckProc(backdraftEvent));}
    source.Id=686;assert(!backdraftFilter.CheckProc(backdraftEvent));source.Id=17877;normal.triggered=true;assert(!backdraftFilter.CheckProc(backdraftEvent));normal.triggered=false;
    backdraftEvent.proc=nullptr;assert(!backdraftFilter.CheckProc(backdraftEvent));backdraftEvent.proc=&normal;backdraftEvent.actor=&victim;assert(!backdraftFilter.CheckProc(backdraftEvent));backdraftEvent.actor=&backdraftOwner;
    backdraftEvent.info=nullptr;assert(!backdraftFilter.CheckProc(backdraftEvent));backdraftOwner.area=false;assert(backdraftFilter.CheckProc(backdraftEvent));
    std::puts("PASS Backdraft all3helpers/op10and21 Dusk Shadowburn eligibility with ownership/prerequisite/other-spell/op/mode controls; named four normal cast filter excludes trigger/othercaster/missing context while preserving othermode.");
    Player client;client.owned={Dusk};client.active={17877,172};client.auras[Dusk]=Aura{};client.effects[{Dusk,1}].amount=2000;client.effects[{Dusk,1}].info.Effects[1].amount=2000;
    SpellModifier pctCast;pctCast.spellId=54274;pctCast.op=10;pctCast.value=-8;pctCast.mask={357,131264,0};
    SpellModifier pctGcd=pctCast;pctGcd.op=21;SpellModifier normalCast=pctCast;normalCast.spellId=900001;normalCast.value=-2;normalCast.mask={128,0,0};SpellModifier normalGcd=normalCast;normalGcd.op=21;normalGcd.value=-3;
    manager.info[54274].SpellFamilyName=5;manager.info[900001].SpellFamilyName=5;
    client.mods[10]={&pctCast,&normalCast};client.mods[21]={&pctGcd,&normalGcd};
    assert(client.packetMask(&pctCast,5)[0]==485);assert(client.packetMask(&pctGcd,5)[0]==485);assert(client.packetMask(&normalCast,5)[0]==128);
    Synchronize(&client);assert(client.sent.size()==2);assert((client.sent[0]==std::array<int,5>({123,7,10,-10,5})));assert((client.sent[1]==std::array<int,5>({123,7,21,-11,5})));auto sent=client.sent.size();Synchronize(&client);assert(client.sent.size()==sent);
    client.active.erase(172);Synchronize(&client);assert(client.sent.size()==sent+2);assert(client.sent[client.sent.size()-2][3]==-2&&client.sent.back()[3]==-3);assert(!(client.packetMask(&pctCast,5)[0]&128));sent=client.sent.size();Synchronize(&client);assert(client.sent.size()==sent);
    client.active.insert(172);Synchronize(&client);assert(client.sent[client.sent.size()-2][3]==-10&&client.sent.back()[3]==-11);client.area=false;Synchronize(&client);assert(client.sent[client.sent.size()-2][3]==-2&&client.sent.back()[3]==-3);assert(!(client.packetMask(&pctCast,5)[0]&128));
    client.area=true;Synchronize(&client);sent=client.sent.size();client.layout=false;Synchronize(&client);assert(client.sent.size()==sent);assert(client.packetMask(&pctCast,5)[0]==357);client.layout=true;
    client.ready=false;Synchronize(&client);assert(client.sent[client.sent.size()-2][3]==-2&&client.sent.back()[3]==-3);assert(client.HasAura(Dusk));client.ready=true;Synchronize(&client);assert(client.sent[client.sent.size()-2][3]==-10&&client.sent.back()[3]==-11);
    client.collection=false;Synchronize(&client);assert(client.sent[client.sent.size()-2][3]==-2&&client.sent.back()[3]==-3);client.collection=true;Synchronize(&client);assert(client.sent[client.sent.size()-2][3]==-10&&client.sent.back()[3]==-11);
    SpellModifier cross=normalCast;cross.spellId=900002;cross.value=-4;cross.mask={0,0,0};manager.info[900002].SpellFamilyName=7;Area52SupplementalSpellMods::Entries.push_back({900002,10,5,{128,0,0}});client.mods[10].push_back(&cross);assert(client.packetMask(&cross,5)[0]==128);
    client.owned.clear();Synchronize(&client);assert(client.sent[client.sent.size()-2][3]==-6&&client.sent.back()[3]==-3);client.owned.insert(Dusk);Synchronize(&client);assert(client.sent[client.sent.size()-2][3]==-14&&client.sent.back()[3]==-11);Area52SupplementalSpellMods::Entries.clear();
    std::puts("PASS native AddSpellMod client-mask lambda and Dusk transition refresh: Shadowburn bit7 op10/21 family5, native and supplemental contributions preserved, prerequisite/mode removal clears only extra Backdraft, reentry/repeat/layout controls. Packet sink and supplemental positive control adapted; no live client rendered.");
    std::puts("LIMIT actor, damage, time, aura and collection services are explicit adapters; fanout target selection, stat application, persistence and final damage resolution are separate gates.");
    area52_shadowseer_periodic faith;
    manager.info[965811].Id = 965811;
    SpellInfo pain; pain.Id = 589;
    Unit periodicVictim;
    for (unsigned rank : {47573u, 47577u, 47578u})
    {
        Player owner;
        owner.active = {rank}; owner.auras[rank].casterGuid = owner.GetGUID();
        for (unsigned spell : {589u, 594u, 970u, 992u, 2767u, 10892u, 10893u, 10894u, 25367u, 48124u, 48125u})
        {
            owner.roots[spell] = 589; pain.Id = spell;
            auto before = owner.casts.size(); faith.OnPeriodicDamageResult(&periodicVictim, &owner, 1, &pain);
            assert(owner.casts.size() == before + 1 && owner.casts.back().first == &owner && owner.casts.back().second == 965811);
        }
        auto before = owner.casts.size();
        faith.OnPeriodicDamageResult(&periodicVictim, &owner, 0, &pain);
        faith.OnPeriodicDamageResult(nullptr, &owner, 1, &pain);
        faith.OnPeriodicDamageResult(&owner, &owner, 1, &pain);
        faith.OnPeriodicDamageResult(&periodicVictim, nullptr, 1, &pain);
        faith.OnPeriodicDamageResult(&periodicVictim, &owner, 1, nullptr);
        pain.Id = 172; faith.OnPeriodicDamageResult(&periodicVictim, &owner, 1, &pain); pain.Id = 589;
        owner.area = false; faith.OnPeriodicDamageResult(&periodicVictim, &owner, 1, &pain); owner.area = true;
        owner.active.clear(); faith.OnPeriodicDamageResult(&periodicVictim, &owner, 1, &pain); owner.active = {rank};
        owner.auras[rank].casterGuid = 9; faith.OnPeriodicDamageResult(&periodicVictim, &owner, 1, &pain);
        owner.auras[rank].casterGuid = owner.GetGUID();
        auto saved = manager.info.extract(965811); faith.OnPeriodicDamageResult(&periodicVictim, &owner, 1, &pain); manager.info.insert(std::move(saved));
        assert(owner.casts.size() == before);
        owner.active = {47573, 47577, 47578}; owner.auras[47573] = {}; owner.auras[47577] = {}; owner.auras[47578] = {};
        faith.OnPeriodicDamageResult(&periodicVictim, &owner, 1, &pain); assert(owner.casts.size() == before + 1);
    }

}

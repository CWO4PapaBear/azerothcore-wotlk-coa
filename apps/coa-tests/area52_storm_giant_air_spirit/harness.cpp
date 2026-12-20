#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <set>
#include <utility>
#include <vector>
using uint32 = std::uint32_t;
using uint8 = std::uint8_t;
using int32 = std::int32_t;
using SpellCastResult = int;
constexpr int BASE_ATTACK=0, INVTYPE_2HWEAPON=17, INVENTORY_SLOT_BAG_0=0, EQUIPMENT_SLOT_OFFHAND=16;
constexpr int SPELL_FAILED_EQUIPPED_ITEM_CLASS=1, SPELL_FAILED_CASTER_AURASTATE=2, SPELL_MISS_NONE=0;
constexpr int ALLSPELLHOOK_ON_SPELL_CHECK_CAST=0, ALLSPELLHOOK_ON_BEFORE_EFFECTS=1;
constexpr int ALLSPELLHOOK_ON_CALCULATED_TARGET=2, ALLSPELLHOOK_ON_HIT_RESULT=3;
constexpr int EFFECT_0=0, EFFECT_1=1, EFFECT_2=2, SPELL_AURA_DUMMY=4;
constexpr int SPELL_AURA_OVERRIDE_CLASS_SCRIPTS=112, ASCENSION_SPELL_POWER_COEFFICIENT_FLAT=20041;
constexpr int SPELL_EFFECT_WEAPON_PERCENT_DAMAGE=31;
struct Effect { int Effect=0, ApplyAuraName=0, MiscValue=0; uint32 TriggerSpell=0; };
struct SpellInfo { uint32 Id=0, StackAmount=0, ProcCharges=0, MaxAffectedTargets=0; std::array<Effect,3> Effects; };
struct SpellBonusEntry { float direct_damage=0, ap_bonus=0; };
struct Manager
{
    std::map<uint32,SpellInfo> rows;
    std::map<uint32,SpellBonusEntry> bonuses;
    SpellInfo const* GetSpellInfo(uint32 id) { return rows.contains(id)?&rows.at(id):nullptr; }
    SpellBonusEntry const* GetSpellBonusData(uint32 id) { if (id>=979913 && id<=979919)id=978840;return bonuses.contains(id)?&bonuses.at(id):nullptr; }
} manager;
Manager* sSpellMgr=&manager;
struct ItemTemplate { int InventoryType=17; };
struct Item { ItemTemplate data; ItemTemplate const* GetTemplate() { return &data; } };
struct Aura
{
    int stacks=1, refreshes=0;
    uint32 GetStackAmount() { return uint32(stacks); }
    void ModStackAmount(int value) { stacks+=value; }
};
struct Player;
struct Unit
{
    Player* player=nullptr;
    bool pvp=false;
    std::map<std::pair<uint32,int>,Aura> auras;
    Player* ToPlayer() { return player; }
    bool IsCharmedOwnedByPlayerOrPlayer() { return pvp; }
    bool HasAura(uint32 id,int owner=1) { return GetAura(id,owner)!=nullptr; }
    Aura* GetAura(uint32 id,int owner)
    {
        auto at=auras.find({id,owner});
        return at!=auras.end()&&at->second.stacks>0?&at->second:nullptr;
    }
};
struct Player : Unit
{
    Item main, off;
    bool weapon=true, offhand=false, realm=true, owned=true, loaded=true, inworld=true;
    std::set<uint32> independent;
    std::map<uint32,std::set<uint32>> origins;
    std::vector<std::pair<uint32,Unit*>> casts;
    std::map<uint32,int> cooldown;
    std::map<uint32,int> known={{6343,0},{900002,0}};
    auto const& GetSpellMap() { return known; }
    Player() { player=this; }
    Item* GetWeaponForAttack(int,bool) { return weapon?&main:nullptr; }
    Item* GetItemByPos(int,int) { return offhand?&off:nullptr; }
    int GetGUID() { return 1; }
    bool IsInWorld() { return inworld; }
    bool IsAlive() { return true; }
    bool MatchesSpellInteraction(uint32 id,uint32 root) { return id==root||origins[id].contains(root); }
    void RemoveAurasDueToSpell(uint32 id,int owner) { auras.erase({id,owner}); }
    auto const& GetSpellCooldownMap()const { return cooldown; }
    bool HasSpellCooldown(uint32 id)const { return cooldown.contains(id)&&cooldown.at(id)>0; }
    void RemoveSpellCooldown(uint32 id,bool update) { assert(update);cooldown.erase(id); }
    void ModifySpellCooldown(uint32 id,int amount) { cooldown[id]=std::max(0,cooldown[id]+amount); }
    void CastSpell(Unit* target,uint32 id,bool)
    {
        casts.emplace_back(id,target);
        auto& aura=target->auras[{id,GetGUID()}];
        auto* info=manager.GetSpellInfo(id);
        int cap=info?int(info->StackAmount):0;
        if (cap>1) aura.stacks=std::min(cap,aura.refreshes? aura.stacks+1:1);
        else aura.stacks=1;
        ++aura.refreshes;
    }
};
namespace AscensionFreePick { bool Applies(Player* p) { return p&&p->realm; } }
namespace AscensionMysticEnchant
{
bool GrantsActive(Player* p,uint32) { return p&&p->owned; }
bool CollectionLoaded(Player* p) { return p&&p->loaded; }
bool HasIndependentGrant(Player* p,uint32 id,uint32) { return p->independent.contains(id); }
}
namespace Area52MysticRealm { bool enabled=true; bool UsesFreePickEngine() { return enabled; } }
struct Spell
{
    Player* caster=nullptr;
    SpellInfo info;
    bool triggered=false;
    std::map<uint32,uint32> values;
    Unit* GetCaster() { return caster; }
    SpellInfo const* GetSpellInfo() { return &info; }
    bool IsTriggered() { return triggered; }
    uint32 GetScriptValue(uint32 key) { return values[key]; }
    void SetScriptValue(uint32 key,uint32 value) { values[key]=value; }
};
struct TargetInfo { int32 damage=1000, damageBeforeTakenMods=1000; float area52AgilityCriticalDamage=100; };
struct AllSpellScript
{
    AllSpellScript(char const*,std::initializer_list<int>) { }
    virtual void OnSpellCheckCast(Spell*,bool,SpellCastResult&) { }
    virtual void OnSpellBeforeEffects(Spell*,Unit*,SpellInfo const*) { }
    virtual void OnSpellCalculatedTarget(Spell*,Unit*,TargetInfo&) { }
    virtual void OnSpellHitResult(Spell*,Unit*,uint8,uint32,uint32,bool) { }
};
struct GlobalScript
{
    GlobalScript(char const*) { }
    virtual void OnLoadSpellCustomAttr(SpellInfo*) { }
};
namespace Area52UnrelentingWrath { void Synchronize(Player*) {} }
namespace Area52BeastCleave { void Synchronize(Player*) {} }
namespace Area52HunterEpics { void Synchronize(Player*) {} }
namespace Area52BeastAndBlade { void Synchronize(Player*) {} }
namespace Area52PetMystics { void Synchronize(Player*) {} }
namespace Area52StormMystics { void Synchronize(Player*) {} }
@NATIVE@
@AIR@
void ProcessReorderRequest(Player*) { }
void ProcessScrollRequests(Player*) { }
void ClearInvalidDefiasBuffs(Player*) { }
void RefreshArea52MarksmanTalentHelpers(Player*) { }
namespace Area52Steward { void Synchronize(Player*) { } }
namespace Area52MasterShadows { void Synchronize(Player*) { } }
bool GrantsActive(Player* p,uint32 id) { return AscensionMysticEnchant::GrantsActive(p,id); }
@LIFECYCLE@

int main()
{
    using namespace Area52ThunderSlam;
    area52_thunder_slam_metadata metadata;
    @RECORDS@
    assert(!HasArea52ThunderSlamHandlers());
    for(auto& [id,info]:manager.rows)
    {
        Area52MysticRealm::enabled=false;
        auto previous=info;
        metadata.OnLoadSpellCustomAttr(&info);
        assert(info.StackAmount==previous.StackAmount&&info.ProcCharges==previous.ProcCharges);
        assert(info.Effects[0].Effect==previous.Effects[0].Effect&&info.Effects[2].Effect==previous.Effects[2].Effect);
        Area52MysticRealm::enabled=true;
        metadata.OnLoadSpellCustomAttr(&info);
        metadata.OnLoadSpellCustomAttr(&info);
        (void)id;
    }
    for(uint32 id:SlamRanks) manager.bonuses[id]={0.15f,0.15f};
    manager.bonuses[BladeDamage]={0.13f,0.13f};
    assert(HasArea52ThunderSlamHandlers());
    manager.bonuses[BladeDamage].ap_bonus=0.10f;
    assert(!HasArea52ThunderSlamHandlers());
    manager.bonuses[BladeDamage].ap_bonus=0.13f;
    for(uint32 id:SlamRanks)
    {
        assert(manager.rows[id].MaxAffectedTargets==5);
        assert(manager.rows[id].Effects[1].Effect==31);
    }
    assert(manager.rows[Assault].Effects[1].Effect==0);
    assert(manager.rows[Vulnerability].Effects[0].ApplyAuraName==4);
    assert(manager.rows[Vulnerability].Effects[1].Effect==0);
    assert(manager.rows[Veins].StackAmount==5&&manager.rows[Veins].ProcCharges==0);
    Player p; Unit victim;
    p.auras[{Enchant,1}]={};
    area52_thunder_slam_casts hooks;
    auto cast=[&](uint32 id) { Spell s;s.caster=&p;s.info.Id=id;return s; };
    auto launch=[&](Spell& s) { hooks.OnSpellBeforeEffects(&s,&p,&s.info); };
    for(uint32 id:{403u,421u})
        for(int i=0;i<7;++i)
        {
            auto s=cast(id); launch(s);
            auto before=p.casts.size(); launch(s); assert(p.casts.size()==before);
        }
    assert(p.GetAura(Charges,1)->stacks==4);
    p.origins[900001]={403};
    p.origins[900002]={6343};
    auto replacement=cast(900001); launch(replacement);
    assert(p.GetAura(Charges,1)->stacks==4);
    auto triggered=cast(403); triggered.triggered=true;
    auto before=p.casts.size(); launch(triggered); assert(p.casts.size()==before);
    auto unrelated=cast(133); launch(unrelated); assert(p.casts.size()==before);
    for(uint32 id:{978826u,978823u,979073u,979074u,979075u,979076u,979077u,979078u,979079u})
    {
        p.auras[{Charges,1}]={4};
        p.cooldown[6343]=6000;
        p.cooldown[900002]=6000;
        auto s=cast(id);int result=0;
        hooks.OnSpellCheckCast(&s,true,result); assert(result==0);
        int charges=p.GetAura(Charges,1)->stacks;
        launch(s); launch(s);
        assert(p.GetAura(Charges,1)->stacks==charges-1&&p.cooldown[6343]==4000);
        assert(p.cooldown[900002]==4000);
    }
    p.auras.erase({Charges,1});
    auto blade=cast(Blade); int result=0;
    hooks.OnSpellCheckCast(&blade,true,result); assert(result==SPELL_FAILED_CASTER_AURASTATE);
    p.offhand=true;result=0;hooks.OnSpellCheckCast(&blade,true,result);
    assert(result==SPELL_FAILED_EQUIPPED_ITEM_CLASS);p.offhand=false;
    auto clap=cast(6343);
    before=p.casts.size();hooks.OnSpellHitResult(&clap,&victim,1,100,0,false);
    hooks.OnSpellHitResult(&clap,&victim,0,0,0,false);assert(p.casts.size()==before);
    hooks.OnSpellHitResult(&clap,&victim,0,100,0,false);
    hooks.OnSpellHitResult(&clap,&victim,0,100,0,false);assert(p.casts.size()==before+1);
    auto bolt=cast(403);launch(bolt);p.auras.erase({Assault,1});
    TargetInfo hit;hooks.OnSpellCalculatedTarget(&bolt,&victim,hit);assert(hit.damage==2200);
    assert(std::abs(hit.area52AgilityCriticalDamage-220)<0.001f);
    victim.pvp=true;hit={};hooks.OnSpellCalculatedTarget(&bolt,&victim,hit);assert(hit.damage==1000);
    victim.pvp=false;
    p.auras[{Assault,1}]={};auto chain=cast(421);launch(chain);
    hit={};hooks.OnSpellCalculatedTarget(&chain,&victim,hit);assert(hit.damage==1000);
    victim.auras[{Vulnerability,2}]={};hit={};hooks.OnSpellCalculatedTarget(&clap,&victim,hit);assert(hit.damage==1000);
    victim.auras[{Vulnerability,1}]={};hit={};hooks.OnSpellCalculatedTarget(&clap,&victim,hit);assert(hit.damage==3000);
    victim.pvp=true;hit={};hooks.OnSpellCalculatedTarget(&clap,&victim,hit);assert(hit.damage==1375);
    victim.pvp=false;hit={};hooks.OnSpellCalculatedTarget(&unrelated,&victim,hit);assert(hit.damage==1000);
    for(uint32 damageId:BladeDamageRanks)
    {
    p.auras.erase({Veins,1});
    for(int i=0;i<7;++i)
    {
        auto strike=cast(damageId);hit={};
        hooks.OnSpellCalculatedTarget(&strike,&victim,hit);
        assert(std::abs(hit.damage-int(1000*(1.0f+0.12f*std::min(i,5))))<=1);
        hooks.OnSpellHitResult(&strike,&victim,0,100,0,false);
        int stacks=p.GetAura(Veins,1)->stacks;
        hooks.OnSpellHitResult(&strike,&victim,0,100,0,false);
        assert(p.GetAura(Veins,1)->stacks==stacks);
    }
    assert(p.GetAura(Veins,1)->stacks==5);
    }
    Synchronize(&p);assert(p.HasAura(Overloaded));
    p.loaded=false;p.owned=false;Synchronize(&p);assert(p.HasAura(Overloaded));
    p.loaded=true;p.independent.insert(Veins);Synchronize(&p);
    assert(!p.HasAura(Overloaded)&&!p.HasAura(Charges)&&!p.HasAura(Assault)&&p.HasAura(Veins));
    p.independent.clear();Synchronize(&p);assert(!p.HasAura(Veins));
    p.owned=true;p.offhand=true;
    OnPlayerEquip(&p,nullptr,0,16,true);assert(!p.HasAura(Overloaded));
    p.offhand=false;OnPlayerEquip(&p,nullptr,0,15,true);assert(p.HasAura(Overloaded));
    p.CastSpell(&p,Charges,true);p.CastSpell(&p,Veins,true);p.CastSpell(&p,Assault,true);
    p.weapon=false;OnPlayerUnequip(&p,nullptr);
    assert(!p.HasAura(Overloaded)&&!p.HasAura(Charges)&&!p.HasAura(Veins)&&!p.HasAura(Assault));
    p.weapon=true;OnPlayerUpdate(&p,1);assert(p.HasAura(Overloaded));
    before=p.casts.size();OnPlayerUpdate(&p,1);assert(p.casts.size()==before);

    for (bool airFirst : {false,true})
    {
        Player shared;shared.auras[{Enchant,1}]={};shared.auras[{954831,1}]={};
        shared.origins[Blade]={17364};shared.origins[979079]={17364};
        shared.cooldown={{17364,8000},{Blade,8000},{51490,8000},{6343,6000}};
        Spell bolt;bolt.caster=&shared;bolt.info.Id=403;
        area52_air_ascendance air;
        auto both=[&](Spell& cast)
        {
            if (airFirst)air.OnSpellBeforeEffects(&cast,&shared,&cast.info);
            hooks.OnSpellBeforeEffects(&cast,&shared,&cast.info);
            if (!airFirst)air.OnSpellBeforeEffects(&cast,&shared,&cast.info);
        };
        both(bolt);both(bolt);
        assert(shared.GetAura(Charges,1)->stacks==1);
        assert(!shared.cooldown.contains(17364)&&!shared.cooldown.contains(Blade));
        assert(shared.cooldown.at(51490)==8000&&shared.cooldown.at(6343)==6000);
        shared.cooldown[17364]=8000;
        Spell blade;blade.caster=&shared;blade.info.Id=979079;both(blade);both(blade);
        assert(!shared.HasAura(Charges)&&shared.cooldown.at(6343)==4000&&shared.cooldown.at(17364)==8000);
        auto before=shared.casts.size();Spell triggered;triggered.caster=&shared;triggered.info.Id=403;triggered.triggered=true;both(triggered);
        assert(shared.casts.size()==before&&shared.cooldown.at(17364)==8000);
    }
    p.realm=false;auto foreign=cast(403);before=p.casts.size();launch(foreign);assert(p.casts.size()==before);
}

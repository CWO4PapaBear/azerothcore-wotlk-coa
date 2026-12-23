#include "Area52Carnage.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
#include <cstdio>
using uint32=std::uint32_t;using uint8=std::uint8_t;using uint64=std::uint64_t;
constexpr uint32 FORM_BEAR=5,FORM_DIREBEAR=8,SPELL_MISS_NONE=0,SPELL_CAST_OK=0;
uint64 now=0;
std::vector<unsigned> rolls;
std::vector<unsigned> requested;
bool roll_chance_i(unsigned chance) {
    assert(!rolls.empty());
    requested.push_back(chance);
    auto roll=rolls.front();rolls.erase(rolls.begin());return roll<chance;
}
struct Guid { unsigned value=0;bool IsEmpty()const{return !value;} };
struct Aura {
    unsigned stacks=1;
    unsigned GetStackAmount()const{return stacks;}
};
class Player;
class Unit {
public:
    Player* player=nullptr;
    bool creature=true,controlled=false,hostile=true;
    float threat=0;
    Player* ToPlayer(){return player;}
    Unit* ToCreature(){return creature?this:nullptr;}
    bool IsControlledByPlayer()const{return controlled;}
    void AddThreat(Unit*,float amount,unsigned,SpellInfo const*){if (creature)threat+=amount;}
};
class SpellInfo {
public:
    unsigned Id=0,SpellLevel=1;
};
struct Manager {
    std::map<unsigned,SpellInfo> rows;
    SpellInfo const* GetSpellInfo(unsigned id){auto found=rows.find(id);return found==rows.end()?nullptr:&found->second;}
    unsigned GetFirstSpellInChain(unsigned id){return id==780?779:id==6808?6807:id;}
} manager;
Manager* sSpellMgr=&manager;
class Player:public Unit {
public:
    bool area=true,loaded=true,authorized=true,world=true,alive=true,failCast=false;
    unsigned form=FORM_BEAR,guid=1,level=80;
    Guid charmer;
    float health=49;
    std::map<std::pair<unsigned,unsigned>,Aura> auras;
    std::set<unsigned> spells,independent,inactive;
    std::map<unsigned,unsigned> replacements;
    std::map<unsigned,uint64> cooldowns;
    std::map<unsigned,unsigned> casts;
    unsigned grantChanges=0;
    Player(){player=this;creature=false;}
    bool IsInWorld()const{return world;}
    bool IsAlive()const{return alive;}
    Guid GetCharmerGUID()const{return charmer;}
    unsigned GetShapeshiftForm()const{return form;}
    unsigned GetGUID()const{return guid;}
    unsigned GetLevel()const{return level;}
    bool HasSpell(unsigned id)const{return spells.contains(id);}
    bool HasActiveSpell(unsigned id)const{return HasSpell(id)&&!inactive.contains(id);}
    bool MatchesSpellInteraction(unsigned id,unsigned original)const{return manager.GetFirstSpellInChain(id)==manager.GetFirstSpellInChain(original);}
    bool HasAura(unsigned id)const{return auras.contains({id,guid});}
    Aura* GetAura(unsigned id,unsigned caster){auto found=auras.find({id,caster});return found==auras.end()?nullptr:&found->second;}
    void RemoveAurasDueToSpell(unsigned id,unsigned caster){auras.erase({id,caster});}
    void SetTemporarySpellReplacement(unsigned source,unsigned replacement){replacements[source]=replacement;}
    unsigned GetTemporarySpellReplacement(unsigned source)const{auto found=replacements.find(source);return found==replacements.end()?0:found->second;}
    unsigned GetRegisteredTemporarySpellReplacement(unsigned source)const{auto found=replacements.find(source);return found==replacements.end()?0:found->second;}
    bool IsValidAttackTarget(Unit* target)const{return target&&target->hostile&&target!=this;}
    bool IsFriendlyTo(Unit* target)const{return !target||!target->hostile;}
    float GetHealthPct()const{return health;}
    bool HasSpellCooldown(unsigned id)const{auto found=cooldowns.find(id);return found!=cooldowns.end()&&found->second>now;}
    void AddSpellCooldown(unsigned id,unsigned,unsigned duration){cooldowns[id]=now+duration;}
    void RemoveSpellCooldown(unsigned id,bool){cooldowns.erase(id);}
    unsigned CastSpell(Player*,unsigned id,bool){
        if (failCast)return 1;
        ++casts[id];
        if (id==Area52Carnage::Blood){auto [entry,inserted]=auras.try_emplace({id,guid});if (!inserted&&entry->second.stacks<12)++entry->second.stacks;}
        else if (id==Area52Carnage::Transform){auras[{id,guid}]={1};auras.erase({Area52Carnage::Blood,guid});}
        else if (id==Area52Carnage::Heal){auto found=auras.find({Area52Carnage::Blood,guid});if (found!=auras.end()&&!--found->second.stacks)auras.erase(found);}
        return SPELL_CAST_OK;
    }
};
namespace AscensionFreePick {bool Applies(Player* player){return player&&player->area;}}
namespace AscensionMysticEnchant {
bool CollectionLoaded(Player* player){return player&&player->loaded;}
bool GrantsActive(Player* player,unsigned){return player&&player->authorized;}
void SetGrantedSpell(Player* player,unsigned,unsigned id,bool enabled){
    bool before=player->spells.contains(id);
    if (enabled)player->spells.insert(id);else if (!player->independent.contains(id))player->spells.erase(id);
    player->grantChanges+=before!=player->spells.contains(id);
}
}
class Spell {
public:
    Player* caster;
    SpellInfo info;
    bool triggered=false;
    std::map<unsigned,uint64> values;
    Spell(Player* owner,unsigned id):caster(owner){info.Id=id;}
    bool IsTriggered()const{return triggered;}
    Unit* GetCaster(){return caster;}
    SpellInfo const* GetSpellInfo(){return &info;}
    unsigned GetSpellSchoolMask()const{return 1;}
    uint64 GetScriptValue(unsigned key)const{auto found=values.find(key);return found==values.end()?0:found->second;}
    void SetScriptValue(unsigned key,uint64 value){values[key]=value;}
};
@FUNCTIONS@
@CALLBACKS@
void root(Player& player){player.auras[{Area52Carnage::Enchant,player.guid}]={1};}
int main(){
    using namespace Area52Carnage;
    unsigned const sourceLevels[] = {@REND_LEVELS@};
    unsigned const replacementLevels[] = {@CARNAGE_LEVELS@};
    for (unsigned index = 0; index < Rend.size(); ++index)
        manager.rows[986011 + index] = {986011 + index, replacementLevels[index]};
    for (unsigned index = 0; index < Rend.size(); ++index)
    {
        Player learner;
        root(learner);
        learner.level = sourceLevels[index];
        Synchronize(&learner);
        assert(!learner.HasSpell(986011 + index));
        learner.spells.insert(Rend[index]);
        Synchronize(&learner);
        assert(learner.HasSpell(986011 + index));
        assert(learner.GetRegisteredTemporarySpellReplacement(Rend[index]) == 986011 + index);
        for (unsigned other = 0; other < Rend.size(); ++other)
            assert(learner.HasSpell(986011 + other) == (other == index));
        learner.form = 0;
        Synchronize(&learner);
        assert(!learner.HasSpell(986011 + index) && learner.HasSpell(Rend[index]));
        learner.form = FORM_DIREBEAR;
        Synchronize(&learner);
        assert(learner.HasSpell(986011 + index));
        learner.spells.erase(Rend[index]);
        Synchronize(&learner);
        assert(!learner.HasSpell(986011 + index));
    }
    for (unsigned level = 1; level < 4; ++level)
    {
        Player learner;
        root(learner);
        learner.level = level;
        learner.spells.insert(772);
        Synchronize(&learner);
        assert(learner.HasSpell(986011));
        learner.authorized = false;
        Synchronize(&learner);
        assert(!learner.HasSpell(986011) && learner.HasSpell(772));
        learner.authorized = true;
        learner.area = false;
        Synchronize(&learner);
        assert(!learner.HasSpell(986011));
    }
    for (unsigned talent : {0u, 56636u, 56637u, 56638u})
    {
        Player learner;
        root(learner);
        if (talent)
            learner.spells.insert(talent);
        learner.auras[{Taste, learner.guid}] = {1};
        Spell swipe(&learner, 779);
        Unit target;
        Before(&swipe, &learner, swipe.GetSpellInfo());
        bool const empowered = talent == 56638;
        assert(bool(swipe.GetScriptValue(Enchant)) == empowered);
        assert(learner.HasAura(Taste) == !empowered);
        Hit(&swipe, &target, 0, 100);
        assert(learner.HasAura(Blood) == empowered);
        assert(std::abs(target.threat - (empowered ? 33.0f : 0.0f)) < 0.001f);
        if (empowered)
        {
            learner.inactive.insert(56638);
            learner.auras[{Taste, learner.guid}] = {1};
            Spell inactive(&learner, 779);
            Before(&inactive, &learner, inactive.GetSpellInfo());
            assert(!inactive.GetScriptValue(Enchant) && learner.HasAura(Taste));
        }
    }
    for (unsigned level : {1u, 2u, 3u, 4u})
    {
        Player learner;
        root(learner);
        learner.level = level;
        learner.spells.insert(772);
        Synchronize(&learner);
        assert(learner.HasSpell(986011) && !learner.HasSpell(56638));
        Unit target;
        SpellInfo rend{986011, 4};
        for (unsigned stacks = 1; stacks < 12; ++stacks)
        {
            rolls = {19};
            Tick(&target, &learner, 1, &rend);
            assert(learner.GetAura(Blood, learner.guid)->stacks == stacks);
        }
        assert(CanHeal(&learner, &target, 1));
        if (level == 4)
        {
            learner.spells.insert(6807);
            Spell maul(&learner, 6807);
            rolls = {49};
            Hit(&maul, &target, 0, 100);
        }
        else
        {
            rolls = {19};
            Tick(&target, &learner, 1, &rend);
        }
        assert(learner.HasAura(Transform) && !learner.HasAura(Blood));
    }
    requested.clear();
    Player player;root(player);
    player.spells.insert(56638);
    Unit monster,second;
    player.auras[{Taste,player.guid}]={1};
    Spell swipe(&player,779);
    Before(&swipe,&player,swipe.GetSpellInfo());
    assert(swipe.GetScriptValue(Enchant)&&!player.HasAura(Taste));
    Before(&swipe,&player,swipe.GetSpellInfo());
    Hit(&swipe,&monster,0,100);
    Hit(&swipe,&second,0,200);
    assert(std::abs(monster.threat-33)<0.001&&std::abs(second.threat-66)<0.001);
    assert(player.GetAura(Blood,player.guid)->stacks==2);
    Hit(&swipe,&monster,1,100);
    Hit(&swipe,&monster,0,0);
    assert(player.GetAura(Blood,player.guid)->stacks==2);
    Spell ordinary(&player,779);
    Hit(&ordinary,&monster,0,100);
    assert(player.GetAura(Blood,player.guid)->stacks==2);
    Player rival;Spell pvp(&player,779);pvp.SetScriptValue(Enchant,1);
    Hit(&pvp,&rival,0,100);
    assert(player.GetAura(Blood,player.guid)->stacks==3&&rival.threat==0);
    player.spells.erase(56638);
    Spell maul(&player,6808);
    rolls={49,50};
    Hit(&maul,&rival,0,100);Hit(&maul,&rival,0,100);
    assert(player.GetAura(Blood,player.guid)->stacks==4);
    assert((requested==std::vector<unsigned>{50,50}));
    SpellInfo rend{986011,1};
    player.spells.insert(986011);
    requested.clear();rolls={19,20};
    Tick(&monster,&player,1,&rend);Tick(&monster,&player,1,&rend);
    assert(player.GetAura(Blood,player.guid)->stacks==5);
    assert((requested==std::vector<unsigned>{20,20}));
    monster.controlled=true;Tick(&monster,&player,1,&rend);monster.controlled=false;
    Tick(&rival,&player,1,&rend);Tick(&monster,&player,0,&rend);
    SpellInfo stock{772,1};Tick(&monster,&player,1,&stock);
    player.spells.erase(986011);Tick(&monster,&player,1,&rend);player.spells.insert(986011);
    Player otherCaster;otherCaster.spells.insert(986011);Tick(&monster,&otherCaster,1,&rend);
    Unit petCaster;Tick(&monster,&petCaster,1,&rend);
    assert(player.GetAura(Blood,player.guid)->stacks==5&&rolls.empty());
    assert(CanHeal(&player,&monster,1));
    player.health=50;assert(!CanHeal(&player,&monster,1));player.health=49;
    assert(!CanHeal(&player,&player,1)&&!CanHeal(&player,&monster,0));
    HealBlood(&player);
    assert(player.GetAura(Blood,player.guid)->stacks==4&&!CanHeal(&player,&monster,1));
    now=9999;assert(!CanHeal(&player,&monster,1));
    now=10000;assert(CanHeal(&player,&monster,1));
    auto cooldowns=player.cooldowns;
    Clear(&player);assert(player.cooldowns==cooldowns);
    AddBlood(&player);assert(CanHeal(&player,&monster,1));
    player.failCast=true;HealBlood(&player);assert(!player.HasSpellCooldown(Heal));player.failCast=false;
    player.auras[{Blood,player.guid}].stacks=11;
    AddBlood(&player);
    assert(player.HasAura(Transform)&&!player.HasAura(Blood));
    auto count=player.casts[Blood];AddBlood(&player);assert(player.casts[Blood]==count);
    for(unsigned form:{0u,1u,FORM_BEAR,FORM_DIREBEAR}){
        player.form=form;
        assert(Active(&player)==(form==FORM_BEAR||form==FORM_DIREBEAR));
    }
    player.form=FORM_BEAR;player.charmer.value=2;assert(!Active(&player));player.charmer.value=0;
    player.spells.insert(Rend[0]);player.spells.insert(Rend[9]);
    Synchronize(&player);
    assert(player.HasSpell(986011)&&player.HasSpell(986020)&&!player.HasSpell(986012));
    assert(player.replacements[Rend[0]]==986011&&player.replacements[Rend[9]]==986020);
    auto grants=player.grantChanges;Synchronize(&player);assert(player.grantChanges==grants);
    player.inactive.insert(Rend[0]);Synchronize(&player);assert(!player.HasSpell(986011)&&player.GetRegisteredTemporarySpellReplacement(Rend[0])==0);
    player.inactive.erase(Rend[0]);Synchronize(&player);assert(player.HasSpell(986011)&&player.GetRegisteredTemporarySpellReplacement(Rend[0])==986011);
    player.independent.insert(986020);
    player.authorized=false;Synchronize(&player);
    assert(!player.HasSpell(986011)&&player.HasSpell(986020)&&player.HasSpell(Rend[0])&&player.HasSpell(Rend[9]));
    assert(player.replacements[Rend[0]]==0&&player.replacements[Rend[9]]==0);
    player.replacements[Rend[0]]=999001;Synchronize(&player);assert(player.replacements[Rend[0]]==999001);
    assert(!player.HasAura(Transform)&&!player.HasSpellCooldown(Heal));
    player.authorized=true;player.alive=false;Synchronize(&player);assert(!Active(&player));
    player.alive=true;player.area=false;assert(!Active(&player));
    player.area=true;player.loaded=false;assert(!Active(&player));
    Player callbackOwner;root(callbackOwner);callbackOwner.auras[{Blood,callbackOwner.guid}].stacks=3;
    DamageInfo actualDamage{1};ProcEventInfo event{&monster,&actualDamage};
    BloodCallback own{&callbackOwner,callbackOwner.guid};BloodCallback foreign{&callbackOwner,99};
    assert(own.Check(event)&&!foreign.Check(event));
    foreign.Handle(nullptr,event);assert(foreign.prevented&&callbackOwner.casts[Heal]==0);
    own.Handle(nullptr,event);own.Handle(nullptr,event);
    assert(callbackOwner.casts[Heal]==1&&callbackOwner.GetAura(Blood,callbackOwner.guid)->stacks==2);
    Player transformOwner;root(transformOwner);transformOwner.spells.insert(5229);
    TransformCallback foreignTransform{&transformOwner,99};foreignTransform.Apply(nullptr,0);assert(transformOwner.casts[5229]==0);
    TransformCallback ownTransform{&transformOwner,transformOwner.guid};ownTransform.Apply(nullptr,0);assert(transformOwner.casts[5229]==1);
    transformOwner.spells.erase(5229);ownTransform.Apply(nullptr,0);assert(transformOwner.casts[5229]==1);
    assert(rolls.empty());
    std::puts("PASS extracted Carnage owner50/20/33 boundaries, caster/target/form, blood/ICD decisions and source-aware replacement requests");
}

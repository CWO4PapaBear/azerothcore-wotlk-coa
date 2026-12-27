#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;using WeaponAttackType=int;
constexpr unsigned EFFECT_0=0,TEMP_ENCHANTMENT_SLOT=1,MAX_ITEM_ENCHANTMENT_EFFECTS=3,ITEM_ENCHANTMENT_TYPE_EQUIP_SPELL=3,SPELLFAMILY_SHAMAN=11,SPELLVALUE_MELEE_ATTACK_TYPE=11,TRIGGERED_FULL_MASK=1;
constexpr int BASE_ATTACK=0,OFF_ATTACK=1;
struct Effect{unsigned TriggerSpell=0;};using SpellEffectInfo=Effect;
struct SpellInfo{unsigned Id=0,SpellFamilyName=0,rank=1;std::array<unsigned,3>SpellFamilyFlags{};std::array<Effect,3>effects{};SpellInfo const*next=nullptr;unsigned GetRank()const{return rank;}auto const&GetEffects()const{return effects;}SpellInfo const*GetNextRankSpell()const{return next;}};
struct Manager{std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id)const{return rows.contains(id)?&rows.at(id):nullptr;}unsigned GetFirstSpellInChain(unsigned id)const{return id;}}manager,*sSpellMgr=&manager;
struct Enchant{std::array<unsigned,3>type{},spellid{};};struct Store{std::map<unsigned,Enchant>rows;Enchant const*LookupEntry(unsigned id)const{return rows.contains(id)?&rows.at(id):nullptr;}}store;auto&sSpellItemEnchantmentStore=store;
struct Item{unsigned enchant=0;bool broken=false;bool IsBroken()const{return broken;}unsigned GetEnchantmentId(unsigned slot)const{assert(slot==1);return enchant;}};
struct AuraEffect{SpellInfo const*info;unsigned GetId()const{return info->Id;}SpellInfo const*GetSpellInfo()const{return info;}};
struct Unit;using Player=Unit;
struct SpellCastTargets{Unit*target=nullptr;void SetUnitTarget(Unit*p){target=p;}};
struct CustomSpellValues{int hand=-1;void AddSpellMod(unsigned key,int value){assert(key==11);hand=value;}};
struct Unit
{
    bool area=true,world=true,player=true,mapped=false;std::set<unsigned>known{17364,30798};AuraEffect*talent=nullptr;
    std::array<Item*,2>weapons{};std::array<bool,2>usable{true,true};std::vector<std::pair<unsigned,int>>casts;unsigned buffs=0;
    Unit*ToPlayer(){return player?this:nullptr;}bool IsInWorld()const{return world;}
    AuraEffect const*GetAuraEffectOfRankedSpellOrTwin(unsigned id,unsigned slot)const{assert(id==30798&&slot==0);return talent;}
    bool HasActiveSpell(unsigned id)const{return known.contains(id);}bool CanUseAttackType(int hand)const{return usable[hand];}
    Item*GetWeaponForAttack(int hand,bool useable){assert(!useable);return weapons[hand];}
    bool MatchesSpellInteraction(unsigned id,unsigned original)const{return id==original||(mapped&&original==17364&&id==92826&&known.contains(id));}
    void CastSpell(SpellCastTargets const&targets,SpellInfo const*info,CustomSpellValues const*values,unsigned flags){assert(targets.target&&flags==1&&values);casts.emplace_back(info->Id,values->hand);}
    void CastSpell(Unit*target,unsigned id,bool triggered){assert(target==this&&id==965986&&triggered);++buffs;}
};
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}}
struct Spell{Unit*owner;SpellInfo const*info;Unit*GetCaster()const{return owner;}SpellInfo const*GetSpellInfo()const{return info;}};
std::vector<bool>rolls;unsigned rollIndex=0;bool roll_chance_i(int chance){assert(chance==50&&rollIndex<rolls.size());return rolls[rollIndex++];}
namespace Area52Thunderpaw{
@NATIVE@
}
int main()
{
    @SETUP@
    for(unsigned enchant:{@ALL_FIRE@}){Item weapon{enchant};assert(Area52Thunderpaw::EmpoweredElement(&weapon)==987622);}
    for(unsigned enchant:{@ALL_FROST@}){Item weapon{enchant};assert(Area52Thunderpaw::EmpoweredElement(&weapon)==987623);}
    Item fire{@FIRE@},frost{@FROST@},plain{0};assert(!Area52Thunderpaw::EmpoweredElement(&plain)&&!Area52Thunderpaw::EmpoweredElement(nullptr));
    Unit target;
    for(bool a:{false,true})for(bool b:{false,true})for(bool c:{false,true})
    {
        Unit actor;AuraEffect talent{&manager.rows.at(30798)};actor.talent=&talent;actor.weapons={&fire,&frost};
        rolls={a,b,c};rollIndex=0;Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(32175),100);Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(32176),100);
        Spell cast{&actor,&manager.rows.at(17364)};Area52Thunderpaw::EmpoweredAfterCast(&cast);
        assert(rollIndex==3&&actor.casts.size()==unsigned(a)+unsigned(b)&&actor.buffs==unsigned(c));
        if (a)assert(actor.casts.front()==std::make_pair(987622u,0));
        if (b)assert(actor.casts.back()==std::make_pair(987623u,1));
    }
    {Unit actor;AuraEffect talent{&manager.rows.at(830798)};actor.talent=&talent;actor.known={17364,830798};actor.weapons={&frost,&fire};rolls.clear();rollIndex=0;Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(32175),100);Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(32176),100);Spell cast{&actor,&manager.rows.at(17364)};Area52Thunderpaw::EmpoweredAfterCast(&cast);assert((rollIndex==0&&actor.casts==std::vector<std::pair<unsigned,int>>({{987623,0},{987622,1}})&&actor.buffs==1));}
    {Unit actor;AuraEffect talent{&manager.rows.at(830798)};actor.talent=&talent;actor.known={17364,830798,92826};actor.mapped=true;actor.weapons={&frost,&fire};Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(92830),100);Spell cast{&actor,&manager.rows.at(92826)};Area52Thunderpaw::EmpoweredAfterCast(&cast);assert((actor.casts==std::vector<std::pair<unsigned,int>>({{987623,0}})&&actor.buffs==1));}
    for(unsigned failure=0;failure<9;++failure)
    {
        Unit actor;AuraEffect talent{&manager.rows.at(830798)};actor.talent=&talent;actor.known={17364,830798};actor.weapons={&frost,&fire};
        if (failure==0)actor.area=false;
        if (failure==1)actor.world=false;
        if (failure==2)actor.player=false;
        if (failure==3)actor.talent=nullptr;
        if (failure==4)actor.known.erase(830798);
        if (failure==5)actor.known.erase(17364);
        if (failure==6)actor.usable[0]=false;
        if (failure==7)actor.weapons[0]=nullptr;
        if (failure==8)actor.weapons[0]=&plain;
        Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(32175),100);assert(actor.casts.empty());
    }
    {Unit actor;AuraEffect talent{&manager.rows.at(830798)};actor.talent=&talent;actor.known={17364,830798};actor.weapons={&fire,&frost};fire.broken=true;Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(32175),100);fire.broken=false;Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(32175),0);Area52Thunderpaw::EmpoweredHit(&actor,&actor,&manager.rows.at(32175),100);Area52Thunderpaw::EmpoweredHit(&actor,&target,&manager.rows.at(987622),100);assert(actor.casts.empty());}
}

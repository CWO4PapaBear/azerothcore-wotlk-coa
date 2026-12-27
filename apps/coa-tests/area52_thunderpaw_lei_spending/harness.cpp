#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
using int32=std::int32_t;using uint32=std::uint32_t;using uint64=std::uint64_t;using uint8=std::uint8_t;
constexpr unsigned FORM_BEAR=5,FORM_DIREBEAR=8,SPELLVALUE_AURA_STACK=1,SPELLVALUE_AREA52_VOLATILE_DISCHARGE_SNAPSHOT=2,TRIGGERED_FULL_MASK=3,SPELL_CAST_OK=0,DOT=1,SPELL_DIRECT_DAMAGE=2;
struct Effect{unsigned TriggerSpell=0;};using SpellEffectInfo=Effect;
struct SpellInfo
{
    unsigned Id=0;SpellInfo const*next=nullptr;std::array<Effect,3>effects{};
    SpellInfo const*GetNextRankSpell()const{return next;}
    auto const&GetEffects()const{return effects;}
};
struct Manager
{
    std::map<unsigned,SpellInfo>rows;std::map<unsigned,unsigned>roots;
    SpellInfo const*GetSpellInfo(unsigned id)const{return rows.contains(id)?&rows.at(id):nullptr;}
    unsigned GetFirstSpellInChain(unsigned id)const{return roots.contains(id)?roots.at(id):id;}
}manager,*sSpellMgr=&manager;
struct Unit;struct Spell;using Player=Unit;
struct Aura
{
    unsigned stacks=0,charges=0;bool present=false;
    unsigned GetStackAmount()const{return stacks;}
    unsigned GetCharges()const{return charges;}
    void SetCharges(uint8 value){charges=value;}
    void Remove(){present=false;stacks=0;}
};
struct SpellCastTargets{Unit*target=nullptr;void SetUnitTarget(Unit*value){target=value;}};
struct CustomSpellValues{unsigned count=0;void AddSpellMod(unsigned op,unsigned value){assert(op==SPELLVALUE_AREA52_VOLATILE_DISCHARGE_SNAPSHOT);count=value;}};
struct Unit
{
    bool area=true,world=true,loaded=true,active=true,owned=true,foreign=false,player=true,fail=false;
    unsigned form=5,castCount=0,lastRank=0,lastSnapshot=0,chainHits=0,generated=0;
    std::set<unsigned>known;Aura blood,hide;
    void Scale(Spell const*,SpellInfo const*,int,float&,float*);
    Player*ToPlayer(){return player?this:nullptr;}
    bool IsInWorld()const{return world;}
    unsigned GetGUID()const{return 1;}
    unsigned GetShapeshiftForm()const{return form;}
    bool HasAura(unsigned id,unsigned owner)const{assert(id==997129&&owner==1);return owned&&!foreign;}
    bool HasActiveSpell(unsigned id)const{return known.contains(id);}
    bool MatchesSpellInteraction(unsigned id,unsigned original)const{return manager.GetFirstSpellInChain(id)==original;}
    Aura*GetAura(unsigned id,unsigned owner){assert(id==92832&&owner==1);return blood.present?&blood:nullptr;}
    Aura*GetAuraOfRankedSpell(unsigned id,unsigned owner){assert(id==92815&&owner==1);return hide.present?&hide:nullptr;}
    void CastSpell(Unit*target,unsigned id,bool triggered){assert(target==this&&id==92832&&triggered);++generated;blood.present=true;blood.stacks=std::min(6u,blood.stacks+1);}
    void CastCustomSpell(unsigned id,unsigned op,unsigned count,Unit*target,bool triggered){assert(id==92832&&op==SPELLVALUE_AURA_STACK&&target==this&&triggered);blood={count,0,true};}
    unsigned CastSpell(SpellCastTargets const&,SpellInfo const*,CustomSpellValues const*,unsigned);
};
struct Spell
{
    Unit*owner;SpellInfo info;unsigned snapshot=0;
    Unit*GetCaster()const{return owner;}
    SpellInfo const*GetSpellInfo()const{return &info;}
    uint64 GetScriptValue(unsigned key)const{assert(key==92832);return snapshot;}
};
struct Setter{unsigned stored=0;void SetScriptValue(unsigned key,uint64 value){assert(key==92832);stored=value;}void Apply(int value){switch(SPELLVALUE_AREA52_VOLATILE_DISCHARGE_SNAPSHOT){@SETTER@}}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
namespace AscensionMysticEnchant{bool CollectionLoaded(Unit*p){return p->loaded;}bool GrantsActive(Unit*p,unsigned id){assert(id==997129);return p->active;}}
namespace Area52Thunderpaw{
@NATIVE@
}
unsigned Unit::CastSpell(SpellCastTargets const&targets,SpellInfo const*info,CustomSpellValues const*values,unsigned flags)
{
    assert(targets.target&&values&&flags==TRIGGERED_FULL_MASK&&!blood.present);
    ++castCount;lastRank=info->Id;lastSnapshot=values->count;
    if (fail)return 1;
    for(unsigned hit=0;hit<chainHits;++hit)
    {
        Unit enemy;
        Area52Thunderpaw::GenerateVolatileDischarge(this,&enemy,info,100);
    }
    return SPELL_CAST_OK;
}
struct TargetInfo{int damage=0,damageBeforeTakenMods=0;float area52AgilityCriticalDamage=0;};
void Unit::Scale(Spell const* cast,SpellInfo const* spellProto,int damagetype,float&tmpDamage,float*agilityDamage)
{
@SCALE@
}
void SpellScale(Spell const* context,TargetInfo&targetInfo)
{
    float amount=targetInfo.damage;
    context->owner->Scale(context,&context->info,SPELL_DIRECT_DAMAGE,amount,&targetInfo.area52AgilityCriticalDamage);
    targetInfo.damage=int(amount);
    amount=targetInfo.damageBeforeTakenMods;
    context->owner->Scale(context,&context->info,SPELL_DIRECT_DAMAGE,amount,nullptr);
    targetInfo.damageBeforeTakenMods=int(amount);
}

int main()
{
    @SETUP@
    for(int value:{-1,0,1,3,4,6,7,100}){Setter setter;setter.Apply(value);assert(setter.stored==unsigned(std::clamp(value,0,6)));}
    for(unsigned count=0;count<=6;++count)for(unsigned depth=0;depth<=5;++depth)
    {
        Unit player;Spell spell{&player,manager.rows.at(421),count};float step=1;
        for(unsigned jump=0;jump<depth;++jump)step*=.6f;
        TargetInfo target{int(12345*step),int(7654*step),2000*step};
        auto previous=target;SpellScale(&spell,target);float bonus=1+count*.1f;
        assert(target.damage==int(previous.damage*bonus));
        assert(target.damageBeforeTakenMods==int(previous.damageBeforeTakenMods*bonus));
        assert(target.area52AgilityCriticalDamage==previous.area52AgilityCriticalDamage*bonus);
    }
    for(unsigned count=4;count<=6;++count)
    {
        Unit owner,other;Spell cast{&owner,manager.rows.at(421),count};float amount=100.75f,agility=25.25f;
        owner.Scale(&cast,&cast.info,SPELL_DIRECT_DAMAGE,amount,&agility);
        assert(amount==100.75f*(1+count*.1f)&&agility==25.25f*(1+count*.1f));
        float initial=100.75f;
        owner.Scale(nullptr,&cast.info,SPELL_DIRECT_DAMAGE,initial,nullptr);assert(initial==100.75f);
        other.Scale(&cast,&cast.info,SPELL_DIRECT_DAMAGE,initial,nullptr);assert(initial==100.75f);
        owner.Scale(&cast,&cast.info,DOT,initial,nullptr);assert(initial==100.75f);
        SpellInfo wrong;wrong.Id=403;owner.Scale(&cast,&wrong,SPELL_DIRECT_DAMAGE,initial,nullptr);assert(initial==100.75f);
    }
    std::vector<unsigned>wrappers,helpers,chains;
    for(auto const&[id,root]:manager.roots)
    {
        if (root==92826)wrappers.push_back(id);
        if (root==92830)helpers.push_back(id);
        if (root==421)chains.push_back(id);
    }
    assert(wrappers.size()==8&&helpers.size()==8&&chains.size()==8);
    Unit target;
    for(unsigned rank=0;rank<8;++rank)
        for(unsigned initial=0;initial<=6;++initial)
            for(unsigned hits:{0u,3u,21u,85u})
                for(bool hasHide:{false,true})
                {
                    Unit player;player.known={wrappers[rank],chains[rank]};
                    player.blood={initial,0,initial>0};player.hide={0,3,hasHide};player.chainHits=hits;
                    Area52Thunderpaw::GenerateVolatileDischarge(&player,&target,&manager.rows.at(helpers[rank]),100);
                    assert(player.castCount==(initial>3?1u:0u));
                    if (initial>3)
                    {
                        assert(player.lastRank==chains[rank]&&player.lastSnapshot==initial);
                        assert(player.blood.stacks==std::min(6u,hits+1));
                        assert(player.hide.charges==(hasHide?3+initial:3));
                    }
                    else assert(player.blood.stacks==initial+1&&player.hide.charges==3);
                    assert(player.blood.present);
                }
    for(bool known:{false,true})for(bool fail:{false,true})
    {
        Unit player;player.blood={4,0,true};player.hide={0,3,true};player.known={92826};player.fail=fail;
        if (known)player.known.insert(421);
        Area52Thunderpaw::GenerateVolatileDischarge(&player,&target,&manager.rows.at(92830),100);
        assert(player.castCount==unsigned(known));
        assert(player.blood.stacks==((known&&!fail)?1u:5u));
        assert(player.hide.charges==((known&&!fail)?7u:3u));
    }
    {Unit player;player.blood={6,0,true};player.known={421};Area52Thunderpaw::GenerateVolatileDischarge(&player,&target,&manager.rows.at(92830),100);assert(player.castCount==0&&player.blood.stacks==6);}
    {Unit player;player.blood={6,0,true};player.hide={0,254,true};player.known={421,92826};Area52Thunderpaw::GenerateVolatileDischarge(&player,&target,&manager.rows.at(92830),100);assert(player.hide.charges==255);}
    for(unsigned id:chains)for(unsigned stacks=0;stacks<=6;++stacks)for(unsigned snapshot=0;snapshot<=6;++snapshot)
    {
        Unit player;player.blood={stacks,0,stacks>0};Spell spell{&player,manager.rows.at(id),snapshot};
        float expected=1+snapshot*.1f;
        assert(Area52Thunderpaw::DischargeMultiplier(&spell)==expected);
        player.area=false;assert(Area52Thunderpaw::DischargeMultiplier(&spell)==1);
    }
}

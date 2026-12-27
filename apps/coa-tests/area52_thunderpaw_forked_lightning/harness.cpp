#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <vector>
using int32=int;using uint32=unsigned;using uint64=std::uint64_t;using ObjectGuid=unsigned;using SpellTargetObjectTypes=int;using SpellTargetCheckTypes=int;using SpellTargetSelectionCategories=int;using ConditionList=int;
constexpr int SPELL_DAMAGE_CLASS_RANGED=3,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_NONE=0,SPELL_DAMAGE_CLASS_MAGIC=1,SPELL_ATTR4_BOUNCY_CHAIN_MISSILES=1,SPELL_ATTR2_CHAIN_FROM_CASTER=2,SPELLMOD_JUMP_DISTANCE=1;
namespace VMAP{enum class ModelIgnoreFlags{M2};}namespace Acore{enum class WorldObjectSpellAreaTargetSearchReason{Chain};}
struct TargetInfo{ObjectGuid targetGUID=1;};struct Spell;struct Player;struct Unit;
struct WorldObject{unsigned guid;float x=0,y=0;bool los=true,eligible=true,infront=true;WorldObject(unsigned id,float px=0,float py=0):guid(id),x(px),y(py){}ObjectGuid GetGUID()const{return guid;}Unit*ToUnit();bool IsWithinDist(WorldObject const*o,float radius)const{return std::hypot(x-o->x,y-o->y)<=radius;}bool IsWithinLOSInMap(WorldObject const*o,VMAP::ModelIgnoreFlags)const{return o->los;}bool GetDistanceOrder(WorldObject const*a,WorldObject const*b)const{return std::hypot(x-a->x,y-a->y)<std::hypot(x-b->x,y-b->y);}unsigned GetMaxHealth()const{return 100;}unsigned GetHealth()const{return 50;}};
struct Unit:WorldObject{using WorldObject::WorldObject;Player*player=nullptr;Player*ToPlayer(){return player;}Player*GetSpellModOwner(){return player;}bool HasInArc(float,WorldObject const*o)const{return o->infront;}};
Unit*WorldObject::ToUnit(){return static_cast<Unit*>(this);}
struct SpellInfo{unsigned Id=421,DmgClass=1,attributes=0;float JumpDistance=0;bool HasAttribute(unsigned a)const{return attributes&a;}};
struct Player:Unit{bool area=true,world=true,loaded=true,active=true,enchanted=true,twice=false,foreign=false;float jumpMod=1;Player():Unit(900){player=this;}bool IsInWorld()const{return world;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{return root==421&&(id==421||id==930001);}bool HasAura(unsigned id,ObjectGuid caster)const{return caster==guid&&((id==81111&&enchanted&&!foreign)||(id==81091&&twice));}template<class T>void ApplySpellMod(unsigned,int,T&v,Spell*){v*=jumpMod;}};
namespace AscensionFreePick{bool Applies(Player const*p){return p&&p->area;}}
namespace AscensionMysticEnchant{bool CollectionLoaded(Player*p){return p&&p->loaded;}bool GrantsActive(Player const*p,unsigned id){assert(id==81111);return p&&p->active;}}
namespace Area52TrickShots{bool Empowered(Spell const*){return false;}}
namespace ClassDevice{void RemoveIgnored(Unit*,std::list<WorldObject*>&){}}
std::vector<unsigned>draws;unsigned drawIndex=0;
unsigned urand(unsigned low,unsigned high){assert(low==2&&high==4&&drawIndex<draws.size());unsigned value=draws[drawIndex++];assert(value>=2&&value<=4);return value;}
struct Spell{unsigned m_applyMultiplierMask=1;float m_area52AgilityCriticalDamage=0,m_damageMultipliers[3]={1,1,1};int m_damage=0,m_damageBeforeTakenMods=0;Unit*m_originalCaster;void ApplyMultiplier(TargetInfo&,unsigned,float*);Player*owner;Unit*m_caster;SpellInfo info;SpellInfo const*m_spellInfo=&info;std::vector<WorldObject*>pool;std::map<ObjectGuid,uint32>area52ForkedLightningDepths;Spell(Player*p):m_originalCaster(p),owner(p),m_caster(p){}Unit*GetCaster()const{return m_caster;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}void SearchAreaTargets(std::list<WorldObject*>&out,float radius,WorldObject*source,Unit*,int,int,int*,Acore::WorldObjectSpellAreaTargetSearchReason){for(auto*p:pool)if(p->eligible&&source->IsWithinDist(p,radius))out.push_back(p);}void SearchChainTargets(std::list<WorldObject*>&,uint32,WorldObject*,int,int,int,ConditionList*,bool);};
namespace Area52Thunderpaw{
bool ForkedLightning(Spell const*);
bool SelectForkedTargets(Spell*,std::list<WorldObject*>&,std::list<WorldObject*>&,WorldObject*,uint32,float);
float ForkedMultiplier(Spell const*,ObjectGuid,float,float);
@FORKS@
}
@NATIVE@
void Spell::ApplyMultiplier(TargetInfo& targetInfo, unsigned i, float* multiplier)
{
@DAMAGE@
}
void DamagePipeline()
{
    Player p;
    for (float step : {@RANK_STEPS@})
    {
        Spell spell(&p);
        spell.area52ForkedLightningDepths = {{1, 0}, {2, 1}, {3, 1}, {4, 2}, {5, 2}};
        float multipliers[3] = {step, 1, 1};
        for (unsigned id : {1u, 2u, 3u, 4u, 5u})
        {
            TargetInfo target{id};
            unsigned depth = spell.area52ForkedLightningDepths.at(id);
            float expected = depth == 0 ? 1.f : depth == 1 ? step : step * step;
            spell.m_damage = 12345;
            spell.m_damageBeforeTakenMods = 7654;
            spell.m_area52AgilityCriticalDamage = 2000;
            spell.ApplyMultiplier(target, 0, multipliers);
            assert(spell.m_damage == int(12345 * expected));
            assert(spell.m_damageBeforeTakenMods == int(7654 * expected));
            assert(std::abs(spell.m_area52AgilityCriticalDamage - 2000 * expected) < .01f);
            assert(spell.m_damageMultipliers[0] == 1.f);
        }
        Spell ordinary(&p);
        float expected = 1;
        for (unsigned id : {1u, 2u, 3u})
        {
            TargetInfo target{id};
            ordinary.m_damage = 12345;
            ordinary.m_damageBeforeTakenMods = 7654;
            ordinary.m_area52AgilityCriticalDamage = 2000;
            ordinary.ApplyMultiplier(target, 0, multipliers);
            assert(ordinary.m_damage == int(12345 * expected));
            assert(ordinary.m_damageBeforeTakenMods == int(7654 * expected));
            expected *= step;
        }
    }
}

void Dense(unsigned fork){Player p;Spell s(&p);std::vector<Unit>objects;for(unsigned i=0;i<40;++i)objects.emplace_back(i+1,float(i)*.01f);for(auto&o:objects)s.pool.push_back(&o);draws.assign(30,fork);drawIndex=0;std::list<WorldObject*>out;s.SearchChainTargets(out,2,&objects[0],0,0,0,nullptr,false);assert(out.size()==fork+fork*fork);std::set<unsigned>seen{1};for(auto*o:out)assert(seen.insert(o->guid).second);assert(drawIndex==fork+1);assert(s.area52ForkedLightningDepths.size()==out.size()+1);for(auto*o:out){auto depth=s.area52ForkedLightningDepths.at(o->guid);assert(depth==1||depth==2);}
}
void Controls(){for(int control=0;control<9;++control){Player p;Spell s(&p);if(control==0)p.area=false;if(control==1)p.world=false;if(control==2)p.loaded=false;if(control==3)p.active=false;if(control==4)p.enchanted=false;if(control==5)p.twice=true;if(control==6)p.foreign=true;if(control==7)s.info.Id=403;if(control==8)p.player=nullptr;std::vector<Unit>objects;for(unsigned i=0;i<30;++i)objects.emplace_back(i+1,float(i)*.01f);for(auto&o:objects)s.pool.push_back(&o);std::list<WorldObject*>out;draws.assign(30,4);drawIndex=0;s.SearchChainTargets(out,2,&objects[0],0,0,0,nullptr,false);assert(out.size()==2);assert(drawIndex==0);assert(s.area52ForkedLightningDepths.empty());}}
void Multipliers()
{
    Player p;
    Spell spell(&p);
    spell.area52ForkedLightningDepths = {{1, 0}, {2, 1}, {3, 1}, {4, 2}, {5, 2}};
    for (float step : {.6f, .75f, 1.f})
        for (unsigned target : {1u, 2u, 3u, 4u, 5u})
        {
            unsigned depth = spell.area52ForkedLightningDepths.at(target);
            float expected = depth == 0 ? 1.f : depth == 1 ? step : step * step;
            assert(std::abs(Area52Thunderpaw::ForkedMultiplier(&spell, target, .01f, step) - expected) < .00001f);
        }
    assert(Area52Thunderpaw::ForkedMultiplier(&spell, 99, .36f, .6f) == .36f);
    spell.info.Id = 930001;
    assert(Area52Thunderpaw::ForkedLightning(&spell));
    spell.info.Id = 403;
    assert(!Area52Thunderpaw::ForkedLightning(&spell));
    for (unsigned rootForks : {2u, 3u, 4u})
        for (unsigned branchForks : {2u, 3u, 4u})
        {
            Spell cast(&p);
            std::vector<Unit> objects;
            for (unsigned i = 0; i < 40; ++i)
                objects.emplace_back(i + 1, float(i) * .01f);
            for (auto& object : objects)
                cast.pool.push_back(&object);
            draws.assign(1 + rootForks, branchForks);
            draws[0] = rootForks;
            drawIndex = 0;
            std::list<WorldObject*> out;
            cast.SearchChainTargets(out, 2, &objects[0], 0, 0, 0, nullptr, false);
            assert(out.size() == rootForks + rootForks * branchForks);
            assert(out.size() <= 20);
        }
}
void ExtraGenerations()
{
    for (unsigned generations : {0u, 1u, 2u, 3u, 4u, 5u})
        for (unsigned forks : {2u, 3u, 4u})
        {
            Player player;
            Spell spell(&player);
            std::vector<Unit> objects;
            unsigned total = 1;
            unsigned level = 1;
            unsigned parents = 0;
            for (unsigned depth = 1; depth <= generations; ++depth)
            {
                parents += level;
                level *= forks;
                total += level;
            }
            for (unsigned id = 1; id <= total; ++id)
                objects.emplace_back(id, float(id) * .0001f);
            for (auto& object : objects)
                spell.pool.push_back(&object);
            draws.assign(parents, forks);
            drawIndex = 0;
            std::list<WorldObject*> targets;
            spell.area52ForkedLightningDepths.clear();
            if (generations)
                spell.SearchChainTargets(targets, generations, &objects[0], 0, 0, 0, nullptr, false);
            assert(targets.size() == total - 1 && drawIndex == parents);
            std::set<unsigned> unique{1};
            for (auto* target : targets)
            {
                assert(unique.insert(target->guid).second);
                unsigned depth = spell.area52ForkedLightningDepths.at(target->guid);
                assert(depth >= 1 && depth <= generations);
                float expected = 1;
                for (unsigned jump = 0; jump < depth; ++jump)
                    expected *= .6f;
                assert(std::abs(Area52Thunderpaw::ForkedMultiplier(&spell, target->guid, 0, .6f) - expected) < .00001f);
            }
            if (generations == 3 && forks == 4)
                assert(total == 85);
        }
}

int main(){ExtraGenerations();DamagePipeline();Multipliers();Dense(2);Dense(3);Dense(4);Controls();Player p;Spell s(&p);Unit first(1),a(2,9),b(3,-9),c(4,18),d(5,-18),outside(6,31),hidden(7,2),friendly(8,2);hidden.los=false;friendly.eligible=false;s.pool={&first,&a,&b,&c,&d,&outside,&hidden,&friendly};draws.assign(30,4);drawIndex=0;std::list<WorldObject*>out;s.SearchChainTargets(out,2,&first,0,0,0,nullptr,false);assert(out.size()==4);assert(s.area52ForkedLightningDepths.at(2)==1&&s.area52ForkedLightningDepths.at(3)==1&&s.area52ForkedLightningDepths.at(4)==2&&s.area52ForkedLightningDepths.at(5)==2);
Spell range(&p);range.info.JumpDistance=5;p.jumpMod=2;range.pool={&first,&a,&b,&c,&d};drawIndex=0;out.clear();range.SearchChainTargets(out,2,&first,0,0,0,nullptr,false);assert(out.size()==4);p.jumpMod=1;Spell shortRange(&p);shortRange.info.JumpDistance=5;shortRange.pool=range.pool;drawIndex=0;out.clear();shortRange.SearchChainTargets(out,2,&first,0,0,0,nullptr,false);assert(out.empty());
Spell mixed(&p);std::vector<Unit>objects;for(unsigned i=0;i<40;++i)objects.emplace_back(i+1,float(i)*.01f);for(auto&o:objects)mixed.pool.push_back(&o);draws={4,2,3,4,2};drawIndex=0;out.clear();mixed.SearchChainTargets(out,2,&objects[0],0,0,0,nullptr,false);assert(out.size()==15);assert(drawIndex==5);
}

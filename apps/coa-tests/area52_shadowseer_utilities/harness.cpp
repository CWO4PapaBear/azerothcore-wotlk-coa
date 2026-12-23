#include <cassert>
#include <cmath>
#include <cstdint>
#include <set>
#include <vector>
#include <map>
#include <cstdio>
using uint32=std::uint32_t;using uint8=std::uint8_t;using int32=std::int32_t;
using SpellEffIndex=unsigned;using AuraEffectHandleModes=unsigned;using ItemPosCountVec=std::vector<unsigned>;
enum InventoryResult {EQUIP_ERR_OK, EQUIP_ERR_FULL};enum SpellCastResult {SPELL_CAST_OK,SPELL_FAILED_TOO_MANY_OF_ITEM};
constexpr unsigned NULL_BAG=0,NULL_SLOT=0,SPELLFAMILY_WARLOCK=5,AURA_EFFECT_HANDLE_REAPPLY=2,MECHANIC_SNARE=11;
constexpr unsigned SPELL_WARLOCK_IMPROVED_HEALTHSTONE_R1=18692,SPELL_WARLOCK_IMPROVED_HEALTHSTONE_R2=18693;
constexpr unsigned SPELL_WARLOCK_IMPROVED_HEALTH_FUNNEL_R1=18703,SPELL_WARLOCK_IMPROVED_HEALTH_FUNNEL_R2=18704;
constexpr unsigned SPELL_WARLOCK_IMPROVED_HEALTH_FUNNEL_BUFF_R1=60955,SPELL_WARLOCK_IMPROVED_HEALTH_FUNNEL_BUFF_R2=60956;
constexpr unsigned SPELL_WARLOCK_DEMONIC_CIRCLE_SUMMON=48018,SPELL_WARLOCK_DEMONIC_CIRCLE_TELEPORT=48020,SPELL_WARLOCK_DEMONIC_CIRCLE_ALLOW_CAST=62388,SPELL_WARLOCK_SOULSHATTER=32835;
#define LOG_ERROR(...) ((void)0)
struct AuraEffect {unsigned id=0;unsigned GetId()const{return id;}};
struct SpellInfo {unsigned Id=0,rank=1;unsigned GetRank()const{return rank;}unsigned GetSchoolMask()const{return 32;}float GetMaxRange(bool)const{return 40;}};
struct Manager {SpellInfo teleport{48020,1};unsigned GetSpellTwinSource(unsigned id){return id;}unsigned GetSpellTwinFor(unsigned id,unsigned){return id;}SpellInfo const* AssertSpellInfo(unsigned id){assert(id==48020);return &teleport;}}manager;auto* sSpellMgr=&manager;
struct GameObject {float x=1,y=2,z=3,o=4;float GetPositionX(){return x;}float GetPositionY(){return y;}float GetPositionZ(){return z;}float GetOrientation(){return o;}};
struct Player;
struct Unit {
 bool player=false,area52=true,threatList=true;float threat=1,sp=0,penalty=1,distance=0;std::set<unsigned> auras;std::vector<std::pair<Unit*,unsigned>> casts;AuraEffect talent;GameObject* circle=nullptr;unsigned removedObjects=0,teleports=0;std::uint64_t mechanics=0;
 Player* ToPlayer();bool HasAura(unsigned id){return auras.contains(id);}AuraEffect const* GetDummyAuraEffect(unsigned,unsigned,unsigned){return talent.id?&talent:nullptr;}
 void CastSpell(Unit* target,unsigned id,bool triggered){assert(triggered);casts.emplace_back(target,id);target->auras.insert(id);}void RemoveAurasDueToSpell(unsigned id){auras.erase(id);}void RemoveAura(unsigned id){auras.erase(id);}
 float SpellBaseDamageBonusDone(unsigned mask){assert(mask==32);return sp;}float CalculateLevelPenalty(SpellInfo const*){return penalty;}bool CanHaveThreatList(){return threatList;}Unit& GetThreatMgr(){return *this;}float GetThreat(Unit*){return threat;}
 GameObject* GetGameObject(unsigned id){assert(id==48018);return circle;}void RemoveGameObject(unsigned id,bool del){assert(id==48018&&del);circle=nullptr;++removedObjects;}bool IsWithinDist(GameObject*,float range){return distance<=range;}
 void NearTeleportTo(float x,float y,float z,float o,bool a,bool b,bool c,bool d){assert(x==1&&y==2&&z==3&&o==4&&!a&&!b&&!c&&d);++teleports;}void RemoveAurasWithMechanic(std::uint64_t mask){mechanics=mask;}
};
struct Player:Unit {InventoryResult inventory=EQUIP_ERR_OK;unsigned queriedItem=0;Player(){player=true;}InventoryResult CanStoreNewItem(unsigned,unsigned,ItemPosCountVec&,unsigned item,unsigned count,void*){assert(count==1);queriedItem=item;return inventory;}};
Player* Unit::ToPlayer(){return player?static_cast<Player*>(this):nullptr;}
namespace AscensionFreePick {bool Applies(Player const* p){return p&&p->area52;}}
struct Context {Unit* caster=nullptr;Unit* target=nullptr;SpellInfo info;std::vector<unsigned> created;Unit* GetCaster(){return caster;}Unit* GetHitUnit(){return target;}Unit* GetTarget(){return target;}SpellInfo const* GetSpellInfo(){return &info;}unsigned GetId(){return info.Id;}void CreateItem(unsigned effect,unsigned id){assert(effect==0);created.push_back(id);}};
@HANDLERS@
int main()
{
 Player owner;Unit pet;Healthstone h;h.caster=&owner;h.target=&owner;
 for(unsigned rank=1;rank<=8;++rank)for(unsigned talent=0;talent<=2;++talent){h.info.rank=rank;owner.talent.id=talent==1?18692:talent==2?18693:0;owner.inventory=EQUIP_ERR_OK;assert(h.CheckCast()==SPELL_CAST_OK);assert(owner.queriedItem==Healthstone::iTypes[rank-1][0]);h.HandleScriptEffect(0);assert(h.created.back()==Healthstone::iTypes[rank-1][talent]);owner.inventory=EQUIP_ERR_FULL;assert(h.CheckCast()==SPELL_FAILED_TOO_MANY_OF_ITEM);}
 h.info.rank=0;auto count=h.created.size();h.HandleScriptEffect(0);assert(h.created.size()==count);h.info.rank=9;h.HandleScriptEffect(0);assert(h.created.size()==count);h.target=nullptr;h.HandleScriptEffect(0);assert(h.created.size()==count);
 Ward w;w.caster=&owner;for(float sp:{0.f,123.f,1000.f})for(float penalty:{0.f,.5f,1.f}){owner.sp=sp;owner.penalty=penalty;int32 amount=290;bool recalc=true;w.CalculateAmount(nullptr,amount,recalc);assert(amount==290+int32(.8068f*sp*penalty));assert(!recalc);}w.caster=nullptr;int32 amount=290;bool recalc=true;w.CalculateAmount(nullptr,amount,recalc);assert(amount==290&&!recalc);
 Shadowflame sf;sf.caster=&owner;sf.target=&pet;for(auto [id,dot]:{std::pair{47897u,47960u},std::pair{61290u,61291u},std::pair{954958u,954963u},std::pair{954959u,954964u},std::pair{954960u,954965u},std::pair{954961u,954966u},std::pair{954962u,954967u}}){sf.info.Id=id;sf.HandleSchoolDMG(0);assert(owner.casts.back()==std::make_pair(static_cast<Unit*>(&pet),dot));}count=owner.casts.size();sf.target=nullptr;sf.HandleSchoolDMG(0);assert(owner.casts.size()==count);
 Soulshatter ss;ss.caster=&owner;ss.target=&pet;for(bool list:{false,true})for(float threat:{0.f,1.f,100.f}){pet.threatList=list;pet.threat=threat;count=owner.casts.size();ss.HandleDummy(0);assert(owner.casts.size()==count+(list&&threat>0));if(list&&threat>0)assert(owner.casts.back().second==32835);}ss.target=nullptr;ss.HandleDummy(0);
 Funnel f;f.caster=&owner;f.target=&pet;for(unsigned rank=0;rank<=2;++rank){owner.auras.clear();pet.auras.clear();if(rank)owner.auras.insert(rank==1?18703:18704);f.ApplyEffect(nullptr,0);assert(pet.HasAura(60955)==(rank==1));assert(pet.HasAura(60956)==(rank==2));f.RemoveEffect(nullptr,0);assert(!pet.HasAura(60955)&&!pet.HasAura(60956));}f.caster=nullptr;f.ApplyEffect(nullptr,0);
 Circle c;c.target=&owner;c.info.Id=48018;GameObject go;owner.circle=&go;for(float distance:{0.f,40.f,40.01f,80.f}){owner.distance=distance;c.HandleDummyTick(nullptr);assert(owner.HasAura(62388)==(distance<=40));}owner.distance=0;c.HandleDummyTick(nullptr);count=owner.casts.size();c.HandleDummyTick(nullptr);assert(owner.casts.size()==count);owner.circle=nullptr;c.HandleDummyTick(nullptr);assert(!owner.HasAura(62388));owner.auras.insert(62388);owner.area52=false;c.HandleDummyTick(nullptr);assert(owner.HasAura(62388));owner.area52=true;owner.circle=&go;c.HandleRemove(nullptr,AURA_EFFECT_HANDLE_REAPPLY);assert(owner.circle==&go&&!owner.HasAura(62388));c.HandleRemove(nullptr,0);assert(!owner.circle&&owner.removedObjects==1);
 Teleport tp;tp.target=&owner;owner.circle=&go;tp.HandleTeleport(nullptr,0);assert(owner.teleports==1&&owner.mechanics==(1ULL<<MECHANIC_SNARE));owner.circle=nullptr;tp.HandleTeleport(nullptr,0);assert(owner.teleports==1);tp.target=&pet;tp.HandleTeleport(nullptr,0);assert(pet.teleports==0);
 std::puts("PASS native utility handler regression cases");
}

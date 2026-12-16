#include "NamedClientModifiers.h"
#include "NamedClientTransport.h"
#include <cassert>
#include <set>
#include <vector>
#include <array>
#include <unordered_map>
#include <cstring>
#include <algorithm>
using uint8=uint8_t;using uint16=uint16_t;using uint32=uint32_t;using int32=int32_t;using int64=int64_t;
constexpr uint8 SPELLMOD_COST=14,SPELLMOD_COOLDOWN=11;
constexpr uint16 SMSG_SET_FLAT_SPELL_MODIFIER=0x266,SMSG_SET_PCT_SPELL_MODIFIER=0x267;
constexpr int PLAYERSPELL_REMOVED=2;
struct SpellAffectEntry {uint32 ID,ModifierSpellID;int32 AffectedSpellID;};
std::vector<SpellAffectEntry const*> sSpellAffectStore;
constexpr unsigned EFFECT_0=0,EFFECT_1=1,SPELL_AURA_ADD_PCT_MODIFIER=108;
struct ExtraEffect {unsigned MiscValue=0;std::array<uint32,3> SpellClassMask{};bool IsAura(unsigned)const{return false;}};
bool operator&(std::array<uint32,3>const&a,std::array<uint32,3>const&b){return (a[0]&b[0])||(a[1]&b[1])||(a[2]&b[2]);}
struct SpellInfo {uint32 Id,SpellFamilyName=9;std::array<uint32,3> SpellFamilyFlags{4096,0,0};bool passive=false;uint32 AttributesEx3=0;bool IsPassive()const{return passive;}std::array<ExtraEffect,3>Effects;};
struct Manager {uint32 GetNextSpellInChain(uint32){return 0;}std::map<uint32,SpellInfo> rows;SpellInfo const* GetSpellInfo(uint32 id){auto it=rows.find(id);return it==rows.end()?nullptr:&it->second;}} manager;
Manager* sSpellMgr=&manager;
struct WorldPacket {uint16 opcode;std::vector<uint8> bytes;WorldPacket(uint16 op,unsigned):opcode(op){}template<class T>WorldPacket& operator<<(T value){for(unsigned n=0;n<sizeof(T);++n)bytes.push_back(uint8(uint64_t(value)>>(n*8)));return *this;}};
constexpr int UNIT_AURA_TYPE=0,AURA_EFFECT_HANDLE_REAL=0;
#define ASSERT assert
#define LOG_DEBUG(...) ((void)0)
class AuraApplication;
struct AuraEffect {uint32 GetAuraType(){return 0;}int32 GetAmount(){return 0;}void HandleEffect(AuraApplication*,int,bool){}void CleanupTriggeredSpells(Unit*){}} effect;
struct Aura {AuraApplication*GetApplicationOfTarget(uint32){return nullptr;}bool expired=false;uint8 m_procCharges=2;bool m_isUsingCharges=true;Unit* owner=nullptr;uint32 id=56453;bool IsExpired()const{return expired;}uint8 GetCharges()const{return m_procCharges;}uint32 GetId()const{return id;}int GetType(){return UNIT_AURA_TYPE;}Unit* GetUnitOwner(){return owner;}void SetNeedClientUpdateForTargets(){}void SetCharges(uint8);AuraEffect* GetEffect(uint8){return &effect;}};
struct Session {Area52TrickClient::SessionState state;bool compat=true,loading=false;auto& GetTrickClientState(){return state;}bool IsAscensionCompatEnabled()const{return compat;}bool PlayerLoading()const{return loading;}};
struct PlayerSpell {int State=0;bool Active=true;uint8 mask=1;bool IsInSpec(uint8 spec){return mask&(1<<spec);}};
class Unit {public:virtual Player* ToPlayer(){return nullptr;}};
class Player:public Unit {public:Session session;bool inworld=true,owns=true;Aura aura;bool hasAura=true;std::map<uint32,PlayerSpell*> learned;std::vector<WorldPacket> packets;Player*ToPlayer()override{return this;}Session*GetSession()const{return const_cast<Session*>(&session);}bool IsInWorld()const{return inworld;}uint32 GetGUID()const{return 1;}Aura*GetAura(uint32,uint32){return hasAura?&aura:nullptr;}auto const&GetSpellMap()const{return learned;}uint8 GetActiveSpec()const{return 0;}void SendDirectMessage(WorldPacket const*p){packets.push_back(*p);}};
class AuraApplication {public:Aura* base;Unit* target;uint8 _flags=0,_effectsToApply=1;Aura* GetBase(){return base;}Unit*GetTarget(){return target;}bool HasEffect(uint8 i){return _flags&(1<<i);}void SetNeedClientUpdate(){}void _HandleEffect(uint8,bool);};
namespace Area52MysticRealm {bool applies=true;bool UsesFreePickEngine(){return applies;}}
namespace Area52TrickShots {bool Owns(Player*p){return p&&p->owns;}bool Multi(Player*,SpellInfo const*i){return i->Id==978762||i->Id==900001||std::any_of(Area52TrickClient::Bindings.begin(),Area52TrickClient::Bindings.end(),[&](auto const& b){return b.target==i->Id;});}bool Focused(Player*,SpellInfo const*i){return i->Id==978762;}}
namespace AscensionFreePick{bool Applies(Player const*p){return p&&Area52MysticRealm::UsesFreePickEngine();}}
// ACTUAL_TRANSPORT
// ACTUAL_AURA_CALLBACKS
uint32 read32(std::vector<uint8>const& b,unsigned i){uint32 n;memcpy(&n,b.data()+i,4);return n;}
int main(){using namespace Area52TrickClient;
 for(uint32 id:{979212u,2643u,14288u,978762u,900001u})manager.rows.emplace(id,SpellInfo{id});
 std::vector<SpellAffectEntry> rows;rows.reserve(Bindings.size());
 for(auto const& binding:Bindings){manager.rows.emplace(binding.helper,SpellInfo{binding.helper});manager.rows.emplace(binding.target,SpellInfo{binding.target});rows.push_back({binding.row,binding.helper,int32(binding.target)});}
 for(auto const& row:rows)sSpellAffectStore.push_back(&row);
 Player p;p.aura.owner=&p;AuraApplication app{&p.aura,&p};PlayerSpell a,b,c,replacement;for(auto entry:{std::pair{2643u,&a},{14288u,&b},{978762u,&c},{900001u,&replacement}})p.learned.insert(entry);
 std::vector<PlayerSpell> otherRanks(Bindings.size());for(unsigned i=0;i<Bindings.size();++i)p.learned.try_emplace(Bindings[i].target,&otherRanks[i]);
 assert(!Ready());Refresh(&p);assert(p.packets.empty());InitializeCatalog();assert(Ready());
 p.session.loading=true;ObserveFamily(&p,0x267,12,14,30,9);ObserveFamily(&p,0x266,12,14,25,9);assert(p.packets.empty());
 p.session.loading=false;Refresh(&p);assert(p.session.state.percentage.applied.at({2643,14})==-130);assert(p.session.state.flat.applied.at({2643,14})==-25);
 assert(!p.session.state.percentage.applied.count({978762,14}));assert(!p.session.state.percentage.applied.count({900001,14})); // unmapped replacement fails closed
 for(auto const& binding:Bindings){assert(p.session.state.percentage.applied.at({binding.target,14})==-130);assert(p.session.state.flat.applied.at({binding.target,14})==-25);}
 unsigned packets=p.packets.size();Refresh(&p);p.aura.SetCharges(1);assert(p.packets.size()==packets);
 for(auto const& mod:p.packets){assert(mod.opcode==0x266||mod.opcode==0x267);assert(mod.bytes.size()==10&&mod.bytes[0]==1);uint32 helper=read32(mod.bytes,6);auto binding=std::find_if(Bindings.begin(),Bindings.end(),[helper](auto const& b){return b.helper==helper;});assert(binding!=Bindings.end()&&binding->target!=978762);}
 app._HandleEffect(0,true);p.hasAura=false;app._HandleEffect(0,false);assert(p.session.state.flat.applied.empty()&&p.session.state.percentage.applied.empty());
 p.hasAura=true;app._HandleEffect(0,true);p.owns=false;AuraChanged(&p,979210);assert(p.session.state.percentage.applied.empty());
 p.owns=true;Refresh(&p);a.Active=false;Refresh(&p);assert(!p.session.state.percentage.applied.count({2643,14}));a.Active=true;Refresh(&p);
 p.session.state.ClientMapsCleared();p.session.loading=true;ObserveFamily(&p,0x267,12,14,30,9);p.session.loading=false;Refresh(&p);assert(p.session.state.percentage.applied.at({2643,14})==-130);
 auto previous=p.session.state.percentage.applied;packets=p.packets.size();ObserveFamily(&p,0x267,12,14,INT32_MAX,9);assert(p.session.state.percentage.applied==previous&&p.packets.size()==packets);ObserveFamily(&p,0x267,12,14,30,9);
 Closing(&p);assert(p.session.state.percentage.applied.empty());Refresh(&p);assert(p.session.state.percentage.applied.empty());
 SpellAffectEntry conflict{123,Bindings.front().helper,1};sSpellAffectStore.push_back(&conflict);InitializeCatalog();assert(!Ready());sSpellAffectStore.clear();Area52MysticRealm::applies=false;InitializeCatalog();assert(!Ready());
 State extremes;extremes.applied[{2643,14}]=INT32_MIN;extremes.Reconcile({{{2643,14},INT32_MAX}},[](auto,auto,auto){assert(false);return true;});assert(extremes.applied.at({2643,14})==INT32_MIN);
}

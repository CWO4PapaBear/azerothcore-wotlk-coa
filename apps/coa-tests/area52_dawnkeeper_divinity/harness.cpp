#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <functional>
#include <limits>
#include <list>
#include <map>
#include <string>
#include <string_view>
#include <vector>
using uint32=std::uint32_t;using uint64=std::uint64_t;using uint8=std::uint8_t;using int32=std::int32_t;using ObjectGuid=unsigned;
using namespace std::chrono_literals;
constexpr unsigned EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,PROC_FLAG_DONE_PERIODIC=1,SPELL_SCHOOL_MASK_HOLY=2,BEACON_OF_DIVINITY_HEAL=986085,BEACON_OF_DIVINITY_CDR=986087,BEACON_OF_DIVINITY_TARGETS=5,FAVOR_SPENT_WINDOW_MS=1000,TRIGGERED_FULL_MASK=0;constexpr float BEACON_OF_DIVINITY_RANGE=20;
enum SpellValueMod{SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT,SPELLVALUE_AREA52_AGILITY_BASE_DAMAGE,SPELLVALUE_BASE_POINT0,SPELLVALUE_BASE_POINT1,SPELLVALUE_BASE_POINT2,SPELLVALUE_RADIUS_MOD,SPELLVALUE_MAX_TARGETS,SPELLVALUE_AURA_STACK,SPELLVALUE_AURA_DURATION,SPELLVALUE_FORCED_CRIT_RESULT,SPELLVALUE_MISCVALUE0,SPELLVALUE_MISCVALUE1,SPELLVALUE_MISCVALUE2,SPELLVALUE_MELEE_ATTACK_TYPE};
namespace Area52ArcaneBlast{constexpr unsigned SnapshotKey=1;}
template<class T,class U>auto CalculatePct(T n,U p){return n*p/100;}
struct SpellEffectInfo{int DieSides=@DIE@;int CalcBaseValue(int)const;};@BASE@
struct SpellInfo{unsigned Id=635,SchoolMask=2,MaxAffectedTargets=0;std::string name="Holy Light";SpellEffectInfo Effects[3]{};unsigned GetSchoolMask()const{return SchoolMask;}};
struct SpellValue{int EffectBasePoints[3]{},MiscVal[3]{};float RadiusMod=1;unsigned MaxAffectedTargets=0;uint8 AuraStackAmount=0;int AuraDuration=0;bool ForcedCritResult=false;};
struct Spell{int m_area52FavorHealingPct=50,m_area52AgilityBaseDamage=0;SpellInfo const*m_spellInfo=nullptr;SpellValue value;SpellValue*m_spellValue=&value;SpellValue const*GetSpellValue()const{return m_spellValue;}void SetScriptValue(unsigned,uint64){}void SetScriptMeleeAttackType(int){}void SetSpellValue(SpellValueMod,int);};@SETTER@
struct Unit;using Player=Unit;
struct Aura{unsigned id=53563;time_t applied=100;time_t GetApplyTime()const{return applied;}};
struct SpentFavor{unsigned At=20000;time_t Applied=100;};struct SpentFavorData{SpentFavor Favor;};constexpr char SpentFavorKey[]="key";
struct Data{SpentFavorData spent;bool present=false;template<class T>T const*Get(char const*)const{return present?&spent:nullptr;}};
struct Events{std::vector<std::function<void()>>tasks;template<class F>void AddEventAtOffset(F f,std::chrono::milliseconds){tasks.push_back(f);}void run(){auto copy=tasks;tasks.clear();for(auto&f:copy)f();}};
struct CustomSpellValues{std::map<int,int>values;void AddSpellMod(int k,int v){values[k]=v;}};
struct SpellCastTargets{Unit*unit=nullptr;void SetUnitTarget(Unit*u){unit=u;}void SetDst(Unit const&){};};
struct Unit{unsigned guid=7;bool realm=true,alive=true,full=false,totem=false,raid=true,los=true,online=true;float hp=50,pos=0;std::map<std::pair<std::string,unsigned>,Aura>auras;Data CustomData;Events m_Events;std::vector<std::pair<Unit*,int>>heals;unsigned cooldownCasts=0;Unit*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{return root==635&&(id==635||id==900001);}bool HasAura(unsigned id,unsigned caster)const{auto it=auras.find({"Beacon of Light",caster});return id==53563&&it!=auras.end()&&it->second.id==id;}bool IsAlive()const{return alive;}bool IsFullHealth()const{return full;}bool IsTotem()const{return totem;}float GetHealthPct()const{return hp;}bool IsInRaidWith(Unit*u)const{return u->raid;}bool IsWithinLOSInMap(Unit*u)const{return u->los;}void CastSpell(Unit*target,unsigned id,bool){assert(target==this&&id==986087);++cooldownCasts;}void CastSpell(SpellCastTargets const&,SpellInfo const*,CustomSpellValues const*,unsigned);};
namespace AscensionFreePick{bool Applies(Unit*);}
struct Child{Unit*caster;Spell*spell;int hit=0;Unit*GetOriginalCaster()const{return caster;}Spell*GetSpell()const{return spell;}SpellInfo const*GetSpellInfo()const{return spell->m_spellInfo;}void SetHitHeal(int n){hit=n;}@PRESERVE@};
void Unit::CastSpell(SpellCastTargets const&t,SpellInfo const*info,CustomSpellValues const*v,unsigned){Spell cast;cast.m_spellInfo=info;cast.SetSpellValue(SPELLVALUE_BASE_POINT0,v->values.at(SPELLVALUE_BASE_POINT0));Child child{this,&cast,cast.value.EffectBasePoints[0]+info->Effects[0].DieSides};child.PreserveArea52Amount();heals.push_back({t.unit,child.hit});}
Unit*connected=nullptr;namespace ObjectAccessor{Player*FindPlayer(unsigned guid){return connected&&connected->guid==guid&&connected->online?connected:nullptr;}}
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
namespace GameTime{std::chrono::milliseconds now{20000};std::chrono::milliseconds GetGameTimeMS(){return now;}}
Aura*AuraNamed(Unit*u,std::string_view name,unsigned owner=0){for(auto&[k,v]:u->auras)if(k.first==name&&(!owner||k.second==owner))return &v;return nullptr;}
bool Named(SpellInfo const*i,std::string_view n){return i&&i->name==n;}
std::vector<Unit*>world;std::list<Unit*>FriendsNear(Unit*center,Unit*,float range){std::list<Unit*>out;for(auto*u:world)if(std::abs(u->pos-center->pos)<=range)out.push_back(u);return out;}
@SELECT@
struct HealInfo{Unit*target;SpellInfo*info;unsigned heal=1000,effective=700;SpellInfo const*GetSpellInfo()const{return info;}Unit*GetTarget()const{return target;}unsigned GetHeal()const{return heal;}unsigned GetEffectiveHeal()const{return effective;}};
struct ProcEventInfo{Unit*actor,*target;HealInfo*heal;Spell*spell;unsigned type=0;Unit*GetActor()const{return actor;}HealInfo const*GetHealInfo()const{return heal;}Spell const*GetProcSpell()const{return spell;}unsigned GetTypeMask()const{return type;}};
bool IsDirectHeal(ProcEventInfo const&e){return e.heal&&e.heal->info&&!(e.type&1);}
struct Manager{SpellInfo radiance{986085,2,0,"Radiance"};SpellInfo const*GetSpellInfo(unsigned id){return id==986085?&radiance:nullptr;}}manager,*sSpellMgr=&manager;
int CustomBasePoints(unsigned,int amount){return amount-manager.radiance.Effects[0].DieSides;}
struct AuraEffect{int GetAmount()const{return 30;}};
struct Script{Unit*owner;time_t _spentFavor=0;Unit*GetTarget()const{return owner;}void PreventDefaultAction(){}@METHODS@};
int main(){Unit owner,beacon,outsider,blocked,dead,full,totem,far;connected=&owner;beacon.guid=8;beacon.auras[{"Beacon of Light",7}]={};owner.auras[{"Divine Favor",7}]={};outsider.raid=false;outsider.hp=1;blocked.los=false;blocked.hp=2;dead.alive=false;full.full=true;totem.totem=true;far.pos=21;
std::array<Unit,6>eligible;for(unsigned i=0;i<6;++i){eligible[i].guid=10+i;eligible[i].hp=10+i*10;}world={&outsider,&blocked,&dead,&full,&totem,&far};for(auto&u:eligible)world.push_back(&u);world.push_back(&beacon);
SpellInfo info;HealInfo heal{&beacon,&info};Spell cast;ProcEventInfo event{&owner,&beacon,&heal,&cast};Script script{&owner};AuraEffect effect;assert(script.CheckProc(event));script.HandleProc(&effect,event);assert(owner.heals.size()==6&&owner.heals[0].first==&beacon);for(unsigned i=0;i<5;++i)assert(owner.heals[i+1].first==&eligible[i]);for(auto const&h:owner.heals)assert(h.second==300);owner.m_Events.run();assert(owner.cooldownCasts==1);
owner.heals.clear();cast.m_area52FavorHealingPct=0;script._spentFavor=0;owner.auras.erase({"Divine Favor",7});owner.CustomData.present=true;script.HandleProc(&effect,event);assert(owner.heals.empty());cast.m_area52FavorHealingPct=50;script.HandleProc(&effect,event);assert(owner.heals.size()==6);owner.heals.clear();script.HandleProc(&effect,event);assert(owner.heals.empty());
owner.online=false;owner.m_Events.run();assert(owner.cooldownCasts==1);owner.online=true;owner.CustomData.present=false;owner.auras[{"Divine Favor",7}]={53563,101};script._spentFavor=0;heal.effective=0;owner.cooldownCasts=0;script.HandleProc(&effect,event);owner.m_Events.run();assert(owner.cooldownCasts==0);
for(unsigned fail=0;fail<4;++fail){auto e=event;HealInfo h=heal;e.heal=&h;Unit foreign;foreign.guid=99;if(fail==0)e.actor=&foreign;if(fail==1)e.type=1;if(fail==2)h.heal=0;if(fail==3)owner.auras[{"Natural Zeal",7}]={};assert(!script.CheckProc(e));owner.auras.erase({"Natural Zeal",7});}
for(int rolled:{1,4,8}){Spell payload;payload.m_spellInfo=&manager.radiance;payload.SetSpellValue(SPELLVALUE_BASE_POINT0,300);Child child{&owner,&payload,299+rolled+1200};child.PreserveArea52Amount();assert(child.hit==300);owner.realm=false;child.hit=299+rolled+1200;child.PreserveArea52Amount();assert(child.hit==299+rolled+1200);owner.realm=true;}
owner.heals.clear();heal.effective=700;owner.auras[{"Divine Favor",7}]={53563,103};script._spentFavor=0;beacon.auras[{"Beacon of Light",7}].id=53651;script.HandleProc(&effect,event);assert(owner.heals.empty());owner.m_Events.run();owner.cooldownCasts=0;beacon.auras[{"Beacon of Light",7}].id=53563;info.Id=900001;info.name="Authorized replacement";owner.cooldownCasts=0;script.HandleProc(&effect,event);owner.m_Events.run();assert(owner.cooldownCasts==1);owner.heals.clear();info.Id=19750;info.name="Holy Light";owner.cooldownCasts=0;script.HandleProc(&effect,event);owner.m_Events.run();assert(owner.cooldownCasts==0);info.Id=635;
owner.realm=false;owner.heals.clear();script._spentFavor=0;script.HandleProc(&effect,event);assert(owner.heals.size()==6&&owner.heals[1].first==&outsider);for(auto const&h:owner.heals)assert(h.second==299);
}

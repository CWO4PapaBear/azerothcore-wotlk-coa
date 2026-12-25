#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <list>
#include <map>
using uint32=std::uint32_t;using int32=std::int32_t;using CurrentSpellTypes=unsigned;
enum{CURRENT_GENERIC_SPELL=0,CURRENT_CHANNELED_SPELL=1,SPELL_STATE_PREPARING=0,SPELL_STATE_CASTING=1,SPELL_STATE_FINISHED=2,SPELL_SCHOOL_MASK_HOLY=2,EFFECT_0=0,SPELL_EFFECT_HEAL=10,SPELL_EFFECT_HEAL_PCT=136,SPELL_EFFECT_HEAL_MAX_HEALTH=67,SPELL_AURA_PERIODIC_HEAL=8,SPELL_ATTR6_NO_PUSHBACK=1,SPELLMOD_NOT_LOSE_CASTING_TIME=1,SPELL_AURA_REDUCE_PUSHBACK=149,SMSG_SPELL_DELAYED=1,SPELL_MISS_NONE=0};
#define LOG_DEBUG(...) ((void)0)
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100;}
template<class A,class B>void AddPct(A&a,B b){a+=CalculatePct(a,b);}
struct SpellInfo{unsigned Id=635,school=2,effect=10,aura=0;bool noPush=false;int duration=4000;struct Effect{int CalcValue()const{return -20;}}Effects[3];unsigned GetSchoolMask()const{return school;}bool HasEffect(unsigned n)const{return n==effect;}bool HasAura(unsigned n)const{return n==aura;}bool HasAttribute(unsigned)const{return noPush;}int GetDuration()const{return duration;}};
namespace Area52Holy{@HEALING@}
struct WorldPacket{WorldPacket(unsigned,unsigned){}template<class T>WorldPacket&operator<<(T const&){return *this;}};
struct DynamicObject{void Delay(int){}};
struct Spell;
struct Unit{bool realm=true,player=true;unsigned rank=3;bool helper=false;int reduction=0;std::array<Spell*,2>current{};Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}bool HasAura(unsigned id)const{return id==215012?rank==3:id==831830&&helper;}Spell*GetCurrentSpell(unsigned slot){return current.at(slot);}void ApplySpellMod(unsigned,unsigned,int&,Spell*){}int GetTotalAuraModifier(unsigned){return reduction;}unsigned GetPackGUID(){return 1;}unsigned GetGUID(){return 1;}void SendMessageToSet(WorldPacket*,bool){}void DelayOwnedAuras(unsigned,unsigned,int){}DynamicObject*GetDynObject(unsigned){return nullptr;}};
namespace ObjectAccessor{Unit*GetUnit(Unit&,unsigned){return nullptr;}}
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
struct Manager{bool present=true;SpellInfo info;SpellInfo const*GetSpellInfo(unsigned){return present?&info:nullptr;}}manager,*sSpellMgr=&manager;
struct Spell{Unit*m_caster;SpellInfo*m_spellInfo;unsigned state=0,hits=0,m_originalCasterGUID=1;int m_timer=1000,m_casttime=2000,m_channeledDuration=4000;struct TargetInfo{unsigned missCondition=0,targetGUID=1;};std::list<TargetInfo>m_UniqueTargetInfo;unsigned getState()const{return state;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}bool isDelayableNoMore(){return hits++>=2;}void Delayed();void DelayedChannel();void SendChannelUpdate(int){}};
@DELAYED@
@CHANNEL@
float cap(Unit*victim,bool ranged=false){float crit=0;if(!ranged){@CAPSTONE@}return crit;}
int main(){Unit victim;SpellInfo heal;Spell cast{&victim,&heal,0,0,1,1000,2000,4000,{}};
for(unsigned rank:{1u,2u,3u})for(bool realm:{false,true})for(unsigned school:{2u,8u,32u})for(unsigned state:{0u,1u,2u})for(unsigned slot:{0u,1u}){victim.rank=rank;victim.realm=realm;heal.school=school;cast.state=state;victim.current={};victim.current[slot]=&cast;assert(cap(&victim)==((rank==3&&realm&&school==2&&state!=2)?-20:0));assert(cap(&victim,true)==0);}
victim.rank=3;victim.realm=true;heal.school=2;cast.state=0;victim.current={&cast,nullptr};heal.effect=2;assert(cap(&victim)==0);heal.effect=10;victim.helper=true;assert(cap(&victim)==0);victim.helper=false;manager.present=false;assert(cap(&victim)==0);manager.present=true;victim.current={};assert(cap(&victim)==0);
for(int reduction:{0,33,66,100}){victim.reduction=reduction;Spell normal{&victim,&heal,0,0,1,1000,2000,4000,{}};normal.Delayed();int delta=500-500*reduction/100;assert(normal.m_timer==1000+delta);normal.Delayed();assert(normal.m_timer==1000+2*delta);normal.Delayed();assert(normal.m_timer==1000+2*delta);Spell channel{&victim,&heal,1,0,1,4000,4000,8000,{}};channel.DelayedChannel();int loss=2000-2000*reduction/100;assert(channel.m_timer==4000-loss);channel.DelayedChannel();assert(channel.m_timer==4000-2*loss);channel.DelayedChannel();assert(channel.m_timer==4000-2*loss);}
victim.reduction=0;cast.hits=0;cast.m_timer=1900;cast.Delayed();assert(cast.m_timer==2000);cast.hits=0;cast.m_timer=100;cast.state=1;cast.DelayedChannel();assert(cast.m_timer==0);
}

#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <list>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;
enum{SPELL_ATTR6_NO_PUSHBACK=1,SPELLMOD_NOT_LOSE_CASTING_TIME=1,SPELL_AURA_REDUCE_PUSHBACK=149,SMSG_SPELL_DELAYED=0,SPELL_STATE_CASTING=1,SPELL_MISS_NONE=0,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,UNIT_FIELD_POWER_COST_MULTIPLIER=0,MAX_SPELL_SCHOOL=7};
#define LOG_DEBUG(...)
template<class T,class U>auto CalculatePct(T value,U pct){return value*pct/100;}
template<class T,class U>void AddPct(T& value,U pct){value+=value*pct/100;}
struct WorldPacket{WorldPacket(int,int){}template<class T>WorldPacket&operator<<(T){return *this;}};
struct Spell;struct DynamicObject{int delay=0;void Delay(int n){delay+=n;}};
struct Unit{int reduce=0,mod=0,delayed=0,delayCalls=0;bool player=true;std::array<float,7>cost{};DynamicObject dynamic;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}void ApplySpellMod(unsigned,unsigned,int& n,Spell*){n+=mod;}int GetTotalAuraModifier(unsigned){return reduce;}int GetPackGUID(){return 7;}unsigned GetGUID(){return 7;}void SendMessageToSet(WorldPacket*,bool){}void DelayOwnedAuras(unsigned,unsigned,int n){delayed+=n;++delayCalls;}DynamicObject*GetDynObject(unsigned){return &dynamic;}void ApplyModSignedFloatValue(unsigned i,float n,bool apply){cost.at(i)+=apply?n:-n;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p;}}
namespace ObjectAccessor{Unit*GetUnit(Unit&,unsigned){return nullptr;}}
struct Info{unsigned Id=172,attrs=0;bool HasAttribute(unsigned mask)const{return attrs&mask;}int GetDuration()const{return 4000;}};
struct TargetInfo{unsigned targetGUID=7,missCondition=0;};
struct Spell{Unit*m_caster=nullptr;Info*m_spellInfo=nullptr;unsigned m_originalCasterGUID=7;int m_timer=1000,m_casttime=3000,m_channeledDuration=4000,state=1,channelUpdate=-1;uint8 m_delayAtDamageCount=0;std::list<TargetInfo>m_UniqueTargetInfo{{7,0},{8,1}};int getState(){return state;}void SendChannelUpdate(int n){channelUpdate=n;}@LIMIT@ void Delayed();void DelayedChannel();};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect{unsigned id=15260;int amount=-2;unsigned GetId()const{return id;}int GetAmount()const{return amount;}unsigned GetMiscValue()const{return 126;}void HandleModPowerCostPCT(AuraApplication const*,uint8,bool)const;};
@DELAY@
@CHANNEL@
@COST@
void Check(int reduce){Unit player;player.reduce=reduce;Info info;Spell cast;cast.m_caster=&player;cast.m_spellInfo=&info;int delta=500-(500*reduce/100);cast.Delayed();assert(cast.m_timer==1000+delta);cast.Delayed();assert(cast.m_timer==1000+2*delta);cast.Delayed();assert(cast.m_timer==1000+2*delta);
 Spell channel;channel.m_caster=&player;channel.m_spellInfo=&info;channel.m_timer=4000;int loss=1000-(1000*reduce/100);channel.DelayedChannel();assert(channel.m_timer==4000-loss);assert(player.delayed==loss&&player.delayCalls==int(reduce<100));assert(player.dynamic.delay==loss);channel.DelayedChannel();assert(channel.m_timer==4000-2*loss);channel.DelayedChannel();assert(channel.m_timer==4000-2*loss);
 Spell clamp;clamp.m_caster=&player;clamp.m_spellInfo=&info;clamp.m_timer=2999;clamp.Delayed();assert(clamp.m_timer==(reduce==100?2999:3000));clamp.m_timer=1;clamp.m_delayAtDamageCount=0;clamp.DelayedChannel();assert(clamp.m_timer==(reduce==100?1:0));
 info.attrs=SPELL_ATTR6_NO_PUSHBACK;Spell immune;immune.m_caster=&player;immune.m_spellInfo=&info;immune.Delayed();assert(immune.m_timer==1000);immune.DelayedChannel();assert(immune.m_timer==1000);info.attrs=0;immune.m_delayAtDamageCount=0;immune.state=0;immune.DelayedChannel();assert(immune.m_timer==1000);immune.m_caster=nullptr;immune.Delayed();immune.DelayedChannel();assert(immune.m_timer==1000);
 player.reduce=132;Spell capped;capped.m_caster=&player;capped.m_spellInfo=&info;capped.Delayed();assert(capped.m_timer==1000);}
void Cost(unsigned id,int amount){Unit player;AuraApplication app{&player};AuraEffect effect{id,amount};effect.HandleModPowerCostPCT(&app,0,true);for (float n:player.cost)assert(n==0);effect.HandleModPowerCostPCT(&app,1,true);assert(player.cost[0]==0);for (unsigned i=1;i<7;++i)assert(player.cost[i]==amount/100.f);effect.HandleModPowerCostPCT(&app,1,false);for (float n:player.cost)assert(n==0);}
int main(){@CASES@}

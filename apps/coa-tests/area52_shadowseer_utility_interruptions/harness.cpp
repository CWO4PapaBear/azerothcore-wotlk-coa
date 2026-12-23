#include <algorithm>
#include <cassert>
#include <cstdint>
#include <list>
using uint32=std::uint32_t;
@CONSTANTS@
enum{CURRENT_CHANNELED_SPELL=0,SPELL_STATE_CASTING=2};
struct SpellInfo{unsigned Id=0,AuraInterruptFlags=0,ChannelInterruptFlags=0,attrs=0;bool HasAttribute(unsigned attr)const{return attrs&attr;}};
struct Unit;
struct Aura{SpellInfo info;unsigned GetId()const{return info.Id;}SpellInfo const*GetSpellInfo()const{return &info;}SpellInfo const*GetTriggeredByAuraSpellInfo()const{return nullptr;}Unit*GetCaster()const{return nullptr;}};
struct AuraApplication{Aura*aura;Aura*GetBase()const{return aura;}};
struct Spell{SpellInfo const*m_spellInfo;unsigned state=2;SpellInfo const*GetSpellInfo()const{return m_spellInfo;}unsigned getState()const{return state;}};
struct Unit{using AuraApplicationList=std::list<AuraApplication*>;AuraApplicationList m_interruptableAuras;unsigned m_interruptMask=0xffffffff,m_removedAurasCount=0,interrupted=0,updates=0;Spell*m_currentSpells[1]={nullptr};bool grace=false,mobile=false,allowed=false;
 Unit*ToPlayer(){return this;}bool HasManastormMovementGrace()const{return grace;}bool CanCastSpellWhileMoving(SpellInfo const*)const{return mobile;}bool CanCastDuringChannel(SpellInfo const*)const{return allowed;}void RemoveAura(Aura*aura){m_interruptableAuras.remove_if([aura](auto*app){return app->aura==aura;});++m_removedAurasCount;}void InterruptNonMeleeSpells(bool,unsigned){++interrupted;m_currentSpells[0]=nullptr;}void UpdateInterruptMask(){++updates;}
 void RemoveAurasWithInterruptFlags(uint32,uint32,bool=false,SpellInfo const* = nullptr);
};
namespace AscensionFreePick{bool Applies(Unit*){return false;}}
namespace Area52WyvernSleep{bool PreservesSleep(bool,unsigned,unsigned,unsigned){return false;}}
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id;}}manager,*sSpellMgr=&manager;
@FUNCTION@
void Buff(unsigned id,unsigned flags){for(unsigned flag:{AURA_INTERRUPT_FLAG_TAKE_DAMAGE,AURA_INTERRUPT_FLAG_MOVE,AURA_INTERRUPT_FLAG_TURNING}){Unit p;Aura aura{{id,flags,0,0}};AuraApplication app{&aura};p.m_interruptableAuras={&app};p.RemoveAurasWithInterruptFlags(flag,0);assert(p.m_interruptableAuras.empty()==bool(flag&flags));assert(p.m_removedAurasCount==unsigned(bool(flag&flags)));}Unit p;Aura aura{{id,flags,0,0}};AuraApplication app{&aura};p.m_interruptableAuras={&app};p.RemoveAurasWithInterruptFlags(0xffffffff,id);assert(p.m_interruptableAuras.size()==1);}
void Channel(unsigned id,unsigned flags){SpellInfo info{id,0,flags,0};
 for(unsigned flag:{AURA_INTERRUPT_FLAG_TAKE_DAMAGE,AURA_INTERRUPT_FLAG_MOVE,AURA_INTERRUPT_FLAG_TURNING})for(bool grace:{false,true}){Unit p;p.grace=grace;Spell channel{&info};p.m_currentSpells[0]=&channel;p.RemoveAurasWithInterruptFlags(flag,0);unsigned effective=grace?flag&~(AURA_INTERRUPT_FLAG_MOVE|AURA_INTERRUPT_FLAG_TURNING):flag;assert(p.interrupted==unsigned(bool(flags&effective)));}
 Unit p;Spell channel{&info};p.m_currentSpells[0]=&channel;p.RemoveAurasWithInterruptFlags(0xffffffff,id);assert(!p.interrupted);p.m_interruptMask=0;p.RemoveAurasWithInterruptFlags(0xffffffff,0);assert(!p.interrupted);p.m_interruptMask=0xffffffff;p.allowed=true;p.RemoveAurasWithInterruptFlags(0xffffffff,0,false,&info);assert(!p.interrupted);p.allowed=false;channel.state=0;p.RemoveAurasWithInterruptFlags(0xffffffff,0);assert(!p.interrupted);channel.state=2;
 info.attrs=SPELL_ATTR2_DO_NOT_RESET_COMBAT_TIMERS;p.RemoveAurasWithInterruptFlags(0xffffffff,0,true);assert(!p.interrupted);
 Unit moving;moving.mobile=true;Spell active{&info};moving.m_currentSpells[0]=&active;Aura buff{{999,AURA_INTERRUPT_FLAG_MOVE,0,0}};AuraApplication app{&buff};moving.m_interruptableAuras={&app};moving.RemoveAurasWithInterruptFlags(AURA_INTERRUPT_FLAG_MOVE,0);assert(!moving.interrupted&&moving.m_interruptableAuras.empty());
}
int main(){@CASES@ Unit p;p.RemoveAurasWithInterruptFlags(AURA_INTERRUPT_FLAG_MOVE,0);assert(!p.interrupted&&p.updates==1);}

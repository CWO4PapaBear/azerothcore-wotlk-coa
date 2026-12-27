#include <cassert>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <list>
#include <map>
using uint32=std::uint32_t;using int32=std::int32_t;using SpellEffIndex=int;
constexpr int AURA_INTERRUPT_FLAG_TAKE_DAMAGE=2,AURA_INTERRUPT_FLAG_MOVE=8,AURA_INTERRUPT_FLAG_TURNING=16,CURRENT_CHANNELED_SPELL=0,SPELL_STATE_CASTING=1,SPELL_ATTR2_DO_NOT_RESET_COMBAT_TIMERS=1,SPELL_EFFECT_HANDLE_HIT_TARGET=1;
struct Unit;struct Player;struct ThreatReference;
struct SpellInfo{uint32 Id=0,AuraInterruptFlags=0,ChannelInterruptFlags=0;bool HasAttribute(int)const{return false;}};
struct ThreatManager{std::map<uint32,ThreatReference*>_myThreatListEntries;bool _needClientUpdate=false;void ScaleThreat(Unit*,float);@PCT@};
struct ThreatReference{ThreatManager& _mgr;float _baseAmount=100;int down=0,up=0;void HeapNotifyIncreased(){++up;}void HeapNotifyDecreased(){++down;}void ScaleThreat(float);};
struct Aura{SpellInfo info;bool removed=false;uint32 GetId(){return info.Id;}SpellInfo const* GetSpellInfo(){return &info;}Unit* GetCaster(){return nullptr;}SpellInfo const* GetTriggeredByAuraSpellInfo(){return nullptr;}};
struct AuraApplication{Aura* aura;Aura* GetBase(){return aura;}};
struct Spell{int effectHandleMode=1,damage=-10;Unit* unitTarget=nullptr;Unit* m_caster=nullptr;SpellInfo* m_spellInfo=nullptr;SpellInfo const* GetSpellInfo(){return m_spellInfo;}int getState(){return 1;}void EffectModifyThreatPercent(SpellEffIndex);};
struct Unit{using AuraApplicationList=std::list<AuraApplication*>;AuraApplicationList m_interruptableAuras;uint32 m_interruptMask=0,m_removedAurasCount=0,guid=1;Spell* m_currentSpells[1]{};ThreatManager threat;uint32 GetGUID(){return guid;}Player* ToPlayer(){return nullptr;}ThreatManager& GetThreatMgr(){return threat;}bool HasManastormMovementGrace(){return false;}bool CanCastSpellWhileMoving(SpellInfo const*){return false;}bool CanCastDuringChannel(SpellInfo const*){return false;}void InterruptNonMeleeSpells(bool,uint32){}void UpdateInterruptMask(){m_interruptMask=0;for(auto* a:m_interruptableAuras)m_interruptMask|=a->aura->info.AuraInterruptFlags;}void RemoveAura(Aura* aura){aura->removed=true;++m_removedAurasCount;m_interruptableAuras.remove_if([&](auto* a){return a->aura==aura;});}void RemoveAurasWithInterruptFlags(uint32,uint32=0,bool=false,SpellInfo const* =nullptr);};
namespace AscensionFreePick{bool Applies(Player*){return false;}}
namespace Area52WyvernSleep{bool PreservesSleep(bool,uint32,uint32,uint32){return false;}}
struct Manager{uint32 GetFirstSpellInChain(uint32 id){return id;}}manager;Manager* sSpellMgr=&manager;
@INTERRUPT@
@THREAT@
@REF@
@EFFECT@
int main(){Unit player,enemy,other;other.guid=2;ThreatReference own{enemy.threat},foreign{enemy.threat};enemy.threat._myThreatListEntries={{1,&own},{2,&foreign}};Spell fade;fade.unitTarget=&enemy;fade.m_caster=&player;for(int tick=0;tick<3;++tick)fade.EffectModifyThreatPercent(0);assert(std::fabs(own._baseAmount-72.9f)<.001f&&foreign._baseAmount==100&&own.down==3&&enemy.threat._needClientUpdate);fade.effectHandleMode=0;fade.EffectModifyThreatPercent(0);assert(own.down==3);fade.effectHandleMode=1;fade.unitTarget=nullptr;fade.EffectModifyThreatPercent(0);assert(own.down==3);
 for(auto [id,mask]:{std::pair<uint32,uint32>{32612,15367},@PET_MASKS@,{66,656384},{118,524290},{12824,524290},{12825,524290},{12826,524290},{1706,655363}}){for(uint32 flag:{1u,2u,4u,8u,16u,1024u,2048u,4096u,8192u,131072u,524288u}){Unit target;Aura aura{{id,mask,0}};AuraApplication app{&aura};target.m_interruptableAuras.push_back(&app);target.UpdateInterruptMask();target.RemoveAurasWithInterruptFlags(flag);assert(aura.removed==bool(mask&flag));}
  Unit target;Aura aura{{id,mask,0}};AuraApplication app{&aura};target.m_interruptableAuras.push_back(&app);target.UpdateInterruptMask();target.RemoveAurasWithInterruptFlags(mask,id);assert(!aura.removed);
 }
}

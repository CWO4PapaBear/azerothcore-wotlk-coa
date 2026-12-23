#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;using int32=std::int32_t;using int64=std::int64_t;
@POWERS@
constexpr unsigned EFFECT_0=0,SPELL_AURA_OBS_MOD_POWER=21;
#define LOG_DEBUG(...) ((void)0)
struct AuraEffect;struct Unit;using Player=Unit;
struct SpellInfo{unsigned Id=60069;struct Effect{int MiscValue=127;unsigned aura=21;bool IsAura(unsigned type)const{return aura==type;}};std::array<Effect,3>Effects;};
namespace Area52Shadowseer{bool MetadataEnabled=true;void Apply(SpellInfo*info){(void)info;
@GUARD@
@METADATA@
}}
struct SpellPeriodicAuraLogInfo{SpellPeriodicAuraLogInfo(AuraEffect const*,unsigned,int,int,int,float,bool){}};
struct Unit{std::array<unsigned,7>maxima{5000,1000,100,100,100,100,100},powers{};unsigned current=0,logs=0,immuneTicks=0,threats=0;float threat=0;bool alive=true,immune=false,player=true,threatfree=false;Unit*ToPlayer(){return player?this:nullptr;}bool IsAlive()const{return alive;}Powers getPowerType()const{return Powers(current);}unsigned GetMaxPower(Powers power)const{return maxima.at(unsigned(power));}unsigned GetPower(Powers power)const{return powers.at(unsigned(power));}bool IsImmunedToAuraPeriodicTick(Unit*,SpellInfo const*)const{return immune;}void SendPeriodicAuraLog(SpellPeriodicAuraLogInfo*){++logs;}int ModifyPower(Powers power,int amount){int64 before=powers.at(unsigned(power));int64 after=std::clamp(before+amount,int64(0),int64(maxima.at(unsigned(power))));powers.at(unsigned(power))=unsigned(after);return int(after-before);}bool GainsManaWithoutThreat()const{return threatfree;}Unit&GetThreatMgr(){return *this;}void ForwardThreatForAssistingMe(Unit*,float amount,SpellInfo const*,bool){++threats;threat+=amount;}};
struct Scripts{bool regenerate=true;bool OnPlayerCanRegenerate(Player*,int){return regenerate;}}scripts,*sScriptMgr=&scripts;
struct Aura{bool permanent=false;bool IsPermanent()const{return permanent;}};
struct AuraEffect{SpellInfo info;int m_amount=4;Aura base;int GetMiscValue()const{return info.Effects[0].MiscValue;}unsigned GetId()const{return info.Id;}SpellInfo const*GetSpellInfo()const{return &info;}Aura const*GetBase()const{return &base;}void SendTickImmune(Unit*target,Unit*)const{++target->immuneTicks;}void HandleObsModPowerAuraTick(Unit*,Unit*)const;};
@NATIVE@
int main(){Unit caster;for(bool area:{false,true})for(unsigned current:{0u,1u,3u})for(unsigned maximum:{0u,1u,499u,500u,1000u,10000u}){Area52Shadowseer::MetadataEnabled=area;AuraEffect effect;Area52Shadowseer::Apply(&effect.info);Unit target;target.current=current;target.maxima[0]=maximum;effect.HandleObsModPowerAuraTick(&target,&caster);unsigned power=area?0:current;unsigned expected=target.maxima[power]*4/100;assert(target.powers[power]==expected);for(unsigned other=0;other<7;++other)if(other!=power)assert(!target.powers[other]);assert(target.threat==expected*.5f);}
Area52Shadowseer::MetadataEnabled=true;AuraEffect effect;Area52Shadowseer::Apply(&effect.info);assert(effect.GetMiscValue()==0);Unit target;for(unsigned tick=0;tick<5;++tick)effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.powers[0]==1000&&target.logs==5);for(unsigned mode=0;mode<4;++mode){target={};target.alive=mode!=0;target.maxima[0]=mode==1?0:5000;target.immune=mode==2;scripts.regenerate=mode!=3;effect.HandleObsModPowerAuraTick(&target,&caster);assert(!target.powers[0]&&!target.logs&&target.immuneTicks==unsigned(mode==2));}scripts.regenerate=true;target={};target.powers[0]=4999;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.powers[0]==5000&&target.threat==.5f);effect.base.permanent=true;target={};target.powers[0]=5000;effect.HandleObsModPowerAuraTick(&target,&caster);assert(!target.logs);effect.base.permanent=false;target={};effect.HandleObsModPowerAuraTick(&target,nullptr);assert(target.powers[0]==200&&!target.threats);target={};target.threatfree=true;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.powers[0]==200&&!target.threats);target={};effect.m_amount=-4;effect.HandleObsModPowerAuraTick(&target,&caster);assert(!target.powers[0]);SpellInfo unrelated;unrelated.Id=1;Area52Shadowseer::Apply(&unrelated);assert(unrelated.Effects[0].MiscValue==127);effect.info.Effects[0].aura=0;effect.info.Effects[0].MiscValue=127;Area52Shadowseer::Apply(&effect.info);assert(effect.info.Effects[0].MiscValue==127);}

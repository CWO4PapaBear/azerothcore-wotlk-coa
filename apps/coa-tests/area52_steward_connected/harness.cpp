#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <set>
#include <string>
using uint32=std::uint32_t;
constexpr int EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG=1,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_NEG=2,PROC_SPELL_TYPE_DAMAGE=1,PROC_SPELL_TYPE_NO_DMG_HEAL=2,PROC_SPELL_PHASE_HIT=1,PROC_HIT_NORMAL=1,PROC_HIT_CRITICAL=2,PROC_ATTR_TRIGGERED_CAN_PROC=1,PROC_FLAG_TAKEN_DAMAGE=4;
bool enabled=false;
namespace AscensionFreePick{bool Enabled(){return enabled;}}
struct SpellInfo{uint32 MaxCharges=2,ChargeRecoveryTime=6000;struct Effect{uint32 Amplitude=1000;}Effects[3];};
struct SpellBonusEntry{float direct_damage=.1072f,ap_bonus=.048f;};
struct SpellProcEntry{uint32 ProcFlags=0,SpellTypeMask=0,SpellPhaseMask=0,HitMask=0,AttributesMask=0,DisableEffectsMask=0;float Chance=0;};
struct SpellMgr{std::map<uint32,SpellInfo> infos;bool hasBonus=true;SpellBonusEntry bonus;SpellInfo const* GetSpellInfo(uint32 id)const{auto i=infos.find(id);return i==infos.end()?nullptr:&i->second;}SpellBonusEntry const* GetSpellBonusData(uint32)const{return hasBonus?&bonus:nullptr;}SpellProcEntry const* GetSpellProcEntry(uint32 spellId,[[maybe_unused]] bool allowPlayerScopedOverrides=true)const{@PROC@
 return nullptr;}}manager;SpellMgr* sSpellMgr=&manager;
struct SpellScriptLoader{};std::set<uint32> registered;
template<class T>struct ScriptRegistry{static bool GetScriptById(uint32 id){return registered.count(id);}};
struct ObjectMgr{std::map<std::string,uint32> names;std::multimap<uint32,uint32> bindings;uint32 GetScriptId(char const* n){auto i=names.find(n);return i==names.end()?0:i->second;}auto GetSpellScriptsBounds(uint32 id){return bindings.equal_range(id);}}objects;ObjectMgr* sObjectMgr=&objects;
std::map<uint32,uint32> Connected;
void refresh(){Connected.clear();for(uint32 spell:{986162u,81389u,944401u}){@GATE@}}
void setup(){manager.infos.clear();objects.names.clear();objects.bindings.clear();registered.clear();manager.hasBonus=true;manager.bonus={};for(uint32 id:{986160u,986161u,986162u,986163u,986164u,986165u,986166u,986167u,986168u,986169u,986170u,986172u,986173u,59891u,52800u,8921u,139u,5143u,81389u,81390u,944401u,944402u,944403u})manager.infos.emplace(id,SpellInfo{});
 for(auto const& [id,name]:std::initializer_list<std::pair<uint32,char const*>>{{986163,"spell_area52_steward_parent"},{986163,"spell_area52_steward_align_marker"},{986164,"spell_area52_steward_parent"},{986165,"spell_area52_steward_parent"},{986169,"spell_area52_steward_energy"},{986164,"aura_area52_steward_timebind"},{986161,"aura_area52_steward_timebound"},{986168,"spell_area52_steward_synchronize"},{81389,"aura_area52_arcane_motes"},{944401,"aura_area52_impeccable_timing"}}){uint32 script=objects.GetScriptId(name);if(!script){script=objects.names.size()+1;objects.names.emplace(name,script);}objects.bindings.emplace(id,script);registered.insert(script);}}
int main(){setup();enabled=false;refresh();assert(!Connected.count(986162)&&!Connected.count(81389));enabled=true;refresh();assert(Connected.size()==3);refresh();assert(Connected.size()==3);
 auto bindings=objects.bindings;for(auto const& binding:bindings){setup();auto [a,b]=objects.bindings.equal_range(binding.first);auto i=std::find_if(a,b,[&](auto const& row){return row==binding;});assert(i!=b);objects.bindings.erase(i);refresh();uint32 affected=binding.first==81389?81389:binding.first==944401?944401:986162;assert(!Connected.count(affected));}
 setup();auto scripts=registered;for(uint32 script:scripts){setup();registered.erase(script);refresh();assert(Connected.size()<3);}
 setup();auto infos=manager.infos;for(auto const& [id,info]:infos){(void)info;if(id==944401)continue;setup();manager.infos.erase(id);refresh();uint32 affected=id==81389||id==81390?81389:id==944402||id==944403?944401:986162;assert(!Connected.count(affected));}
 setup();manager.hasBonus=false;refresh();assert(!Connected.count(986162));setup();manager.bonus.direct_damage=0;refresh();assert(!Connected.count(986162));setup();manager.bonus.ap_bonus=0;refresh();assert(!Connected.count(986162));
 for(int field=0;field<3;++field){setup();auto& s=manager.infos.at(986165);if(field==0)s.MaxCharges=1;if(field==1)s.ChargeRecoveryTime=0;if(field==2)s.Effects[0].Amplitude=800;refresh();assert(!Connected.count(986162));}
 enabled=false;assert(!manager.GetSpellProcEntry(986164));enabled=true;auto proc=manager.GetSpellProcEntry(986164);assert(proc&&proc->ProcFlags==PROC_FLAG_TAKEN_DAMAGE);assert(manager.GetSpellProcEntry(81389)->DisableEffectsMask==5);
}

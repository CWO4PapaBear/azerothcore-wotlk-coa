#include "Area52WorldforgedCatalog.h"
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <type_traits>
using uint32=std::uint32_t;
@CONSTANTS@
struct flag96{unsigned a=0,b=0,c=0;flag96()=default;flag96(unsigned x,unsigned y,unsigned z):a(x),b(y),c(z){}bool operator==(flag96 const&)const=default;};
struct SpellInfo{unsigned Id=0,ProcFlags=0;std::uint64_t AttributesEx4=0,AttributesCu=0;struct Effect{unsigned Effect=0,ApplyAuraName=0,MiscValue=0,TriggerSpell=0;flag96 SpellClassMask;};std::array<Effect,3>Effects;};
enum{EFFECT_0=0,EFFECT_1=1,EFFECT_2=2};
constexpr std::array<unsigned,11>WorldforgedBuffs={781000,781300,781600,781900,782200,782201,782500,782501,782800,783100,783101};
bool Enabled=false;
struct Config{bool enabled=true;std::string cls="hero",realm="live";template<class T>T GetOption(std::string const& key,T fallback){if constexpr(std::is_same_v<T,bool>){return key=="CoA.Enable"?enabled:fallback;}else{return key=="CoA.ClassModel"?cls:key=="CoA.RealmType"?realm:fallback;}}}config,*sConfigMgr=&config;
struct WorldScript{explicit WorldScript(char const*){}virtual void OnAfterConfigLoad(bool){}};
@WORLD@
@CONFIGURE@
@NEUTRAL@
struct GlobalScript{virtual void OnLoadSpellCustomAttr(SpellInfo*){}};
struct MetadataHook:GlobalScript{@HOOK@};
int main(){std::map<unsigned,SpellInfo>original;@SETUP@ EpicWorld world;MetadataHook hook;auto raw=original.at(781504);hook.OnLoadSpellCustomAttr(&raw);assert(raw.Effects[0].ApplyAuraName==107);world.OnAfterConfigLoad(false);assert(Enabled);for (unsigned invalid=0;invalid<3;++invalid){config.enabled=invalid!=0;config.cls=invalid==1?"coa":"hero";config.realm=invalid==2?"other":"live";world.OnAfterConfigLoad(true);assert(!Enabled);auto value=original.at(781504);hook.OnLoadSpellCustomAttr(&value);assert(value.Effects[0].ApplyAuraName==107);}config.enabled=true;config.cls="hero";config.realm="live";world.OnAfterConfigLoad(true);assert(Enabled);
 for (auto[id,value]:original){hook.OnLoadSpellCustomAttr(&value);if (id==781504){assert(value.ProcFlags==0);for (auto const&effect:value.Effects)if (effect.Effect==6)assert(effect.ApplyAuraName==4&&effect.SpellClassMask==flag96(0,0,0)&&!effect.TriggerSpell);}if (id==781300){assert(value.Effects[0].ApplyAuraName==345&&!value.Effects[1].Effect&&!value.Effects[2].Effect);}if (id==781300||id==780999){assert(value.AttributesEx4&SPELL_ATTR4_AURA_EXPIRES_OFFLINE);assert(value.AttributesCu&SPELL_ATTR0_CU_FORCE_AURA_SAVING);}for (unsigned i=0;i<3;++i){auto const&e=value.Effects[i];std::cout<<id<<' '<<i<<' '<<e.Effect<<' '<<e.ApplyAuraName<<' '<<e.MiscValue<<' '<<e.TriggerSpell<<' '<<e.SpellClassMask.a<<' '<<e.SpellClassMask.b<<' '<<e.SpellClassMask.c<<'\n';}}
}

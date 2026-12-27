#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <string_view>
#include <vector>
using uint32=unsigned;using uint64=std::uint64_t;using SpellCastResult=int;
constexpr int SPELL_CAST_OK=0,SPELL_FAILED_NOT_SHAPESHIFT=1,SPELL_FAILED_ONLY_SHAPESHIFT=2,LOCALE_enUS=0,SPELL_AURA_PERIODIC_HEAL=8,SPELL_AURA_MOD_SHAPESHIFT=36;
@CONSTANTS@
#define LOG_ERROR(...)
struct flag96{unsigned a=0,b=0,c=0;explicit operator bool()const{return a||b||c;}flag96 operator&(flag96 const&o)const{return {a&o.a,b&o.b,c&o.c};}};
struct EffectData{unsigned Effect=0;};
struct SpellShapeshiftFormEntry{unsigned flags1;};
struct Store{std::map<unsigned,SpellShapeshiftFormEntry> entries={@SHAPES@};auto LookupEntry(unsigned id){return entries.contains(id)?&entries.at(id):nullptr;}}sSpellShapeshiftFormStore;
unsigned GetTalentSpellCost(unsigned){return 0;}
struct SpellInfo{unsigned Id=0,Attributes=0,AttributesEx2=0,SpellFamilyName=0;uint64 Stances=0,StancesNot=0;flag96 SpellFamilyFlags;char const*SpellName[1]{""};std::array<EffectData,3>Effects{};bool HasEffect(unsigned)const{return false;}bool HasAura(int)const{return false;}bool IsPassive()const{return Attributes&64;}bool HasAttribute(SpellAttr0 f)const{return Attributes&f;}bool HasAttribute(SpellAttr2 f)const{return AttributesEx2&f;}SpellCastResult CheckShapeshift(unsigned)const;bool IsAffected(unsigned,flag96 const&)const;};
struct Unit{unsigned id=7;unsigned GetGUID()const{return id;}};
struct Aura{SpellInfo const*m_spellInfo;unsigned caster=7;unsigned GetCasterGUID()const{return caster;}bool IsRemovedOnShapeLost(Unit*)const;};
@CHECK@
@AFFECTED@
@REMOVAL@
int main(){std::set<unsigned> shamanIds={@SHAMAN_IDS@};std::vector<std::array<unsigned,16>> rows={@ROWS@};std::map<unsigned,SpellInfo> current,original;std::map<unsigned,flag96> masks;for(auto const&r:rows){SpellInfo v;v.Id=r[0];v.Attributes=r[1];v.AttributesEx2=r[2];v.Stances=r[3];v.StancesNot=r[4];v.SpellFamilyName=r[5];v.SpellFamilyFlags={r[6],r[7],r[8]};current[v.Id]=v;masks[v.Id]={r[9],r[10],r[11]};v.Attributes=r[12];v.AttributesEx2=r[13];v.Stances=r[14];v.StancesNot=r[15];original[v.Id]=v;}
for(unsigned id:{2983u,8696u,11305u,86358u,86380u}){for(unsigned form:{0u,1u,5u,8u})assert(current[id].CheckShapeshift(form)==SPELL_CAST_OK);for(unsigned form:{2u,3u,4u,16u,17u,18u,19u,27u,29u,31u})if(sSpellShapeshiftFormStore.LookupEntry(form))assert((current[id].CheckShapeshift(form)==SPELL_CAST_OK)==(original[id].CheckShapeshift(form)==SPELL_CAST_OK));}
for(unsigned id:{2983u,8696u,11305u,86380u})for(unsigned form:{1u,5u,8u})assert(original[id].CheckShapeshift(form)!=SPELL_CAST_OK);
for(unsigned helper:{987620u,987621u}){auto&h=current[helper];for(unsigned form:{0u,1u,2u,3u,4u})assert(h.CheckShapeshift(form)!=SPELL_CAST_OK);for(unsigned form:{5u,8u})assert(h.CheckShapeshift(form)==SPELL_CAST_OK);Unit owner;Aura aura{&h};assert(aura.IsRemovedOnShapeLost(&owner));for(auto const&[id,spell]:current){bool affected=spell.IsAffected(h.SpellFamilyName,masks[helper]);assert(affected==((helper==987620&&shamanIds.contains(id))||(helper==987621&&id==46968)));}}
for(unsigned id:{2983u,8696u,11305u,86358u,86380u}){Unit owner;Aura aura{&current[id]};assert(!aura.IsRemovedOnShapeLost(&owner));}
}

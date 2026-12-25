
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <map>
#include <optional>
#include <unordered_map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using int64=std::int64_t;
enum{EFFECT_0=0,EFFECT_1=1,SPELL_AURA_ADD_PCT_MODIFIER=108,SPELLMOD_DOT=22,SPELLMOD_DAMAGE=0,SPELLMOD_DURATION=1,SPELLMOD_EFFECT1=3,SPELLMOD_CRITICAL_CHANCE=7,SPELLMOD_ALL_EFFECTS=8,SPELLMOD_CASTING_TIME=10,SPELLMOD_EFFECT2=12,SPELLMOD_COST=14,SPELLMOD_JUMP_TARGETS=17,SPELLMOD_COOLDOWN=11,SPELLMOD_BONUS_MULTIPLIER=24,SPELLMOD_FLAT=107,SPELLMOD_PCT=108,SPELL_SCHOOL_MASK_HOLY=2,SPELL_AURA_PERIODIC_TRIGGER_SPELL=23,SPELL_ATTR3_IGNORE_CASTER_MODIFIERS=0x20000000};
struct flag96 {uint32 a=0,b=0,c=0;flag96()=default;flag96(uint32 x,uint32 y,uint32 z):a(x),b(y),c(z){}bool operator==(flag96 const&)const=default;explicit operator bool()const{return a||b||c;}uint32& operator[](unsigned i){return i==0?a:i==1?b:c;}flag96 operator&(flag96 const&o)const{return {a&o.a,b&o.b,c&o.c};}};
struct Unit {bool area=true;Unit const*ToPlayer()const{return this;}bool HasAura(unsigned)const{return false;}};
struct Aura {Unit const*unit=nullptr;Unit const*GetUnitOwner()const{return unit;}};
struct SpellModifier {unsigned spellId=0,op=0,targetSpellId=0,type=108;int value=0;flag96 mask;Aura* ownerAura=nullptr;};
struct SpellInfo {unsigned Id=0,SpellFamilyName=0,AttributesEx3=0,SchoolMask=0;flag96 SpellFamilyFlags;struct Effect{unsigned Effect=0,ApplyAuraName=0,TriggerSpell=0;flag96 SpellClassMask;int MiscValue=0;bool IsAura(unsigned type)const{return Effect==6&&ApplyAuraName==type;}};std::array<Effect,3>Effects;struct TimeEntry{int CastTime=0;}*CastTimeEntry=nullptr;auto const&GetEffects()const{return Effects;}bool IsChanneled()const{return false;}bool IsAffected(uint32,flag96 const&)const;bool IsAffectedBySpellMods()const;bool IsAffectedBySpellMod(SpellModifier const*)const;};
using SpellEffectInfo=SpellInfo::Effect;struct Manager {std::map<unsigned,SpellInfo>rows;std::map<unsigned,unsigned>roots;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}unsigned GetFirstSpellInChain(unsigned id){return roots.contains(id)?roots[id]:id;}}manager,*sSpellMgr=&manager;
struct Scripts {bool OnIsAffectedBySpellModCheck(SpellInfo const*,SpellInfo const*,SpellModifier const*){return true;}void OnSpellModFamilyMask(SpellInfo const*,SpellInfo const*,SpellModifier const*,bool&){}}scripts,*sScriptMgr=&scripts;
struct SpellAffectEntry {unsigned ModifierSpellID,AffectedSpellID;};std::vector<SpellAffectEntry>affects;std::vector<SpellAffectEntry const*>sSpellAffectStore;
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}bool Applies(Unit const* p){return p&&p->area;}}
namespace Area52Bulwark{inline constexpr std::array<unsigned,0>TankStances{};}
namespace AscensionReach{bool IsReachModifier(SpellModifier const*){return false;}inline constexpr std::array<unsigned,0>CastTimeSpells{};}
namespace Area52Holy{bool HealingSpell(SpellInfo const*){return false;}bool DamagingSpell(SpellInfo const*){return false;}}
namespace Area52CrusaderAbility{bool IsHaloDistanceTarget(unsigned){return false;}}
bool DealsDamage(SpellInfo const*);
std::optional<bool>AscensionMageTalentTarget(unsigned,unsigned){return {};}
@CONSTANTS@
@DAMAGEFUNCTION@
@FUNCTIONS@
int main(){@SETUP@ for(auto const&row:affects)sSpellAffectStore.push_back(&row);@CASES@}
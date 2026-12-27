from pathlib import Path
import re,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
records=json.loads((here/'rend-capstone-records.json').read_text());assert len(records)==20 and all(v['fields'][208:212]==[4,32,0,0] and v['fields'][72]==0 for v in records.values())
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
w=(root/'src/server/scripts/Spells/spell_warrior.cpp').read_text();m=(root/'src/server/coa/Area52CarnageAbilities.inc').read_text();sp=(root/'src/server/game/Spells/Spell.cpp').read_text();sc=(root/'src/server/game/Spells/SpellScript.cpp').read_text();sh=(root/'src/server/game/Spells/SpellScript.h').read_text();p=(root/'src/server/game/Entities/Player/Player.cpp').read_text();ef=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
declaration=block(m,'class Area52CarnageAbilityMetadata')
assert 'final : public GlobalScript' in declaration and ': GlobalScript("Area52CarnageAbilityMetadata", {GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR})' in declaration
native_header=(root/'src/server/game/Scripting/ScriptDefines/GlobalScript.h').read_text();native_dispatch=(root/'src/server/game/Scripting/ScriptDefines/GlobalScript.cpp').read_text()
assert 'virtual void OnLoadSpellCustomAttr(SpellInfo*' in native_header
assert 'CALL_ENABLED_HOOKS(GlobalScript, GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR, script->OnLoadSpellCustomAttr(spell))' in native_dispatch
registration=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text();assert '#include "Area52CarnageAbilities.inc"' in registration and 'new Area52CarnageAbilityMetadata();' in block(registration,'void AddSC_AscensionSummonedEffects()')
loader=(root/'src/server/coa/CoAScriptLoader.cpp').read_text();assert loader.count('AddSC_AscensionSummonedEffects();')==2 and '\n    AddSC_AscensionSummonedEffects();' in loader
assert 'sScriptMgr->OnLoadSpellCustomAttr(spellInfo)' in (root/'src/server/game/Spells/SpellMgr.cpp').read_text()
cap=block(w,'class spell_warr_rend_capstone');assert 'OnEffectLaunchTarget' in cap and 'OnEffectHitTarget' not in cap
assert 'RegisterSpellAndAuraScriptPairWithArgs(spell_warr_rend_capstone, spell_warr_rend, "spell_warr_rend")' in w
weapon=block(ef,'void Spell::EffectWeaponDmg(');family=block(weapon,'switch (m_spellInfo->SpellFamilyName)');warrior=block(family,'case SPELLFAMILY_WARRIOR:');weapon=weapon.replace(family,'switch(m_spellInfo->SpellFamilyName){'+warrior+'}')
handle=block(sp,'void Spell::HandleEffects(');terminal=handle[handle.index('    bool preventDefault = CallScriptEffectHandlers'):];terminal=terminal[:terminal.rfind('}')]
metadata=block(m[m.index('class Area52CarnageAbilityMetadata'):],'void OnLoadSpellCustomAttr(').replace(' override','')
setup=''.join('Run('+id+','+str(int(id)>=986011).lower()+');'for id in records)
code=r'''
#include <algorithm>
#include <array>
#include <cassert>
#include <climits>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <string>
#include <vector>
#include <type_traits>
using uint8=uint8_t;using uint32=unsigned;using uint64=uint64_t;using int32=int;using SpellEffIndex=unsigned;using UnitMods=int;using SpellEffectHandleMode=int;
constexpr unsigned EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,SPELL_EFFECT_APPLY_AURA=6,SPELL_EFFECT_WEAPON_DAMAGE_NOSCHOOL=17,SPELL_EFFECT_WEAPON_PERCENT_DAMAGE=31,SPELL_EFFECT_WEAPON_DAMAGE=58,SPELL_EFFECT_NORMALIZED_WEAPON_DMG=121,SPELL_AURA_MOD_HEALING_PCT=118,SPELL_ATTR0_CU_AURA_CANNOT_BE_SAVED=8,SPELL_AURA_NONE=0,SPELL_AURA_DUMMY=4,TARGET_UNIT_TARGET_ENEMY=6,TARGET_UNIT_CASTER=1,SPELLFAMILY_WARRIOR=4,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,BASE_ATTACK=0,OFF_ATTACK=1,RANGED_ATTACK=2,UNIT_MOD_DAMAGE_MAINHAND=0,UNIT_MOD_DAMAGE_OFFHAND=1,UNIT_MOD_DAMAGE_RANGED=2,TOTAL_PCT=0,INVTYPE_2HWEAPON=17,SPELL_ATTR0_CU_SHARE_DAMAGE=1,SPELL_ATTR0_CU_DIRECT_DAMAGE=2,SPELL_ATTR0_PASSIVE=4,PROC_FLAG_DONE_MELEE_AUTO_ATTACK=4,SPELL_SCHOOL_MASK_NORMAL=1;
constexpr int SPELL_EFFECT_HANDLE_LAUNCH=0,SPELL_EFFECT_HANDLE_LAUNCH_TARGET=1,SPELL_EFFECT_HANDLE_HIT=2,SPELL_EFFECT_HANDLE_HIT_TARGET=3,TOTAL_SPELL_EFFECTS=200;
#define LOG_DEBUG(...) ((void)0)
#define LOG_ERROR(...) ((void)0)
#define ABORT() assert(false)
template<class T>void ApplyPct(T&v,float pct){v=T(v*pct/100.f);}template<class T>void AddPct(T&v,float pct){v=T(v+v*pct/100.f);}
constexpr int MAX_SPELL_EFFECTS=3;
constexpr unsigned SPELL_ATTR0_CU_NEGATIVE_EFF0=0x1000,SPELL_ATTR0_CU_NEGATIVE_EFF1=0x2000,SPELL_ATTR0_CU_NEGATIVE_EFF2=0x4000,SPELL_ATTR0_CU_POSITIVE_EFF0=0x2000000,SPELL_ATTR0_CU_POSITIVE_EFF1=0x4000000,SPELL_ATTR0_CU_POSITIVE_EFF2=0x8000000;
@STATES@;
#define SPELL_SCRIPT_STATE_END SPELL_SCRIPT_STATE_UNLOADING + 1
@HOOKS@;
#define HOOK_SPELL_HIT_START SPELL_SCRIPT_HOOK_EFFECT_HIT
#define HOOK_SPELL_HIT_END SPELL_SCRIPT_HOOK_AFTER_HIT + 1
struct SpellImplicitTargetInfo{unsigned id=0;SpellImplicitTargetInfo()=default;SpellImplicitTargetInfo(unsigned n):id(n){}};
struct SpellEffectInfo{unsigned Effect=0,ApplyAuraName=0,TriggerSpell=0;int BasePoints=0,DieSides=0,MiscValue=0;float RealPointsPerLevel=0,BonusMultiplier=0;SpellImplicitTargetInfo TargetA,TargetB;};
struct SpellInfo{unsigned Id=772,SpellFamilyName=4,SpellFamilyFlags[3]={32,0,0},Attributes=0,AttributesCu=0,ProcFlags=0,ProcCharges=0;int DmgClass=2;bool AscensionFlatAfterWeaponPercent=false;std::array<SpellEffectInfo,3>Effects{};bool HasEffect(unsigned n)const{for(auto const&e:Effects)if(e.Effect==n)return true;return false;}bool HasAttribute(unsigned bit)const{return AttributesCu&bit;}unsigned GetCategory()const{return 0;}bool IsPositiveEffect(uint8)const;};
@POSITIVE@
struct Config{bool enabled=true;std::string model="hero",realm="live";unsigned mask=0;template<class T>T GetOption(char const*key,T){if constexpr(std::is_same_v<T,bool>)return enabled;else if constexpr(std::is_same_v<T,std::string>)return std::string(key)=="CoA.ClassModel"?model:realm;else return mask;}}config;auto*sConfigMgr=&config;
namespace AscensionWildcard{bool PlaysWildcard(std::string const&){return false;}}namespace AscensionFreePick{constexpr unsigned QualityMode=0;}namespace Area52MysticRealm{inline bool UsesFreePickEngine()
{
    return sConfigMgr->GetOption<bool>("CoA.Enable", true)
        && sConfigMgr->GetOption<std::string>("CoA.ClassModel", "coa") == "hero"
        && sConfigMgr->GetOption<std::string>("CoA.RealmType", "live") == "live"
        && !AscensionWildcard::PlaysWildcard(sConfigMgr->GetOption<std::string>("CoAChallenges.GameModes.Realm", ""))
        && !(sConfigMgr->GetOption<std::uint32_t>("CoA.GameModeMask", 0) & ~AscensionFreePick::QualityMode);
}
}
struct Metadata{@METADATA@};
struct Spell;struct SpellScript;struct Unit;using Player=Unit;struct ItemTemplate{int InventoryType=0;};struct Item{ItemTemplate info;ItemTemplate*GetTemplate(){return &info;}};struct Aura{void ModStackAmount(int){}unsigned GetStackAmount(){return 1;}};
struct Manager{std::map<unsigned,unsigned>roots;unsigned queries=0;unsigned GetFirstSpellInChain(unsigned id){++queries;return roots.contains(id)?roots[id]:id;}unsigned GetSpellTwinFor(unsigned id,unsigned){return id;}static void PushScriptTwin(unsigned,unsigned){}static void PopScriptTwin(unsigned){}}manager;using SpellMgr=Manager;auto*sSpellMgr=&manager;
struct Unit{bool player=true,area=true,active=true,maxAura=true,authorized=true,mapped=true,alive=true;unsigned id=772,guid=1,auraCaster=1,rolls=0,doneCalls=0,takenCalls=0;int weapon=100;float done=1,taken=1;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}bool IsAlive()const{return alive;}bool HasActiveSpell(unsigned n)const{return active&&n==id;}bool HasAura(unsigned)const{return false;}bool HasAura(unsigned n,unsigned caster)const{return maxAura&&n==56638&&caster==guid&&auraCaster==guid;}unsigned GetGUID()const{return guid;}bool HasAuraOrTwin(unsigned)const{return false;}Aura*GetAura(unsigned){return nullptr;}void CastSpell(Unit*,unsigned,bool){assert(false);}unsigned GetEntry(){return 0;}Unit*GetOwner(){return nullptr;}float GetPctModifierValue(int,int){return 1;}int CalculateDamage(int attack,bool normalized,bool physical){assert(attack==0&&!normalized&&physical);++rolls;return weapon;}unsigned MeleeDamageBonusDone(Unit*,unsigned value,int,SpellInfo*,unsigned,float*){++doneCalls;return unsigned(value*done);}unsigned MeleeDamageBonusTaken(Unit*,unsigned value,int,SpellInfo*,unsigned,float*){++takenCalls;return unsigned(value*taken);}Item*GetWeaponForAttack(int,bool){return nullptr;}void RemoveSpellCooldown(unsigned){}std::vector<unsigned>GetSpellInteractionOrigins(unsigned)const{return mapped?std::vector<unsigned>{772}:std::vector<unsigned>{};}bool MatchesSpellInteraction(unsigned,unsigned)const;};

namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}bool CanLearnSpell(Unit const*p,unsigned id,bool,bool){return p&&id==56638&&p->authorized;}float AgilityAttackPower(Unit*,bool){return 0;}float AgilityWeaponDamage(Unit*,int,bool,bool){return 0;}}
namespace AscensionMysticEnchant{bool DefiasGrapeShotEligible(Unit*,unsigned){return false;}}
@MATCHES@
struct TargetInfo{unsigned effectMask=3;};
struct Spell{Unit*m_caster;Unit*unitTarget;SpellInfo*m_spellInfo;struct Targets{Unit*target;Unit*GetUnitTarget(){return target;}}m_targets;int effectHandleMode=1,m_attackType=0,m_damage=0;unsigned m_spellSchoolMask=1;float m_scriptWeaponDamageMultiplier=1,m_area52AgilityCriticalDamage=0;std::list<TargetInfo>m_UniqueTargetInfo{{3}};std::list<SpellScript*>m_loadedScripts{};int CalculateSpellDamage(unsigned i,Unit*){return m_spellInfo->Effects[i].BasePoints+m_spellInfo->Effects[i].DieSides;}SpellInfo const*GetTriggeredByAuraSpellInfo(){return nullptr;}void EffectWeaponDmg(SpellEffIndex);void EffectNULL(SpellEffIndex){}bool CallScriptEffectHandlers(SpellEffIndex,SpellEffectHandleMode);void RunEffect(unsigned i,SpellEffectHandleMode mode);};
struct SpellScript{Spell*m_spell=nullptr;unsigned m_scriptSpellId=772,m_currentScriptState=0,m_hitPreventEffectMask=0,m_hitPreventDefaultEffectMask=0;struct EffectHandler{bool IsEffectAffected(SpellInfo const*i,unsigned n){return n==1&&i->Effects[n].Effect==31;}void Call(SpellScript*s,unsigned i){s->HandleStrike(i);}};std::list<EffectHandler>OnEffectLaunch,OnEffectLaunchTarget{{}},OnEffectHit,OnEffectHitTarget;Unit*GetCaster(){return m_spell->m_caster;}SpellInfo const*GetSpellInfo(){return m_spell->m_spellInfo;}bool IsInHitPhase()const;bool IsInEffectHook()const;void PreventHitDefaultEffect(SpellEffIndex);void _PrepareScriptCall(SpellScriptHookType);void _FinishScriptCall();void _InitHit();bool _IsEffectPrevented(unsigned i){return m_hitPreventEffectMask&(1u<<i);}bool _IsDefaultEffectPrevented(unsigned i){return m_hitPreventDefaultEffectMask&(1u<<i);}@STRIKE@};
@HITPHASE@
@EFFECTPHASE@
@PREVENT@
@PREPARE@
@FINISH@
@INIT@
@CALLER@
using pEffect=void(Spell::*)(SpellEffIndex);pEffect SpellEffects[TOTAL_SPELL_EFFECTS]={};
void Spell::RunEffect(unsigned i,SpellEffectHandleMode mode){effectHandleMode=mode;uint8 eff=m_spellInfo->Effects[i].Effect;@TERMINAL@}
@WEAPON@
void Run(unsigned id,bool replacement){Metadata meta;SpellInfo info;info.Id=id;info.Effects[0].Effect=6;info.Effects[0].ApplyAuraName=3;auto queries=manager.queries;assert(info.IsPositiveEffect(1));meta.OnLoadSpellCustomAttr(&info);assert(!info.IsPositiveEffect(1));assert(manager.queries==queries);assert(info.Effects[1].Effect==31&&info.Effects[1].BasePoints==74&&info.Effects[1].DieSides==1&&info.Effects[1].TargetA.id==6&&(info.AttributesCu&2));meta.OnLoadSpellCustomAttr(&info);assert(info.Effects[1].BasePoints==74);manager.roots[id]=replacement?986011:772;Unit owner,target;owner.id=id;Spell spell{&owner,&target,&info,{&target}};SpellScript script;script.m_spell=&spell;script.m_scriptSpellId=id;spell.m_loadedScripts={&script};
for(auto [weapon,expected]:std::vector<std::pair<int,int>>{{100,75},{128,96},{0,0},{101,75}}){owner.weapon=weapon;owner.rolls=0;spell.m_damage=0;script._InitHit();spell.RunEffect(0,1);spell.RunEffect(1,1);assert(owner.rolls==1&&spell.m_damage==expected);auto rolls=owner.rolls;spell.RunEffect(1,3);assert(owner.rolls==rolls&&spell.m_damage==expected);}
for(unsigned guard=0;guard<7;++guard){owner=Unit{};owner.id=id;spell.m_caster=&owner;spell.m_damage=0;script._InitHit();if(guard==0)owner.area=false;if(guard==1)owner.player=false;if(guard==2)owner.active=false;if(guard==3)owner.maxAura=false;if(guard==4)owner.authorized=false;if(guard==5)owner.auraCaster=2;if(guard==6)spell.m_caster=nullptr;spell.RunEffect(1,1);assert(owner.rolls==0&&spell.m_damage==0&&script._IsDefaultEffectPrevented(1));}
owner=Unit{};owner.id=id;spell.m_caster=&owner;if(replacement){owner.mapped=false;script._InitHit();spell.m_damage=0;spell.RunEffect(1,1);assert(!owner.rolls&&!spell.m_damage);}owner.mapped=true;owner.weapon=100;owner.done=2;target.taken=.75f;script._InitHit();spell.m_damage=0;spell.RunEffect(1,1);assert(spell.m_damage==112);InfoUnused:;}
int main(){Metadata transient;for(unsigned id:{760101u,760120u}){SpellInfo info;info.Id=id;info.Effects[0].Effect=6;info.Effects[0].ApplyAuraName=87;if(id==760101){info.Effects[1].Effect=6;info.Effects[1].ApplyAuraName=118;}transient.OnLoadSpellCustomAttr(&info);assert(info.AttributesCu&SPELL_ATTR0_CU_AURA_CANNOT_BE_SAVED);assert(info.Effects[0].ApplyAuraName==87&&info.Effects[1].ApplyAuraName==118&&info.IsPositiveEffect(1));transient.OnLoadSpellCustomAttr(&info);assert(info.Effects[1].ApplyAuraName==118);config.enabled=false;SpellInfo stock;stock.Id=id;transient.OnLoadSpellCustomAttr(&stock);assert(!stock.AttributesCu&&!stock.Effects[1].Effect);config.enabled=true;}SpellEffects[31]=&Spell::EffectWeaponDmg;@CASES@ Metadata meta;SpellInfo existing;existing.Id=772;existing.Effects[1].Effect=42;existing.Effects[1].BasePoints=900;meta.OnLoadSpellCustomAttr(&existing);assert(existing.Effects[1].Effect==42&&existing.Effects[1].BasePoints==900);config.enabled=false;SpellInfo disabled;disabled.Id=772;meta.OnLoadSpellCustomAttr(&disabled);assert(disabled.Effects[1].Effect==0);config.enabled=true;config.model="coa";SpellInfo other;other.Id=772;meta.OnLoadSpellCustomAttr(&other);assert(other.Effects[1].Effect==0);config.model="hero";SpellInfo unrelated;unrelated.Id=100;meta.OnLoadSpellCustomAttr(&unrelated);assert(!unrelated.Effects[1].Effect);SpellScript script;script._InitHit();script.PreventHitDefaultEffect(1);assert(!script._IsDefaultEffectPrevented(1));}
'''
code=code.replace('InfoUnused:;','')
for k,v in [('STATES',block(sh,'enum SpellScriptState')),('HOOKS',block(sh,'enum SpellScriptHookType')),('METADATA',metadata),('POSITIVE',block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsPositiveEffect(uint8 effIndex) const')),('MATCHES',block(p,'bool Player::MatchesSpellInteraction(').replace('Player::','Unit::')),('STRIKE',block(cap,'void HandleStrike(')),('HITPHASE',block(sc,'bool SpellScript::IsInHitPhase() const')),('EFFECTPHASE',block(sc,'bool SpellScript::IsInEffectHook() const')),('PREVENT',block(sc,'void SpellScript::PreventHitDefaultEffect(')),('PREPARE',block(sc,'void SpellScript::_PrepareScriptCall(')),('FINISH',block(sc,'void SpellScript::_FinishScriptCall(')),('INIT',block(sc,'void SpellScript::_InitHit()')),('CALLER',block(sp,'bool Spell::CallScriptEffectHandlers(')),('TERMINAL',terminal),('WEAPON',weapon),('CASES',setup)]:code=code.replace('@'+k+'@',v)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native20rankRendcapstone metadata+LAUNCH_TARGET gate+IsInEffectHook/PreventHitDefaultEffect/Init/Prepare/Finish+CallScriptEffectHandlers/HandleEffects terminal+Warrior EffectWeaponDmg sharedpipeline:75percentoneweaponroll, actualcachednegativeeffectpolarity+transientIronfurmetadata+GlobalScriptregistration, negativeauthorization/ownedmax/activealias/mode/NPC/null, repeatmetadata/nonzeroE1preservation, targetbonuses. Weaponroll/APstats, castownershipauthorization/catalog storage andAliasOriginspopulation are explicitadapters; nativeMatchesSpellInteraction executesactualfunction, actualDoTsnapshotseparatelytested. Pairfactory/sourcebinding+missgatedlaunchcaller traced.')


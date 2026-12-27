from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/AscensionWitchHunterSummons.cpp').read_text();d=(root/'src/server/coa/AscensionWitchHunterDefenses.cpp').read_text();m=(root/'src/server/coa/AscensionHeroRogue.cpp').read_text();m=m[m.index('class area52_rogue_ability_metadata'):]
code=r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <map>
#include <initializer_list>
using uint8=unsigned char;using uint32=unsigned;
constexpr unsigned EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,SPELL_EFFECT_APPLY_AURA=6,TARGET_UNIT_CASTER=1,SPELL_AURA_MOD_ATTACKER_RANGED_HIT_CHANCE=184,SPELL_AURA_DUMMY=4,PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS=32;
namespace AscensionFreePick{bool active=false;bool Enabled(){return active;}}
namespace Area52MysticRealm{bool UsesFreePickEngine(){return AscensionFreePick::Enabled();}}
struct Unit;struct DynamicObject{float x=0,radius=8;float GetRadius(){return radius;}bool IsWithinDistInMap(Unit const*,float);};
struct Aura{unsigned id;Unit*caster;unsigned GetId(){return id;}Unit*GetCaster(){return caster;}};struct AuraApplication{Aura*aura;Aura*GetBase(){return aura;}};
struct Unit{float x=0;bool inWorld=true;int map=1;std::map<unsigned,AuraApplication*> auras;std::map<unsigned,DynamicObject*> clouds;bool IsInWorld()const{return inWorld;}bool IsInMap(Unit const*u)const{return map==u->map;}auto const&GetAppliedAuras()const{return auras;}DynamicObject*GetDynObject(unsigned id){return clouds.contains(id)?clouds[id]:nullptr;}};
bool DynamicObject::IsWithinDistInMap(Unit const*u,float r){return std::abs(u->x-x)<=r;}
struct SpellImplicitTargetInfo{unsigned value=0;SpellImplicitTargetInfo(unsigned n=0):value(n){}};
struct SpellEffectInfo{float BonusMultiplier=1;unsigned ApplyAuraName=336,Effect=0;int BasePoints=49,DieSides=1;SpellImplicitTargetInfo TargetA,TargetB;int CalcValue()const{return BasePoints+1;}};struct SpellInfo{SpellEffectInfo Effects[3];unsigned Id=0,ProcCharges=0,ProcFlags=0,ProcChance=0;bool area=false;bool IsAffectingArea()const{return area;}};
@SMOKE@
struct State{@ATTACK@};struct Metadata{@METADATA@};
int main(){Unit caster,ally,enemy;DynamicObject cloud;caster.clouds[954501]=&cloud;Aura a{954501,&caster};AuraApplication ap{&a};State state;SpellInfo direct,area;area.area=true;
for(bool active:{false,true})for(unsigned auraId:{954501u,954502u})for(Unit*inside:{&caster,&ally,&enemy})for(bool reverse:{false,true}){AscensionFreePick::active=active;a.id=auraId;Unit outside;inside->auras={{auraId,&ap}};outside.auras.clear();inside->x=0;outside.x=9;Unit*attacker=reverse?&outside:inside;Unit*target=reverse?inside:&outside;assert(state.CanUnitAttack(attacker,target,&direct)==!active);assert(state.CanUnitAttack(attacker,target,&area));assert(state.CanUnitAttack(attacker,target,nullptr));outside.x=7;assert(state.CanUnitAttack(attacker,target,&direct));inside->x=10;outside.x=12;assert(state.CanUnitAttack(attacker,target,&direct));inside->x=0;outside.x=9;outside.map=2;assert(state.CanUnitAttack(attacker,target,&direct));outside.map=1;outside.inWorld=false;assert(state.CanUnitAttack(attacker,target,&direct));outside.inWorld=true;assert(!InSmoke(nullptr,target)&&!InSmoke(attacker,nullptr)&&!InSmoke(inside,inside));inside->auras.clear();}
AscensionFreePick::active=true;ally.auras={{1,&ap}};ally.x=0;enemy.x=9;a.id=954501;caster.clouds.clear();assert(!InSmoke(&ally,&enemy));a.caster=nullptr;assert(!InSmoke(&ally,&enemy));a.caster=&caster;caster.clouds[805756]=&cloud;a.id=805756;AscensionFreePick::active=false;assert(InSmoke(&ally,&enemy));a.id=999;assert(!InSmoke(&ally,&enemy));
for(bool active:{false,true})for(unsigned id:{954501u,99u}){AscensionFreePick::active=active;SpellInfo info;info.Id=id;Metadata metadata;metadata.OnLoadSpellCustomAttr(&info);assert(info.Effects[0].ApplyAuraName==(active&&id==954501?4u:336u));assert(info.Effects[2].ApplyAuraName==(active&&id==954501?4u:336u));assert(info.Effects[1].ApplyAuraName==336);metadata.OnLoadSpellCustomAttr(&info);assert(info.Effects[0].ApplyAuraName==(active&&id==954501?4u:336u));}
}
""".replace('@SMOKE@',method(s,'bool InSmoke(')).replace('@ATTACK@',method(d,'    bool CanUnitAttack(').replace(' override','')).replace('@METADATA@',method(m,'void OnLoadSpellCustomAttr(').replace(' override',''))
u=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();assert 'CanUnitAttack' in method(u,'bool Unit::_IsValidAttackTarget(');assert 'CanUnitAttack' not in method(u,'bool Unit::_IsValidAssistTarget(')
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native InSmoke+CanUnitAttack: caster/ally/enemy inside, bothdirections, same-side/differentmap/outofworld/null/expiredcloud, AoE/autoattack-null pass, otherrealm isolation and preservedWitchHunter; config-first exact2dummyarea metadata. Hostile-onlycallsite/friendlyassist separation structurally traced. Native world aura enumeration and distance API adapted, no live scene.')

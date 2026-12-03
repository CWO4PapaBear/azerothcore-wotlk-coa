from pathlib import Path
import subprocess,tempfile,json
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
shape=block((r/'src/server/game/Spells/SpellInfo.cpp').read_text(),'SpellCastResult SpellInfo::CheckShapeshift(')
s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=s.index('AuraEffectList const& ignore = GetAuraEffectsByType(SPELL_AURA_IGNORE_COMBAT_RESULT)');b=s.index('\n    if (victim->GetTotalAuraModifier',a);avoid=s[a:b]
data=json.loads(Path(__file__).with_name('records.json').read_text());rows=data['Spell']['rows'];setup=''
for id in [2050,686]:
 v=rows[str(id)];setup+=f'Info s{id};s{id}.Id={id};s{id}.Stances={v[12]}ULL+({v[13]}ULL<<32);s{id}.StancesNot={v[14]}ULL+({v[15]}ULL<<32);s{id}.AttributesEx2={v[6]};s{id}.Attributes={v[4]};'
flags=data['SpellShapeshiftForm']['rows']['28'][19]
code=r"""#include <cassert>
#include <cstdint>
#include <string_view>
#include <vector>
using uint32=unsigned;using uint64=uint64_t;using SpellCastResult=int;
#define LOG_ERROR(...)
#define LOG_DEBUG(...)
constexpr int SPELL_EFFECT_HEAL=10,SPELL_EFFECT_HEAL_PCT=136,SPELL_EFFECT_HEAL_MAX_HEALTH=67,SPELL_AURA_PERIODIC_HEAL=8,SPELL_AURA_MOD_SHAPESHIFT=36,SPELL_EFFECT_LEARN_SPELL=36,LOCALE_enUS=0;
constexpr int SPELL_CAST_OK=0,SPELL_FAILED_NOT_SHAPESHIFT=1,SPELL_FAILED_ONLY_SHAPESHIFT=2,SHAPESHIFT_FLAG_STANCE=1,SHAPESHIFT_FLAG_CAN_ONLY_CAST_SHAPESHIFT_SPELLS=0x400,SPELL_ATTR0_NOT_SHAPESHIFTED=0x10000,SPELL_ATTR2_ALLOW_WHILE_NOT_SHAPESHIFTED=0x80000;
int GetTalentSpellCost(unsigned){return 0;}
struct SpellShapeshiftFormEntry{unsigned flags1=@FLAGS@;};struct Store{SpellShapeshiftFormEntry entry;auto const*LookupEntry(unsigned){return &entry;}}sSpellShapeshiftFormStore;
struct Info{unsigned Id=0,Attributes=0,AttributesEx2=0;uint64 Stances=0,StancesNot=0;char const*SpellName[1]={"test"};struct E{int Effect=0;}Effects[3];bool HasEffect(int)const{return false;}bool HasAura(int)const{return false;}bool IsPassive()const{return false;}bool HasAttribute(unsigned a)const{return Attributes&a;}int CheckShapeshift(unsigned)const;};
@SHAPE@
constexpr unsigned SPELL_AURA_IGNORE_COMBAT_RESULT=202;constexpr int MELEE_HIT_DODGE=2,MELEE_HIT_PARRY=3,MELEE_HIT_BLOCK=4;
struct Effect{bool eligible;int misc=2;bool IsAffectedOnSpell(Info const*)const{return eligible;}int GetMiscValue()const{return misc;}int GetId()const{return 832602;}};
using AuraEffectList=std::vector<Effect const*>;AuraEffectList effects;auto const&GetAuraEffectsByType(unsigned){return effects;}
void check(bool wanted){Info info;auto*spellInfo=&info;bool canDodge=true,canParry=true,canBlock=true;@AVOID@ assert(canDodge==wanted&&canParry&&canBlock);}
int main(){@SETUP@ assert(s2050.CheckShapeshift(28)==SPELL_FAILED_NOT_SHAPESHIFT);assert(s686.CheckShapeshift(28)==SPELL_CAST_OK);assert(s686.CheckShapeshift(0)==SPELL_CAST_OK);Effect final{true};effects={&final};check(false);final.eligible=false;check(true);effects.clear();check(true);}
""".replace('@FLAGS@',str(flags)).replace('@SHAPE@',shape.replace('SpellInfo::','Info::')).replace('@AVOID@',avoid).replace('@SETUP@',setup)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS full native CheckShapeshift using current form28+GreaterHeal2050 blocked and ShadowBolt686 allowed; SurpriseAttacks native ignore-result branch removes only dodge when affected, lower/noaura/unrelated negative. Native mask fixture separately establishes targets; does not substitute for final hit roll.')

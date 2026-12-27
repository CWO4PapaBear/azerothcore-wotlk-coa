from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();a=s.index('int32 SpellInfo::CalcPowerCost(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
records=json.loads(Path(__file__).with_name('records.json').read_text());cases=[]
for row in records.values():
 r=row['fields']
 if r[41] not in (0,1,3,6):continue
 assert r[41]==0 or r[204]==0
 cases.append(f'Run({r[0]},{r[42]},{r[204]},false,{r[41]});')
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <vector>
using uint8=std::uint8_t;using uint16=std::uint16_t;using uint32=std::uint32_t;using int32=std::int32_t;using SpellSchoolMask=int;using SpellSchools=int;using Powers=int;using WeaponAttackType=int;
constexpr int POWER_HEALTH=-2,POWER_MANA=0,POWER_RAGE=1,POWER_FOCUS=2,POWER_ENERGY=3,POWER_HAPPINESS=4,POWER_RUNE=5,POWER_RUNIC_POWER=6,MAX_POWERS=7,CLASS_TINKER=1,CLASS_PYROMANCER=2,CLASS_CULTIST=3,CLASS_SUN_CLERIC=4,CLASS_PROPHET=5,SPELL_ATTR1_USE_ALL_MANA=1,SPELL_ATTR4_WEAPON_SPEED_COST_SCALING=1,SPELL_ATTR3_REQUIRES_OFF_HAND_WEAPON=1,SPELL_ATTR0_SCALES_WITH_CREATURE_LEVEL=1,BASE_ATTACK=0,OFF_ATTACK=1,SPELLMOD_COST=1,UNIT_FIELD_POWER_COST_MODIFIER=0,UNIT_FIELD_POWER_COST_MULTIPLIER=1,SPELL_AURA_ASCENSION_MOD_INSTANT_MANA_COST_PCT=1,SPELL_AURA_ASCENSION_MOD_POWER_COST_PCT=2,EFFECT_0=0;
#define LOG_ERROR(...) ((void)0)
#define LOG_DEBUG(...) ((void)0)
template<class A,class B>float CalculatePct(A a,B b){return a*b/100.f;}int GetFirstSchoolInMask(int){return 0;}
struct SpellInfo;struct Spell{SpellInfo const* GetSpellInfo()const{return nullptr;}};namespace Area52TrickShots{bool UsesLockAndLoad(Spell*){return false;}};struct AuraEffect{int GetAmount()const{return 0;}int GetMiscValue()const{return 0;}int GetMiscValueB()const{return 0;}};struct Aura{int GetStackAmount()const{return 0;}};
struct Player;struct Unit{int flat=0,instant=0;float pct=0;bool IsPlayer()const{return true;}int getClass()const{return 99;}Player const* ToPlayer()const;bool HasAura(uint32)const{return false;}int GetHealth()const{return 1000;}int GetPower(int)const{return 1500;}int GetCreateHealth()const{return 1000;}int GetMaxPower(int)const{return 5000;}int GetCreateMana()const{return 2000;}int GetCreatePowers(int)const{return 100;}int GetInt32Value(int)const{return flat;}int GetShapeshiftForm()const{return 0;}int GetAttackTime(int)const{return 2000;}Player* GetSpellModOwner()const{return nullptr;}bool IsControlledByPlayer()const{return true;}int GetLevel()const{return 80;}float GetFloatValue(int)const{return pct;}int GetTotalAuraModifier(int)const{return instant;}Aura const* GetAura(uint32)const{return nullptr;}AuraEffect const* GetAuraEffect(uint32,int)const{return nullptr;}std::vector<AuraEffect const*> GetAuraEffectsByType(int)const{return {};}};
struct Player:Unit{void ApplySpellMod(uint32,int,int32&,Spell*){}};Player const* Unit::ToPlayer()const{return static_cast<Player const*>(this);}
struct SpellShapeshiftFormEntry{uint32 attackSpeed=0;};struct ShapeStore{SpellShapeshiftFormEntry const* LookupEntry(int){return nullptr;}}sSpellShapeshiftFormStore;
struct GtNPCManaCostScalerEntry{float ratio=1;};struct ScalerStore{GtNPCManaCostScalerEntry const* LookupEntry(int){return nullptr;}}sGtNPCManaCostScalerStore;
struct Manager{uint32 GetFirstSpellInChain(uint32 id){return id;}}manager;Manager* sSpellMgr=&manager;
struct SpellInfo;namespace AscensionMysticEnchant{float NonstackingCostCorrection(Unit const*,int){return 0;}}namespace AscensionFreePick{bool Applies(Player const*){return false;}int ApplyAgileStrikes(Unit const*,SpellInfo const*,int n){return n;}}bool Area52SpiritHealing(SpellInfo const*,Player const*,Spell*){return false;}
struct Timing{int CastTime=0;};
struct SpellInfo{uint32 Id=0,AttributesEx=0,AttributesEx4=0,AttributesEx3=0,SpellFamilyName=3,SpellLevel=1;int PowerType=0,ManaCost=0,ManaCostPercentage=0;bool UsesMaxManaForCost=false,channel=false;Timing const* CastTimeEntry=nullptr;bool IsChanneled()const{return channel;}bool HasAttribute(int)const{return false;}int32 CalcPowerCost(Unit const*,SpellSchoolMask,Spell*)const;};
namespace Area52Thunderpaw{float NonManaCostCorrection(Unit const*,SpellInfo const*){return 0;}}
@FUNCTION@
void Run(uint32 id,int flat,int percent,bool channel,int power){Player p;SpellInfo i;i.Id=id;i.PowerType=power;i.ManaCost=flat;i.ManaCostPercentage=percent;i.channel=channel;int expected=flat+20*percent;assert(i.CalcPowerCost(&p,64,nullptr)==expected);p.flat=10;assert(i.CalcPowerCost(&p,64,nullptr)==expected+10);p.pct=-.5f;assert(i.CalcPowerCost(&p,64,nullptr)==int((expected+10)*.5f));p.flat=0;p.pct=0;p.instant=50;if(channel)assert(i.CalcPowerCost(&p,64,nullptr)==expected);p.pct=-2;assert(i.CalcPowerCost(&p,64,nullptr)==0);}
int main(){@CASES@}
'''.replace('@FUNCTION@',s[a:b]).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native CalcPowerCost for '+str(len(cases))+' exact selected mana/energy/rage/runic rank records: base mana vs max mana, flat/school percentage modifiers, instant-only modifier channel exclusion, nonnegative clamp. Spellmods/ME correction/Spirit/AgileStrikes adapters neutral; actual spend and channel cancellation separate.')

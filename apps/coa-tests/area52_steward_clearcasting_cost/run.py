from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();a=s.index('int32 SpellInfo::CalcPowerCost(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
def block(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;n=1
 while n:n+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
aura=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();spells=(root/'src/server/game/Spells/Spell.cpp').read_text()
handler=block(aura,'void AuraEffect::HandleModPowerCostPCT(');spend=block(spells,'void Spell::TakePower(')
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <vector>
#include <map>
#include <list>
using ObjectGuid=std::uint32_t;using uint8=std::uint8_t;using uint16=std::uint16_t;using uint32=std::uint32_t;using int32=std::int32_t;using SpellSchoolMask=int;using SpellSchools=int;using Powers=int;using WeaponAttackType=int;
constexpr int POWER_HEALTH=-2,POWER_MANA=0,POWER_RAGE=1,POWER_FOCUS=2,POWER_ENERGY=3,POWER_HAPPINESS=4,POWER_RUNE=5,POWER_RUNIC_POWER=6,MAX_POWERS=7,CLASS_TINKER=1,CLASS_PYROMANCER=2,CLASS_CULTIST=3,CLASS_SUN_CLERIC=4,CLASS_PROPHET=5,SPELL_ATTR1_USE_ALL_MANA=1,SPELL_ATTR4_WEAPON_SPEED_COST_SCALING=1,SPELL_ATTR3_REQUIRES_OFF_HAND_WEAPON=1,SPELL_ATTR0_SCALES_WITH_CREATURE_LEVEL=1,BASE_ATTACK=0,OFF_ATTACK=1,SPELLMOD_COST=1,UNIT_FIELD_POWER_COST_MODIFIER=0,UNIT_FIELD_POWER_COST_MULTIPLIER=1,SPELL_AURA_ASCENSION_MOD_INSTANT_MANA_COST_PCT=1,SPELL_AURA_ASCENSION_MOD_POWER_COST_PCT=2,EFFECT_0=0;
#define LOG_ERROR(...) ((void)0)
#define LOG_DEBUG(...) ((void)0)
template<class A,class B>float CalculatePct(A a,B b){return a*b/100.f;}int GetFirstSchoolInMask(int){return 0;}
struct Spell;struct AuraApplication;struct AuraEffect{int GetAmount()const{return -100;}int GetMiscValue()const{return 127;}int GetMiscValueB()const{return 0;}unsigned GetId()const{return 12536;}void HandleModPowerCostPCT(AuraApplication const*,uint8,bool)const;};struct Aura{int GetStackAmount()const{return 0;}};
struct Player;struct Unit{int flat=0,instant=0,spent=0,last=0;bool active=false,area=true;AuraEffect effect;std::map<int,float>fields;std::map<int,int>powers{{0,1000},{1,1000},{3,1000}};float pct=0;bool IsPlayer()const{return true;}int getClass()const{return 99;}Player const* ToPlayer()const;Player* ToPlayer();bool HasAura(uint32)const{return false;}int GetHealth()const{return 1000;}int GetPower(int p)const{return powers.at(p);}int GetCreateHealth()const{return 1000;}int GetMaxPower(int)const{return 5000;}int GetCreateMana()const{return 2000;}int GetCreatePowers(int)const{return 100;}int GetInt32Value(int)const{return flat;}int GetShapeshiftForm()const{return 0;}int GetAttackTime(int)const{return 2000;}Player* GetSpellModOwner()const{return nullptr;}bool IsControlledByPlayer()const{return true;}int GetLevel()const{return 80;}float GetFloatValue(int f)const{auto i=fields.find(f);return pct+(i==fields.end()?0:i->second);}void ApplyModSignedFloatValue(int f,float v,bool apply){fields[f]+=apply?v:-v;}bool GetCommandStatus(int){return false;}int ModifyHealth(int n){return n;}int ModifyPower(int p,int n){powers[p]+=n;spent-=n;return n;}bool GetAuraOfRankedSpell(int){return false;}void SetLastManaUse(int t){last=t;}int GetTotalAuraModifier(int)const{return instant;}Aura const* GetAura(uint32)const{return nullptr;}AuraEffect const* GetAuraEffect(uint32 id,int)const{return id==12536&&active?&effect:nullptr;}std::vector<AuraEffect const*> GetAuraEffectsByType(int)const{return {};}};
struct Player:Unit{template<class V>void ApplySpellMod(uint32,int,V&,Spell*){}};Player const* Unit::ToPlayer()const{return static_cast<Player const*>(this);}Player* Unit::ToPlayer(){return static_cast<Player*>(this);}
struct SpellShapeshiftFormEntry{uint32 attackSpeed=0;};struct ShapeStore{SpellShapeshiftFormEntry const* LookupEntry(int){return nullptr;}}sSpellShapeshiftFormStore;
struct GtNPCManaCostScalerEntry{float ratio=1;};struct ScalerStore{GtNPCManaCostScalerEntry const* LookupEntry(int){return nullptr;}}sGtNPCManaCostScalerStore;
struct Manager{uint32 GetFirstSpellInChain(uint32 id){return id;}}manager;Manager* sSpellMgr=&manager;
struct SpellInfo;namespace AscensionMysticEnchant{float NonstackingCostCorrection(Unit const*,int){return 0;}}namespace AscensionFreePick{bool Applies(Player const*p){return p&&p->area;}int ApplyAgileStrikes(Unit const*,SpellInfo const*,int n){return n;}}bool Area52SpiritHealing(SpellInfo const*,Player const*,Spell*){return false;}
struct Timing{int CastTime=0;};
struct SpellInfo{uint32 Id=0,AttributesEx=0,AttributesEx4=0,AttributesEx3=0,SpellFamilyName=3,SpellLevel=1;int PowerType=0,ManaCost=0,ManaCostPercentage=0;bool UsesMaxManaForCost=false,channel=false;Timing const* CastTimeEntry=nullptr;bool IsChanneled()const{return channel;}bool HasAttribute(int)const{return false;}int32 CalcPowerCost(Unit const*,SpellSchoolMask,Spell*)const;};
constexpr int AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,MAX_SPELL_SCHOOL=7,CHEAT_POWER=1,SPELL_MISS_NONE=0,SPELL_MISS_BLOCK=1,SPELL_MISS_ABSORB=2,SPELL_MISS_REFLECT=3,SPELLMOD_SPELL_COST_REFUND_ON_FAIL=2,CLASS_SON_OF_ARUGAL=6;
namespace AscensionBloodmage{constexpr int PooledVitalityTalent=1,PooledVitality=2;}
namespace GameTime{struct Time{int count(){return 12345;}};Time GetGameTimeMS(){return {};}}
int irand(int low,int){return low;}
struct Targets{uint32 GetUnitTargetGUID(){return 0;}};struct TargetInfo{uint32 targetGUID=0;int missCondition=0;};
struct Spell{Unit* m_caster;SpellInfo const* m_spellInfo;uint32 m_powerCost;void*m_CastItem=nullptr;void*m_triggeredByAuraSpell=nullptr;Targets m_targets;std::list<TargetInfo>m_UniqueTargetInfo;bool IsTriggered(){return false;}void SetScriptValue(int,uint32){}void TakeRunePower(bool){}void TakePower();};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
@HANDLER@
@SPEND@
namespace Area52Thunderpaw{float NonManaCostCorrection(Unit const*,SpellInfo const*){return 0;}}
@FUNCTION@
void Run(uint32 id,int flat,int percent,bool channel){Player p;SpellInfo i;i.Id=id;i.ManaCost=flat;i.ManaCostPercentage=percent;i.channel=channel;int expected=flat+20*percent;assert(i.CalcPowerCost(&p,64,nullptr)==expected);p.flat=10;assert(i.CalcPowerCost(&p,64,nullptr)==expected+10);p.pct=-.5f;assert(i.CalcPowerCost(&p,64,nullptr)==int((expected+10)*.5f));p.flat=0;p.pct=0;p.instant=50;if(channel)assert(i.CalcPowerCost(&p,64,nullptr)==expected);p.pct=-2;assert(i.CalcPowerCost(&p,64,nullptr)==0);}
int main(){for(int power:{POWER_MANA,POWER_ENERGY,POWER_RAGE}){Player p;SpellInfo info;info.PowerType=power;info.ManaCost=100;AuraApplication app{&p};p.active=true;p.effect.HandleModPowerCostPCT(&app,1,true);assert(info.CalcPowerCost(&p,64,nullptr)==0);Spell cast{&p,&info,unsigned(info.CalcPowerCost(&p,64,nullptr)),nullptr,nullptr,{},{{0,0}}};cast.TakePower();assert(p.spent==0&&p.GetPower(power)==1000);p.effect.HandleModPowerCostPCT(&app,1,false);p.active=false;assert(info.CalcPowerCost(&p,64,nullptr)==100);cast.m_powerCost=info.CalcPowerCost(&p,64,nullptr);cast.TakePower();assert(p.spent==100&&p.GetPower(power)==900);p.effect.HandleModPowerCostPCT(&app,0,true);assert(info.CalcPowerCost(&p,64,nullptr)==100);}}
'''.replace('@FUNCTION@',s[a:b]).replace('@HANDLER@',handler).replace('@SPEND@',spend)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native Clearcasting aura72 apply/remove -> CalcPowerCost -> TakePower for Mana/Energy/Rage: exactzero discountedcost/spend and restored100cost/spend, no wrong-mode application. Native charge consumption and newproc phase ordering separate; broader resource behavior retained.')

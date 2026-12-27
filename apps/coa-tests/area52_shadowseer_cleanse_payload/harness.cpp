#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iterator>
#include <list>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using SpellEffIndex=unsigned;using DispelType=unsigned;using ReputationRank=int;using ObjectGuid=unsigned;
constexpr unsigned DISPEL_MAGIC=1,DISPEL_POISON=4,DISPEL_CURSE=2,DISPEL_DISEASE=3,MECHANIC_BANISH=18,SPELL_ATTR0_NO_IMMUNITIES=1,SPELL_ATTR7_DISPEL_REMOVES_CHARGES=2,SMSG_DISPEL_FAILED=1,SMSG_SPELLDISPELLOG=2,CLASS_CULTIST=31,SPELLFAMILY_WARLOCK=5,SPELLCATEGORY_DEVOUR_MAGIC=12,EFFECT_1=1,SPELL_EFFECT_HANDLE_HIT_TARGET=1,TRIGGERED_IGNORE_SPELL_AND_CATEGORY_CD=4,TRIGGERED_IGNORE_EFFECTS=8,SMSG_SPELL_COOLDOWN=3,SPELL_COOLDOWN_FLAG_INCLUDE_GCD=1;
constexpr int REP_FRIENDLY=4,REP_NEUTRAL=3;
struct WorldPacket {unsigned kind=0;WorldPacket()=default;WorldPacket(unsigned n,unsigned):kind(n){}template<class T>WorldPacket& operator<<(T const&){return *this;}};
unsigned urand(unsigned low,unsigned){return low;}bool roll_chance_i(int chance){return chance==100;}
struct Effect {unsigned MiscValue=DISPEL_MAGIC;int CalcValue()const{return 0;}};
struct SpellInfo {unsigned Id=370,SpellFamilyName=11,Dispel=1,Mechanic=0,RecoveryTime=0;bool AscensionDispelsFriendlyBuffs=false,charges=false;std::array<Effect,3> Effects{};unsigned GetCategory()const{return 0;}static unsigned GetDispelMask(unsigned type){return 1u<<type;}unsigned GetDispelMask()const{return GetDispelMask(Dispel);}bool HasAttribute(unsigned attr)const{return attr==SPELL_ATTR7_DISPEL_REMOVES_CHARGES&&charges;}bool RequireCooldownInfo()const{return false;}bool IsCooldownStartedOnEvent()const{return false;}bool IsPassive()const{return false;}};
struct Aura {SpellInfo info;bool passive=false,positive=true;int chance=100;unsigned stacks=1,charges=1;unsigned GetApplySequence(){return info.Id;}bool IsPassive(){return passive;}SpellInfo const* GetSpellInfo(){return &info;}unsigned GetStackAmount(){return stacks;}unsigned GetCharges(){return charges;}unsigned GetId(){return info.Id;}unsigned GetCasterGUID(){return 99;}int CalcDispelChance(void*,bool){return chance;}};
struct Application {Aura* aura;Aura* GetBase(){return aura;}bool IsPositive(){return aura->positive;}};
using DispelChargesList=std::list<std::pair<Aura*,uint8>>;
struct FactionTemplateEntry {unsigned faction=0;};struct FactionEntry {bool CanBeSetAtWar()const{return false;}};struct FactionStore {FactionEntry const* LookupEntry(unsigned){return nullptr;}}sFactionStore;
struct Map {bool IsCombatLoggingEnabled(){return false;}};
struct ItemTemplate {bool UsesSharedPotionCooldown(unsigned)const{return false;}};struct Item {bool IsPotion(){return false;}ItemTemplate const* GetTemplate(){static ItemTemplate row;return &row;}unsigned GetEntry(){return 0;}};
struct Unit;using Player=Unit;struct Spell;
struct Unit {using VisibleAuraMap=std::map<unsigned,Application*>;VisibleAuraMap auras;unsigned guid=7,packets=0,removed=0,cooldownCalls=0;bool friendly=false,blight=false;bool HasAura(unsigned id){return id==50536&&blight;}int GetReactionTo(Unit*,bool){return friendly?REP_FRIENDLY:0;}bool IsCharmed(){return false;}Unit* GetAffectingPlayer(){return this;}FactionTemplateEntry const* GetFactionTemplateEntry(){return nullptr;}Unit& GetReputationMgr(){return *this;}bool IsAtWar(FactionEntry const*){return false;}VisibleAuraMap const* GetVisibleAuras(){return &auras;}bool IsValidAssistTarget(Unit* target){return target->friendly;}bool IsFriendlyTo(Unit*){return friendly;}unsigned GetGUID(){return guid;}unsigned GetPackGUID(){return guid;}void SendMessageToSet(WorldPacket*,bool){++packets;}Unit& GetThreatMgr(){return *this;}void ForwardThreatForAssistingMe(Unit*,float,SpellInfo const*){}Map* FindMap(){return nullptr;}void RemoveAurasDueToSpellByDispel(unsigned id,unsigned source,unsigned caster,Unit*,unsigned n){assert((source==370||source==527||source==988||source==4987)&&caster==99);for(auto [slot,app]:auras)if(app->aura->info.Id==id){if(app->aura->info.charges)app->aura->charges-=n;else app->aura->stacks-=n;++removed;break;}}bool IsPlayer(){return true;}unsigned getClass(){return 10;}template<class... T>void CastSpell(T...){}template<class... T>void CastCustomSpell(T...){}Unit* GetOwner(){return nullptr;}bool GetAuraOfRankedSpellOrTwin(unsigned){return false;}Unit* ToPlayer(){return this;}Unit* GetCharmerOrOwnerPlayerOrPlayerItself(){return this;}void SendDirectMessage(WorldPacket*){}void SetLastPotionId(unsigned){assert(false);}void AddSpellAndCategoryCooldowns(SpellInfo const*,unsigned,Spell*){++cooldownCalls;}
 void GetDispellableAuraList(Unit*,uint32,DispelChargesList&,SpellInfo const*);
};
enum class CombatLogDispelOp {Dispel};struct Scripts {unsigned success=0;void OnCombatLogDispel(Map*,Unit*,Unit*,unsigned,unsigned,CombatLogDispelOp){}void OnSpellSuccessfulDispel(Spell*,Unit*,unsigned,unsigned n){success+=n;}}scripts;auto* sScriptMgr=&scripts;
struct Spell {Unit* m_caster=nullptr;Unit* unitTarget=nullptr;SpellInfo const* m_spellInfo=nullptr;unsigned effectHandleMode=1;int32 damage=1;Item* m_CastItem=nullptr;unsigned triggered=4;bool HasTriggeredCastFlag(unsigned flag){return triggered&flag;}bool IsIgnoringCooldowns(){return triggered&4;}void EffectDispel(SpellEffIndex);void SendSpellCooldown();};
@NATIVE@

void RunFriendly(unsigned id,bool blight)
{
 Unit caster,target;caster.friendly=target.friendly=true;target.blight=blight;
 SpellInfo info;info.Id=id;info.SpellFamilyName=id==4987?10:6;info.Effects[0].MiscValue=id==4987?4:1;info.Effects[1].MiscValue=3;info.Effects[2].MiscValue=1;
 Spell cast;cast.m_caster=&caster;cast.unitTarget=&target;cast.m_spellInfo=&info;
 std::array<Aura,10> auras;std::array<Application,10> apps;
 for(unsigned i=0;i<10;++i){auras[i].info.Id=100+i;auras[i].positive=false;apps[i].aura=&auras[i];target.auras[i]=&apps[i];}
 for(unsigned i:{2u,3u})auras[i].info.Dispel=4;
 for(unsigned i:{4u,5u})auras[i].info.Dispel=3;
 auras[6].info.Dispel=2;auras[7].positive=true;auras[8].passive=true;auras[9].info.Mechanic=MECHANIC_BANISH;
 unsigned effects=id==4987?3:1;
 for(unsigned effect=0;effect<effects;++effect)cast.EffectDispel(effect);
 assert(auras[0].stacks==0&&auras[1].stacks==1);
 assert(auras[2].stacks==unsigned(id!=4987)&&auras[3].stacks==1);
 assert(auras[4].stacks==unsigned(id!=4987||blight)&&auras[5].stacks==1);
 for(unsigned i:{6u,7u,8u,9u})assert(auras[i].stacks==1);
 for(unsigned effect=0;effect<effects;++effect)cast.EffectDispel(effect);
 assert(auras[1].stacks==0&&auras[3].stacks==unsigned(id!=4987)&&auras[5].stacks==unsigned(id!=4987||blight));
 unsigned removed=target.removed;for(unsigned effect=0;effect<effects;++effect)cast.EffectDispel(effect);assert(target.removed==removed);
}
int main()
{
 for(unsigned id:{527u,988u,4987u})for(bool blight:{false,true})RunFriendly(id,blight);
 scripts.success=0;

 Unit caster,enemy;SpellInfo info;Spell cast;cast.m_caster=&caster;cast.unitTarget=&enemy;cast.m_spellInfo=&info;
 std::array<Aura,6> auras;std::array<Application,6> apps;for(unsigned i=0;i<6;++i){auras[i].info.Id=100+i;apps[i].aura=&auras[i];enemy.auras[i]=&apps[i];}auras[2].positive=false;auras[3].info.Dispel=DISPEL_CURSE;auras[4].passive=true;auras[5].info.Mechanic=MECHANIC_BANISH;
 cast.EffectDispel(0);assert(enemy.removed==1&&auras[0].stacks==0&&auras[1].stacks==1&&scripts.success==1);for(unsigned i=2;i<6;++i)assert(auras[i].stacks==1);
 enemy.auras.erase(0);auras[1].chance=0;cast.EffectDispel(0);assert(enemy.removed==1&&scripts.success==1);auras[1].chance=50;cast.EffectDispel(0);assert(enemy.removed==1&&scripts.success==1);auras[1].chance=100;auras[1].info.charges=true;auras[1].charges=2;cast.EffectDispel(0);assert(enemy.removed==2&&auras[1].charges==1&&scripts.success==2);
 cast.effectHandleMode=0;cast.EffectDispel(0);assert(enemy.removed==2);cast.effectHandleMode=1;cast.unitTarget=nullptr;cast.EffectDispel(0);cast.unitTarget=&enemy;enemy.auras.clear();cast.EffectDispel(0);assert(enemy.removed==2);
 cast.SendSpellCooldown();assert(caster.cooldownCalls==0);cast.triggered=0;cast.SendSpellCooldown();assert(caster.cooldownCalls==1);
}

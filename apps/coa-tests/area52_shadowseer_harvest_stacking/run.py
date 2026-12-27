from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();stats=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text())
player_source=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
for id,amount in [(34935,1),(34938,2),(34939,3)]:
 r=records[str(id)]['fields'];assert r[95+1]==57 and r[80+1]+1==amount and r[68]==0xffffffff
for id,slot,aura,amount,mask in [(977715,0,71,1,32),(977715,1,79,1,32),(84541,0,79,1,1),(84541,1,79,1,32)]:
 r=records[str(id)]['fields'];assert r[71+slot]==6 and r[95+slot]==aura and r[80+slot]+1==amount and r[110+slot]==mask and r[68]==0xffffffff
functions='\n'.join(block(source,key) for key in ['int32 Unit::GetTotalAuraModifier(AuraType auraType, std::function','int32 Unit::GetTotalAuraModifier(AuraType first,','float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function','int32 Unit::GetTotalAuraModifierByMiscMask(','float Unit::GetTotalAuraMultiplierByMiscMask(','void Unit::ApplyAscensionVictimDamageMods('])+ '\n'+block(stats,'void Player::UpdateSpellCritChance(')+'\n'+block(player_source,'void Player::UpdateWeaponDependentCritAuras(')+'\n'+block(source,'float Unit::SpellPctHealingModsDone(')
eligibility=block(source[source.index('float Unit::SpellPctDamageModsDone('):],'auto const damagePercentEligible =')+';'
scalar_tests=[]
for id,slot,amount,mask in [(86395,1,15,126),(886395,0,15,127),(47236,2,1,36),(47237,2,2,36),(47238,2,3,36),(15473,1,10,32),(59741,1,3,36),(18271,0,2,32),(18272,0,4,32),(18273,0,6,32),(18135,1,1,127),(18136,1,2,127),(818136,1,3,127),(33186,1,1,127),(33190,1,2,127)]:
 r=records[str(id)]['fields'];assert r[71+slot]==6 and r[95+slot]==79 and r[80+slot]+1==amount and r[110+slot]==mask
 scalar_tests.append('{p.effects.clear();AuraEffect bonus{'+str(id)+','+str(slot)+',79,'+str(mask)+','+str(amount)+',{}};p.effects[79]={&bonus};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u})for(int kind:{0,1}){SpellInfo spell;spell.School=school;float expected=(school&'+str(mask)+')?1.f+'+str(amount)+'/100.f:1.f;assert(close(p.damage(&spell,kind),expected));}p.effects.clear();SpellInfo spell;assert(p.damage(&spell,0)==1.f);}')
for id,amount in [(33186,1),(33190,2)]:
 r=records[str(id)]['fields'];assert r[97]==136 and r[82]+1==amount and r[112]==34

metadata=json.loads((scope/'pact-configured-metadata.json').read_text());assert metadata['aura']==79 and metadata['amount']==5 and metadata['school']==126 and metadata['native_guard_and_branch_executed']
pact_tests='{AuraEffect pact{48093,0,79,126,5,{}};Unit demon;demon.owner=&p;for(Unit*recipient:{static_cast<Unit*>(&p),&demon}){recipient->effects.clear();recipient->effects[79]={&pact};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,36u,126u})for(int kind:{0,1}){SpellInfo spell;spell.School=school;assert(close(recipient->damage(&spell,kind),(school&126)?1.05f:1.f));}recipient->effects.clear();SpellInfo spell;assert(recipient->damage(&spell,0)==1.f);}p.effects.clear();}'
harvest_tests=''
for id,mask in [(86395,126),(886395,127)]:
 harvest_tests+='{AuraEffect bonus{'+str(id)+',0,79,'+str(mask)+',15,{}};Unit demon;demon.owner=&p;for(Unit*recipient:{static_cast<Unit*>(&p),&demon}){recipient->effects.clear();recipient->effects[79]={&bonus};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,36u,126u})for(int kind:{0,1}){SpellInfo spell;spell.School=school;assert(close(recipient->damage(&spell,kind),(school&'+str(mask)+')?1.15f:1.f));}recipient->effects.clear();SpellInfo spell;assert(recipient->damage(&spell,0)==1.f);}p.effects.clear();}'
harvest_stack_tests=r"""
 for(unsigned similarId:{12042u,809890u,804035u,19574u,31884u,984325u,992391u,277875u})
 for(int similarAmount:{0,5,15,20,40})
 for(bool enabled:{false,true})
 for(bool petRecipient:{false,true})
 {
  p.effects.clear();Unit demon;demon.owner=&p;Unit*recipient=petRecipient?&demon:static_cast<Unit*>(&p);
  AscensionFreePick::enabled=enabled;
  AuraEffect harvest{petRecipient?886395u:86395u,0,79,127,15,{}};
  AuraEffect similar{similarId,0,79,127,similarAmount,{}},unrelated{999999,0,79,127,3,{}};
  recipient->effects[79]={&harvest,&similar,&unrelated};
  float expected=(enabled?1.f+std::max(15,similarAmount)/100.f:1.15f*(1.f+similarAmount/100.f))*1.03f;
  assert(close(recipient->GetTotalAuraMultiplier(79),expected));
  recipient->effects[79]={&similar,&unrelated};
  assert(close(recipient->GetTotalAuraMultiplier(79),(1.f+similarAmount/100.f)*1.03f));
  recipient->effects[79]={&harvest,&unrelated};
  assert(close(recipient->GetTotalAuraMultiplier(79),1.15f*1.03f));
 }
 AscensionFreePick::enabled=true;p.effects.clear();
"""
code=r''' 
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using DamageEffectType=int;using AuraStateType=unsigned;using WeaponAttackType=unsigned;using BaseModGroup=unsigned;using AuraType=unsigned;using SpellGroup=unsigned;
enum{SPELL_ATTR3_IGNORE_CASTER_MODIFIERS=0x20000000,SPELL_AURA_MOD_HEALING_DONE_PERCENT=136,SPELL_AURA_ASCENSION_MOD_HEALING_DONE_VERSUS_AURASTATE=401,SPELL_AURA_OVERRIDE_CLASS_SCRIPTS=112,SPELL_AURA_PERIODIC_HEAL=8,SPELL_AURA_DUMMY=4,SPELLFAMILY_GENERIC=0,SPELLFAMILY_POTION=13,SPELLFAMILY_PRIEST=6,SPELLFAMILY_DRUID=7,SPELLFAMILY_SHAMAN=11,EFFECT_0=0,SPELL_SCHOOL_MASK_HOLY=2,SPELL_SCHOOL_MASK_SHADOW=32,SPELL_ATTR6_IGNORE_HEALTH_MODIFIERS=0x40000000,BASE_ATTACK=0,OFF_ATTACK=1,RANGED_ATTACK=2,CRIT_PERCENTAGE=0,OFFHAND_CRIT_PERCENTAGE=1,RANGED_CRIT_PERCENTAGE=2,SPELL_AURA_MOD_WEAPON_CRIT_PERCENT=52,SPELL_AURA_NONE=0,SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_SPELL_CRIT_CHANCE_SCHOOL=71,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,DISPEL_ENRAGE=9,SPELL_SCHOOL_NORMAL=0,PLAYER_SPELL_CRIT_PERCENTAGE1=0,SPELL_AURA_MOD_SPELL_CRIT_CHANCE=57,SPELL_AURA_MOD_CRIT_PCT=290,CR_CRIT_SPELL=8,SPELLMOD_DAMAGE_VS_PLAYERS=36,SPELLMOD_DAMAGE_VS_CREATURES=38,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,SPELL_SCHOOL_MASK_NORMAL=1,SPELL_ATTR5_AURA_AFFECTS_NOT_JUST_REQ_EQUIPPED_ITEM=1,DOT=1};
struct Unit;struct Player;struct AuraEffect;
struct SpellInfo {unsigned SpellFamilyName=5,Id=0,Dispel=0,DmgClass=1,School=32,EquippedItemSubClassMask=0;int EquippedItemClass=-1;bool HasAttribute(unsigned)const{return false;}bool ValidateAttribute6SpellDamageMods(Unit const*,AuraEffect const*,bool)const{return true;}unsigned GetSchoolMask()const{return School;}};
struct AuraEffect {unsigned id=0,index=0,type=0,misc=0;int amount=0;SpellInfo info;bool IsAffectedOnSpell(SpellInfo const*)const{return false;}unsigned GetAuraType()const{return type;}unsigned GetId()const{return id;}unsigned GetEffIndex()const{return index;}unsigned GetMiscValue()const{return misc;}int GetAmount()const{return amount;}SpellInfo const*GetSpellInfo()const{return &info;}};
template<class T,class U>void AddPct(T&value,U amount){value+=value*amount/100;}
struct Manager {unsigned GetSpellTwinSource(unsigned id){return id;}bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,unsigned,unsigned,int,std::map<SpellGroup,int>&){return false;}}manager,*sSpellMgr=&manager;
struct Unit {bool IsCreature()const{return false;}bool IsTotem()const{return false;}Unit*GetOwner()const{return nullptr;}bool HasAuraState(unsigned)const{return false;}bool HealthBelowPct(unsigned)const{return false;}AuraEffect*GetAuraEffect(unsigned,unsigned)const{return nullptr;}AuraEffect*GetAuraEffect(unsigned,unsigned,unsigned,unsigned,unsigned)const{return nullptr;}AuraEffect*GetAuraEffectOfRankedSpellOrTwin(unsigned,unsigned)const{return nullptr;}AuraEffect*GetDummyAuraEffect(unsigned,unsigned,unsigned)const{return nullptr;}float SpellPctHealingModsDone(Unit*,SpellInfo const*,DamageEffectType,bool);using AuraEffectList=std::vector<AuraEffect const*>;std::map<unsigned,AuraEffectList> effects;bool controlled=false;Player*owner=nullptr;bool IsControlledByPlayer()const{return controlled;}bool HasAura(unsigned id)const{for(auto const&[type,list]:effects)for(auto*effect:list)if(effect->GetId()==id)return true;return false;}Unit const*GetCharmerOrOwner()const;virtual Player const*ToPlayer()const{return nullptr;}Player*GetSpellModOwner()const{return owner;}AuraEffectList const&GetAuraEffectsByType(unsigned type)const{static AuraEffectList const empty;auto i=effects.find(type);return i==effects.end()?empty:i->second;}int32 GetTotalAuraModifier(AuraType,std::function<bool(AuraEffect const*)>const&)const;int32 GetTotalAuraModifier(AuraType,AuraType,std::function<bool(AuraEffect const*)>const&)const;float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const& = [](AuraEffect const*){return true;})const;int32 GetTotalAuraModifierByMiscMask(AuraType,uint32)const;float GetTotalAuraMultiplierByMiscMask(AuraType,uint32)const;void ApplyAscensionVictimDamageMods(SpellInfo const*,Unit const*,float&)const;float damage(SpellInfo const*,int)const;};
struct Player:Unit {std::array<float,7>crit{};unsigned routed=0,spell=0;Player const*ToPlayer()const override{return this;}float GetSpellCritFromIntellect(){return 12;}using Unit::GetTotalAuraModifier;int GetTotalAuraModifier(unsigned a,unsigned b){return Unit::GetTotalAuraModifier(a,b,[](AuraEffect const*){return true;});}std::array<float,3>weapon{};void UpdateWeaponDependentCritAuras(unsigned);void SetBaseModFlatValue(unsigned i,float amount){weapon.at(i)=amount;}bool CheckAttackFitToAuraRequirement(unsigned,AuraEffect const* effect){return effect->info.EquippedItemClass==-1;}float GetRatingBonusValue(unsigned){return 3;}void SetFloatValue(unsigned index,float value){crit.at(index)=value;}void UpdateSpellCritChance(uint32);bool HasItemFitToSpellRequirements(SpellInfo const*)const{return false;}void ApplySpellMod(unsigned id,unsigned op,float&){routed=op;spell=id;}};
Unit const*Unit::GetCharmerOrOwner()const{return owner;}
namespace AscensionFreePick{bool enabled=true;bool Applies(Player const*p){return p&&enabled;}}
namespace Area52WrathPetEffects{bool IsOwnedArea52Pet(Unit const*){return false;}}
int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
#define ABORT() assert(false)
@FUNCTIONS@
float Unit::damage(SpellInfo const*spellProto,int damagetype)const{@ELIGIBILITY@ return GetTotalAuraMultiplier(SPELL_AURA_MOD_DAMAGE_PERCENT_DONE,damagePercentEligible);}
bool close(float a,float b){return std::abs(a-b)<.00001;}
int main(){
 Player p;
 @SCALARS@
 AuraEffect crit{977715,0,71,32,0,{}},pure{977715,1,79,32,0,{}},shadow{84541,1,79,32,1,{}},physical{84541,0,79,1,1,{}};
 for(unsigned stacks=0;stacks<=10;++stacks){p.effects.clear();crit.amount=pure.amount=int(stacks);if(stacks){p.effects[71]={&crit};p.effects[79]={&pure};}p.effects[79].push_back(&shadow);p.effects[79].push_back(&physical);
  for(unsigned school=0;school<7;++school){p.UpdateSpellCritChance(school);assert(close(p.crit[school],school?15.f+(school==5?stacks:0):0.f));}
  for(unsigned mask:{1u,4u,8u,16u,32u,64u})for(int kind:{0,1}){SpellInfo spell;spell.School=mask;float expected=mask==32?(1.f+stacks/100.f)*1.01f:mask==1?1.01f:1.f;assert(close(p.damage(&spell,kind),expected));}
 }

 for(unsigned rank=1;rank<=3;++rank){p.effects.clear();AuraEffect crit{rank==1?11232u:rank==2?12500u:12501u,1,71,126,int(rank),{}};p.effects[71]={&crit};for(unsigned school=0;school<7;++school){p.UpdateSpellCritChance(school);assert(p.crit[school]==(school?15+rank:0));}for(unsigned attack=0;attack<3;++attack){p.UpdateWeaponDependentCritAuras(attack);assert(p.weapon[attack]==0);}}
 for(unsigned rank=1;rank<=3;++rank){p.effects.clear();AuraEffect spellCrit{34935,1,57,0,int(rank),{}},weaponCrit{34935,2,52,0,int(rank),{}};p.effects[57]={&spellCrit};p.effects[52]={&weaponCrit};for(unsigned school=1;school<7;++school){p.UpdateSpellCritChance(school);assert(p.crit[school]==15+rank);}for(unsigned attack=0;attack<3;++attack){p.UpdateWeaponDependentCritAuras(attack);assert(p.weapon[attack]==rank);}p.effects.clear();for(unsigned attack=0;attack<3;++attack){p.UpdateWeaponDependentCritAuras(attack);assert(!p.weapon[attack]);}}

 for(unsigned rank=1;rank<=2;++rank){p.effects.clear();AuraEffect bonus{rank==1?33186u:33190u,2,136,34,int(rank),{}};p.effects[136]={&bonus};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u})for(int kind:{0,1}){SpellInfo heal;heal.School=school;float actual=p.SpellPctHealingModsDone(nullptr,&heal,kind,true);float expected=(school&34)?1.f+rank/100.f:1.f;if(!close(actual,expected))std::fprintf(stderr,"Focused Power rank%u school%u expected%f actual%f\n",rank,school,expected,actual);assert(close(actual,expected));assert(p.SpellPctHealingModsDone(nullptr,&heal,kind,false)==1.f);}p.effects.clear();}

 for(unsigned id:{33186u,33190u,33142u,33145u,33146u,99999u})for(bool area:{false,true}){p.effects.clear();AscensionFreePick::enabled=area;AuraEffect bonus{id,2,136,34,2,{}};p.effects[136]={&bonus};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,34u}){SpellInfo heal;heal.School=school;bool eligible=!area||id==99999||((id==33186||id==33190)?bool(school&34):bool(school&2));assert(close(p.SpellPctHealingModsDone(nullptr,&heal,0,true),eligible?1.02f:1.f));}}
 AscensionFreePick::enabled=true;
 p.effects.clear();for(unsigned school=1;school<7;++school){p.UpdateSpellCritChance(school);assert(p.crit[school]==15);}SpellInfo sb;assert(p.damage(&sb,0)==1);
 Unit caster,victim;caster.owner=&p;float value=100;caster.ApplyAscensionVictimDamageMods(&sb,&victim,value);assert(p.routed==38&&p.spell==sb.Id);victim.controlled=true;p.routed=0;caster.ApplyAscensionVictimDamageMods(&sb,&victim,value);assert(p.routed==36);p.routed=0;caster.ApplyAscensionVictimDamageMods(nullptr,&victim,value);assert(!p.routed);caster.ApplyAscensionVictimDamageMods(&sb,nullptr,value);assert(!p.routed);caster.owner=nullptr;caster.ApplyAscensionVictimDamageMods(&sb,&victim,value);assert(!p.routed);
}
'''.replace('@FUNCTIONS@',functions).replace('@ELIGIBILITY@',eligibility).replace('@SCALARS@',''.join(scalar_tests)+pact_tests+harvest_tests+harvest_stack_tests)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-parameter',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native school aura aggregators and UpdateSpellCritChance: Pure0..10stacks adds exact Shadow crit percentage points and multiplicative damage, FromShadows Physical/Shadow1%, other schools excluded, direct/DOT and removal; actual damage-percent eligibility block; whole victim-damage dispatcher selects38NPC/36playercontrolled with null/noowner controls. Unrelated same-effect groups/pet/custom hooks neutral; actual data masks and item requirements asserted; arithmetic/target admission separately qualified.')

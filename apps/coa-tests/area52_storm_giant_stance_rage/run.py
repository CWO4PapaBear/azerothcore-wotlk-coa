
from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();native=block(unit,'uint32 Unit::CalcArmorReducedDamage(')
headers=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/coa/AscensionConditionalCombat.h').read_text()
names=set(re.findall(r'\b(?:SPELL_AURA_[A-Z0-9_]+|SPELL_SCHOOL_MASK_[A-Z0-9_]+|CLASS_[A-Z0-9_]+|CR_ARMOR_PENETRATION|SPELLMOD_IGNORE_ARMOR|ASCENSION_CONDITIONAL_IGNORE_ARMOR|EFFECT_0)\b',native))
constants={}
for name in names:
 match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',headers)
 if match:constants[name]=int(match[1],0)
assert constants['SPELL_AURA_MOD_ARMOR_PENETRATION_PCT']==280
records=json.loads((scope/'dependency-records.json').read_text());r=records['2457']['fields'];assert r[96]==280 and r[81]+r[75]==10
code=r"""
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <optional>
#include <vector>
using uint8=uint8_t;using uint32=uint32_t;using int32=int32_t;using AuraType=int;using WeaponAttackType=int;
@CONSTANTS@
constexpr int SPELLMOD_IGNORE_ARMOR=0,ASCENSION_CONDITIONAL_IGNORE_ARMOR=0,EFFECT_0=0,CR_ARMOR_PENETRATION=0,EFFECT_1=1,SPELL_SCHOOL_MASK_NORMAL=1,SPELL_SCHOOL_MASK_FIRE=4;
struct flag96{uint32 x=0,y=0,z=0;flag96(uint32 a=0,uint32 b=0,uint32 c=0):x(a),y(b),z(c){}explicit operator bool()const{return x||y||z;}flag96 operator&(flag96 v)const{return {x&v.x,y&v.y,z&v.z};}};
struct SpellInfo{uint32 Id=0,SpellFamilyName=0,school=1;int EquippedItemClass=-1;flag96 SpellFamilyFlags;struct Effect{flag96 SpellClassMask;}Effects[3];uint32 GetSchoolMask()const{return school;}};
struct AuraEffect{SpellInfo const*info;int amount=10,misc=0;uint32 caster=1;SpellInfo const*GetSpellInfo()const{return info;}int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetEffIndex()const{return 0;}bool IsAffectedOnSpell(SpellInfo const*spell)const{return spell&&info->SpellFamilyName==spell->SpellFamilyName;}bool HasSpellClassMask()const{return bool(info->Effects[0].SpellClassMask);}uint32 GetCasterGUID()const{return caster;}};
struct Creature;struct Player;struct Pet;
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList penetration,ignore;float armor=10000;uint32 level=80,guid=1;bool player=false;virtual~Unit()=default;virtual Player*ToPlayer()const{return nullptr;}Creature const*ToCreature()const{return nullptr;}uint32 GetArmor()const{return uint32(armor);}uint32 getClass()const{return 10;}uint32 GetGUID()const{return guid;}bool IsPlayer()const{return player;}bool IsPet()const{return false;}uint32 getLevelForTarget(Unit const*)const{return level;}Player*GetCharmerOrOwnerPlayerOrPlayerItself()const{return ToPlayer();}Player*GetSpellModOwner()const{return nullptr;}int32 GetTotalAuraModifierByMiscMask(int,int)const{return 0;}AuraEffectList const&GetAuraEffectsByType(int)const{static AuraEffectList empty;return empty;}template<class F>int32 GetTotalAuraModifier(int type,F filter)const{int32 result=0;auto const&list=type==SPELL_AURA_MOD_ARMOR_PENETRATION_PCT?penetration:ignore;for(auto*effect:list)if(filter(effect))result+=effect->GetAmount();return result;}int GetAscensionConditionalCombatModifier(Unit const*,SpellInfo const*,int)const{return 0;}bool HasAura(uint32)const{return false;}AuraEffect const*GetAuraEffect(uint32,uint32,uint32=0)const{return nullptr;}static uint32 CalcArmorReducedDamage(Unit const*,Unit const*,uint32,SpellInfo const*,uint8,WeaponAttackType);};
struct Creature:Unit{};struct Player:Unit{float rating=0;bool itemFits=true;Player(){player=true;}Player*ToPlayer()const override{return const_cast<Player*>(this);}void ApplySpellMod(uint32,int,float&){}float GetRatingBonusValue(int)const{return rating;}bool HasItemFitToSpellRequirements(SpellInfo const*)const{return itemFits;}};struct Pet:Unit{Player const*GetOwner()const{return nullptr;}};
bool IsClassicPlusCombat(Unit const*,Unit const*){return false;}uint8 ShownCombatLevel(Unit const*unit,Unit const*){return uint8(unit->level);}
namespace LocalLevelScaling{std::optional<uint32>ViewArmorFor(Player*,Creature const*){return {};}}
namespace ClassicPlusCombat{float ArmorConstant(uint32){assert(false);return 0;}}
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100.f;}template<class A,class B>auto AddPct(A a,B b){return a+CalculatePct(a,b);}
@NATIVE@
uint32 Reference(float armor,uint32 attackerLevel,uint32 victimLevel,float pen,uint32 damage){
 double targetConstant=victimLevel<60?400.+85.*victimLevel:400.+85.*victimLevel+382.5*(victimLevel-59);
 double removable=std::min((double(armor)+targetConstant)/3.,double(armor));double after=std::max(0.,double(armor)-std::min(removable*pen/100.,removable));
 double effectiveLevel=attackerLevel>59?attackerLevel+4.5*(attackerLevel-59):attackerLevel;double c=85.*effectiveLevel+400.;double reduction=std::clamp(after/(after+c),0.,.75);return uint32(std::ceil(damage*(1.-reduction)));
}
int main(){
 SpellInfo stance;stance.Id=2457;AuraEffect battle{&stance,10,0,1};SpellInfo physical;physical.school=1;Player attacker;Unit victim;
 for(uint32 attackLevel:{1u,59u,60u,80u})for(uint32 victimLevel:{1u,59u,60u,80u})for(float armor:{0.f,100.f,1000.f,10000.f,100000.f})for(uint32 damage:{0u,1u,100u,1000u,100000u}){
  attacker.level=attackLevel;victim.level=victimLevel;victim.armor=armor;
  for(float rating:{0.f,25.f,100.f,150.f}){attacker.rating=rating;for(bool active:{false,true}){attacker.penetration=active?Unit::AuraEffectList{&battle}:Unit::AuraEffectList{};uint32 got=Unit::CalcArmorReducedDamage(&attacker,&victim,damage,&physical,80,0);uint32 expected=Reference(armor,attackLevel,victimLevel,rating+(active?10:0),damage);assert(std::abs(int64_t(got)-int64_t(expected))<=1);assert(got<=damage);if(damage)assert(got>=uint32(std::ceil(damage*.25)));}}
 }
 attacker.level=victim.level=80;victim.armor=10000;attacker.rating=0;attacker.penetration.clear();uint32 baseline=Unit::CalcArmorReducedDamage(&attacker,&victim,1000,&physical,80,0);attacker.penetration={&battle};uint32 stanced=Unit::CalcArmorReducedDamage(&attacker,&victim,1000,&physical,80,0);assert(baseline==604&&stanced==625);attacker.penetration.clear();assert(Unit::CalcArmorReducedDamage(&attacker,&victim,1000,&physical,80,0)==baseline);
 attacker.penetration={&battle};stance.EquippedItemClass=2;attacker.itemFits=false;assert(Unit::CalcArmorReducedDamage(&attacker,&victim,1000,&physical,80,0)==baseline);attacker.itemFits=true;assert(Unit::CalcArmorReducedDamage(&attacker,&victim,1000,&physical,80,0)==stanced);
 assert(Unit::CalcArmorReducedDamage(nullptr,&victim,1000,&physical,80,0)==baseline);
}
"""
for name in ['SPELLMOD_IGNORE_ARMOR','ASCENSION_CONDITIONAL_IGNORE_ARMOR','EFFECT_0','CR_ARMOR_PENETRATION']:constants.pop(name,None)
code=code.replace('@CONSTANTS@',''.join('constexpr uint32 '+name+'='+str(value)+';\n' for name,value in constants.items())).replace('@NATIVE@',native)

aura=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();shape=block(aura,'void AuraEffect::HandleAuraModShapeshift(');start=shape.rindex('case FORM_BATTLESTANCE:');end=shape.index('            default:',start);rage=shape[start:end]
boost=block(aura,'void AuraEffect::HandleShapeshiftBoosts(');start=boost.index('case FORM_BATTLESTANCE:');end=boost.index('        case FORM_MOONKIN:',start);boost=boost[start:end]
new=r"""
namespace StanceRageFixture{
constexpr int FORM_BATTLESTANCE=17,FORM_DEFENSIVESTANCE=18,FORM_BERSERKERSTANCE=19,PLAYERSPELL_REMOVED=2,SPELLFAMILY_WARRIOR=4,POWER_RAGE=1;
struct SpellInfo{int SpellFamilyName=4,SpellIconID=139,amount=10;};struct AuraEffect{int GetAmount()const{return 10;}};
struct Entry{int State=0;bool current=true;bool IsInSpec(int)const{return current;}};using PlayerSpellMap=std::map<uint32,Entry*>;using PlayerTalentMap=PlayerSpellMap;
struct Player{bool area52=true;uint32 rage=1000;int writes=0;PlayerSpellMap spells,talents;Player*ToPlayer(){return this;}bool IsPlayer()const{return true;}int GetActiveSpec()const{return 0;}PlayerSpellMap const&GetSpellMap()const{return spells;}PlayerTalentMap const&GetTalentMap()const{return talents;}AuraEffect const*IsScriptOverriden(SpellInfo const*,int)const{return nullptr;}int CalculateSpellDamage(Player*,SpellInfo const*info,int)const{return info->amount;}uint32 GetPower(int)const{return rage;}void SetPower(int,uint32 value){rage=value;++writes;}};
namespace AscensionFreePick{bool Applies(Player const*player){return player&&player->area52;}}
struct Manager{std::map<uint32,SpellInfo>rows;SpellInfo const*GetSpellInfo(uint32 id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
void Change(int form,Player*target){SpellInfo const*m_spellInfo=nullptr;switch(form){@RAGE@default:break;}}
uint32 Boost(int form){uint32 spellId=0;switch(form){@BOOST@default:break;}return spellId;}
void Check(){
 assert(Boost(17)==21156&&Boost(18)==7376&&Boost(19)==7381&&Boost(0)==0);
 Entry saved;manager.rows[1]={4,139,10};manager.rows[2]={4,139,15};
 for(int form:{17,18,19})for(uint32 initial:{0u,1u,100u,250u,1000u})for(int sources:{0,1,2}){
  Player player;player.rage=initial;if(sources>=1)player.spells[1]=&saved;if(sources==2)player.talents[2]=&saved;
  for(int cycle=0;cycle<20;++cycle){Change(form,&player);}assert(player.rage==initial&&player.writes==0);
  player.area52=false;Change(form,&player);assert(player.rage==std::min(initial,uint32(sources==0?0:sources==1?100:250)));
 }
 Player other;other.area52=false;Entry removed;removed.State=PLAYERSPELL_REMOVED;Entry foreign;foreign.current=false;other.spells[1]=&removed;other.talents[2]=&foreign;Change(17,&other);assert(other.rage==0);
}
}
""".replace('@RAGE@',rage).replace('@BOOST@',boost)
pos=code.index('int main()');code=code[:pos]+new+code[pos:];code=code.replace('int main(){','int main(){StanceRageFixture::Check();',1).replace('#include <functional>','#include <functional>\n#include <map>')

with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native CalcArmorReducedDamage:3200 armor/level/damage/rating/stance combinations versus independent double precision reference within1damage float rounding;10%BattleStance10karmor/level80/1000damage604->625, remove restores604, item requirements/null attacker/75%mitigation and100%penetrationcaps. Armor/stat/aura ownership aggregation, shown-level/scaling and unrelated class hooks adapters; class10 player path tested, no pet/classic/gameplay transport claim.')

print('PASS exact native stance boost selection and complete rage retention branch:3stances/5ragelevels/0-2passives/20cycles retain allrage on Area52 with no writes; otherrealm clamps0/10/25rage, removed/foreignspec sources ignored. Existing fullnativearmor matrix retained. Player maps/owner capability and field storage adapters; boost cast/removal and shape-owned aura transport separate.')

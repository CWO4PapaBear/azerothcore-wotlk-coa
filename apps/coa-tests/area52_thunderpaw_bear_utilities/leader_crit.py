from pathlib import Path
import json,subprocess,tempfile,re
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
r=json.loads((here/'records.json').read_text())['24932']['fields'];assert r[95]==52 and r[80]+r[74]==5 and r[68]==0xffffffff

def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
a=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();p=(root/'src/server/game/Entities/Player/Player.cpp').read_text();stats=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text()
code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <vector>
using uint8=std::uint8_t;using uint16=std::uint16_t;using int32=int;using WeaponAttackType=unsigned;using BaseModGroup=int;using BaseModType=int;using CombatRating=unsigned;
constexpr unsigned BASE_ATTACK=0,OFF_ATTACK=1,RANGED_ATTACK=2,MAX_ATTACK=3,PLAYER_CRIT_PERCENTAGE=0,PLAYER_OFFHAND_CRIT_PERCENTAGE=1,PLAYER_RANGED_CRIT_PERCENTAGE=2,CR_CRIT_MELEE=0,CR_CRIT_RANGED=1,SPELL_AURA_MOD_WEAPON_CRIT_PERCENT=52,SPELL_AURA_MOD_CRIT_PCT=290,SPELL_AURA_ASCENSION_MOD_CRIT_CHANCE=344,SPELL_SCHOOL_MASK_NORMAL=1;
constexpr int CRIT_PERCENTAGE=0,OFFHAND_CRIT_PERCENTAGE=1,RANGED_CRIT_PERCENTAGE=2,SHIELD_BLOCK_VALUE=3,BASEMOD_END=4,FLAT_MOD=0,PCT_MOD=1;
@MODES@;
#define ABORT() assert(false)
#define LOG_ERROR(...) ((void)0)
struct Config{template<class T>T GetOption(char const*,T value){return value;}}config;auto*sConfigMgr=&config;
struct SpellInfo{int EquippedItemClass=-1;};struct Player;struct AuraApplication{Player*target;Player*GetTarget()const{return target;}};
struct AuraEffect{SpellInfo info{};unsigned id=24932,type=52;int amount=5;unsigned GetId()const{return id;}unsigned GetAuraType()const{return type;}int GetAmount()const{return amount;}SpellInfo const*GetSpellInfo()const{return &info;}void HandleAuraModWeaponCritPercent(AuraApplication const*,uint8,bool)const;};
struct Item{bool IsFitToSpellRequirements(SpellInfo const*){return false;}};
struct Player{bool player=true,area=true;float m_auraBaseFlatMod[4]{},m_auraBasePctMod[4]{1.25f,1.25f,1.25f,0},result[3]{};unsigned skill=400,writes=0;std::vector<AuraEffect const*>auras{};Player*ToPlayer(){return player?this:nullptr;}bool CanModifyStats(){return true;}Item*GetWeaponForAttack(unsigned,bool)const{return nullptr;}bool CheckAttackFitToAuraRequirement(WeaponAttackType,AuraEffect const*)const;template<class P>int GetTotalAuraModifier(unsigned type,unsigned other,P pred){int sum=0;for(auto*effect:auras)if((effect->type==type||effect->type==other)&&pred(effect))sum+=effect->amount;return sum;}template<class P>int GetTotalAuraModifier(unsigned type,P pred){int sum=0;for(auto*effect:auras)if(effect->type==type&&pred(effect))sum+=effect->amount;return sum;}int GetTotalAuraModifierByMiscMask(unsigned,unsigned){return 0;}bool HasAura(unsigned){return false;}float GetRatingBonusValue(unsigned){return 3;}unsigned GetWeaponSkillValue(unsigned){return skill;}unsigned GetMaxSkillValueForLevel(){return 400;}void SetStatFloatValue(unsigned index,float n){result[index]=n;++writes;}void UpdateShieldBlockValue(){assert(false);}void SetBaseModFlatValue(BaseModGroup,float);float GetBaseModValue(BaseModGroup,BaseModType)const;void UpdateBaseModGroup(BaseModGroup);void UpdateCritPercentage(WeaponAttackType);void UpdateWeaponDependentCritAuras(WeaponAttackType);void UpdateAllWeaponDependentCritAuras();};
namespace AscensionFreePick{bool Applies(Player const*p){return p&&p->area;}}
@FIT@
@GET@
@SET@
@GROUP@
@CRIT@
@WEAPON@
@ALL@
@AURA@
int main(){Player player;AuraEffect leader;AuraApplication application{&player};for(bool area:{false,true}){player.area=area;player.auras.clear();player.UpdateAllWeaponDependentCritAuras();player.UpdateCritPercentage(0);player.UpdateCritPercentage(1);player.UpdateCritPercentage(2);float before[3];for(unsigned i=0;i<3;++i)before[i]=player.result[i];player.auras={&leader};leader.HandleAuraModWeaponCritPercent(&application,AURA_EFFECT_HANDLE_REAL,true);for(unsigned i=0;i<3;++i)assert(std::abs(player.result[i]-before[i]-5)<.0001f);auto writes=player.writes;leader.HandleAuraModWeaponCritPercent(&application,AURA_EFFECT_HANDLE_REAL,true);assert(player.writes==writes);leader.HandleAuraModWeaponCritPercent(&application,AURA_EFFECT_HANDLE_STAT,true);assert(player.writes==writes);player.auras.clear();leader.HandleAuraModWeaponCritPercent(&application,AURA_EFFECT_HANDLE_REAL,false);for(unsigned i=0;i<3;++i)assert(std::abs(player.result[i]-before[i])<.0001f);}player.auras={&leader};auto writes=player.writes;leader.HandleAuraModWeaponCritPercent(&application,0,true);assert(player.writes==writes);player.player=false;leader.HandleAuraModWeaponCritPercent(&application,AURA_EFFECT_HANDLE_REAL,true);assert(player.writes==writes);player.player=true;leader.info.EquippedItemClass=2;leader.HandleAuraModWeaponCritPercent(&application,AURA_EFFECT_HANDLE_REAL,true);for(float crit:player.result)assert(std::abs(crit-4.25f)<.0001f);}
'''
for key,value in [('MODES',block((root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text(),'enum AuraEffectHandleModes')),('FIT',block(p,'bool Player::CheckAttackFitToAuraRequirement(')),('GET',block(p,'float Player::GetBaseModValue(')),('SET',block(p,'void Player::SetBaseModFlatValue(')),('GROUP',block(p,'void Player::UpdateBaseModGroup(')),('CRIT',block(stats,'void Player::UpdateCritPercentage(')),('WEAPON',block(p,'void Player::UpdateWeaponDependentCritAuras(')),('ALL',block(p,'void Player::UpdateAllWeaponDependentCritAuras()')),('AURA',block(a,'void AuraEffect::HandleAuraModWeaponCritPercent('))]:code=code.replace('@'+key+'@',value)
native_enums=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
for name in ['SPELL_AURA_MOD_WEAPON_CRIT_PERCENT','SPELL_AURA_MOD_CRIT_PCT','SPELL_AURA_ASCENSION_MOD_CRIT_CHANCE']:
 value=int(re.search(r'\b'+name+r'\s*=\s*(\d+)',native_enums).group(1));code=re.sub(r'\b'+name+r'=\d+',name+'='+str(value),code)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Leader24932 aura52→allweaponcritupdate→nativeweaponfit→flatsetter/groupdispatch→completeUpdateCritPercentage: actual5percentagepoints mainhand/offhand/ranged, removal/idempotence/mode/NPC/stock preserved. Aura enumeration and flat/rating/agility/skill baseline storage are explicit adapters; native final calculation executes, party radius and feral owner buff lifetime coveredseparateform/target paths.')

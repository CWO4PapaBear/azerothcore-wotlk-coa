#include <algorithm>
#include <array>
#include <cassert>
#include <map>
#include <vector>
#include <iostream>
#include <fstream>
#include <cstdlib>
using uint32=unsigned;using uint8=unsigned char;using int32=int;using AuraType=int;
@CONSTANTS@
struct flag96 {std::array<unsigned,3>v{};flag96()=default;flag96(unsigned a,unsigned b,unsigned c):v{a,b,c}{}operator bool()const{return v[0]||v[1]||v[2];}unsigned operator[](unsigned i)const{return v[i];}friend bool operator&(flag96 const&a,flag96 const&b){return(a.v[0]&b.v[0])||(a.v[1]&b.v[1])||(a.v[2]&b.v[2]);}};
struct Effect{int Effect=0,ApplyAuraName=0,Amplitude=3000;flag96 SpellClassMask;};
struct SpellInfo{unsigned Id=0,SpellFamilyName=0;int nativeDuration=18000;flag96 SpellFamilyFlags;Effect Effects[3];int DmgClass=0,SchoolMask=32,ManaPerSecond=0,ManaPerSecondPerLevel=0;uint32 attr2=0,attr5=0;bool attr=false;bool IsAffected(unsigned,flag96 const&)const;bool HasAttribute(int flag)const{if (flag==SPELL_ATTR5_EXTRA_INITIAL_PERIOD||flag==SPELL_ATTR5_SPELL_HASTE_AFFECTS_PERIODIC)return attr5&flag;if (flag==SPELL_ATTR2_NO_TARGET_PER_SECOND_COST)return attr2&flag;return false;}int GetSchoolMask()const{return SchoolMask;}int GetMaxDuration()const{return nativeDuration;}};
struct AuraEffect;struct Player;struct Item{struct Template{int InventoryType=0;} t;Template*GetTemplate(){return &t;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect*>;AuraEffectList haste,crit;Player*owner=nullptr;float speed=.8f,taken=0,m_modAttackSpeedPct[1]{.8f};Player*GetSpellModOwner()const{return owner;}Player*ToPlayer()const{return owner;}AuraEffectList const&GetAuraEffectsByType(int t)const{return t==316?haste:crit;}bool HasAuraTypeWithAffectMask(AuraType,SpellInfo const*)const;bool HasDurationShorteningPeriodicHaste(SpellInfo const*)const;float GetPeriodicHasteMultiplier(SpellInfo const*)const;float GetFloatValue(int)const{return speed;}bool IsTotem()const{return false;}bool IsCreature()const{return false;}Player*GetCharmerOrOwnerPlayerOrPlayerItself()const{return nullptr;}float GetUnitCriticalChance(int,Unit const*)const{return 25;}AuraEffect*GetAuraEffect(int,int)const{return nullptr;}float SpellTakenCritChance(Unit const*,SpellInfo const*,int,float c,int,bool)const{return c+taken;}};
struct Player:Unit{unsigned GetGUID()const{return 1;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{return id==root;}Player(){owner=this;}template<class T>void ApplySpellMod(unsigned,int,T&){}float SpellDoneCritChance(Unit const*,SpellInfo const*,int,int,bool)const{return 25;}bool HasAura(int)const{return false;}Item*GetWeaponForAttack(int,bool)const{return nullptr;}};
namespace AscensionFreePick{bool enabled=false;bool Applies(Player const*p){return p&&enabled;}}
namespace Area52Holy{bool DamagingSpell(SpellInfo const*){return false;}}
struct Aura{unsigned GetType()const{return UNIT_AURA_TYPE;}Unit*GetUnitOwner()const{return caster;}SpellInfo const*m_spellInfo;Unit*caster;int duration=18000,maxDuration=18000,m_timeCla=0;AuraEffect*m_effects[3]{};Unit*GetCaster(){return caster;}void CallScriptEffectCalcPeriodicHandlers(AuraEffect*,bool&,int&){}int GetDuration()const{return duration;}int GetMaxDuration()const{return maxDuration;}void SetDuration(int x){duration=x;}void SetMaxDuration(int x){maxDuration=x;}bool IsPassive()const{return false;}void RefreshDuration(bool);};
struct AuraEffect{SpellInfo const*m_spellInfo;unsigned m_effIndex;Aura*base;int m_amplitude=0,m_periodicTimer=777;unsigned m_tickNumber=0;bool m_isPeriodic=false;int GetAuraType()const{return m_spellInfo->Effects[m_effIndex].ApplyAuraName;}int GetMiscValue()const{return 0;}int GetAmount()const{return 0;}unsigned GetId()const{return m_spellInfo->Id;}unsigned GetEffIndex()const{return m_effIndex;}unsigned GetCasterGUID()const{return 1;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}Unit*GetCaster()const{return base->caster;}Aura*GetBase()const{return base;}bool IsAffectedOnSpell(SpellInfo const*)const;void CalculatePeriodic(Unit*,bool,bool);float CalcPeriodicCritChance(Unit const*,Unit const*)const;int32 GetTotalTicks()const;void ResetTicks(){m_tickNumber=0;}};
namespace AscensionTaming{int DominationPeriod(Unit*,unsigned,unsigned,int value){return value;}}
namespace Area52TrickShots{bool Owns(Player*){return false;}bool Focused(Player*,SpellInfo const*){return false;}bool Multi(Player*,SpellInfo const*){return false;}}
namespace Area52HunterEpics{bool BeastPeriodicPermission(AuraEffect const*,SpellInfo const*){return false;}bool SpotPermission(AuraEffect const*,SpellInfo const*){return false;}}
namespace Area52BeastCleave{bool PermissionAffectsSpell(AuraEffect const*,SpellInfo const*){return false;}}
namespace Area52WrathPetEffects{bool BloodshedAffectsSpell(AuraEffect const*,SpellInfo const*){return false;}}
@NATIVE@
int main(){std::ofstream receipt(std::getenv("SHADOWSEER_PERIODIC_OUT"));assert(receipt);receipt<<"[";bool comma=false;std::map<unsigned,SpellInfo>spells;@INIT@ @CHANNEL_INIT@
for (bool area:{false,true}){AscensionFreePick::enabled=area;Player player;Unit target;
for (unsigned talent:{17810u,17811u,17812u}){
 Aura parent{&spells[talent],&player};AuraEffect grant{&spells[talent],2,&parent};player.haste.clear();if (spells[talent].Effects[2].Effect==6)player.haste.push_back(&grant);
 for (unsigned id:{172u,6222u,6223u,7648u,11671u,11672u,25311u,27216u,47812u,47813u,997103u,285710u}){assert(spells.count(id));auto&spell=spells[id];Aura dot{&spell,&player};AuraEffect tick{&spell,0,&dot};assert(spell.Effects[0].Amplitude>0);tick.CalculatePeriodic(&player,true,false);int expected=int(spell.Effects[0].Amplitude*(talent==17812?.8f:1.f));assert(tick.m_amplitude==expected);assert(tick.m_periodicTimer==expected);dot.RefreshDuration(true);assert(dot.duration==(talent==17812?14400:18000));assert(dot.duration/tick.m_amplitude==18000/spell.Effects[0].Amplitude);tick.m_periodicTimer=371;tick.CalculatePeriodic(&player,false,false);assert(tick.m_periodicTimer==371);dot.duration=9000;tick.CalculatePeriodic(&player,false,true);assert(tick.m_tickNumber==9000/expected&&tick.m_periodicTimer==9000%expected);
 player.haste.clear();tick.CalculatePeriodic(&player,true,false);dot.RefreshDuration(true);assert(tick.m_amplitude==spell.Effects[0].Amplitude&&dot.duration==18000);if (talent==17812)player.haste.push_back(&grant);
 }
 Aura negative{&spells[27243],&player};AuraEffect no{negative.m_spellInfo,0,&negative};no.CalculatePeriodic(&player,true,false);assert(no.m_amplitude==spells[27243].Effects[0].Amplitude);
}
player.haste.clear();
for (unsigned talent:{58435u,858435u,858436u}){
 Aura parent{&spells[talent],&player};AuraEffect grant{&spells[talent],0,&parent};player.crit.clear();if (spells[talent].Effects[0].Effect==6)player.crit.push_back(&grant);
 for (unsigned id:{172u,6222u,6223u,7648u,11671u,11672u,25311u,27216u,47812u,47813u,997103u,285710u,30108u,30404u,30405u,47841u,47843u,1120u,8288u,8289u,11675u,27217u,47855u,17962u,17964u,47960u,61291u,954963u,954964u,954965u,954966u,954967u}){auto&spell=spells.at(id);Aura dot{&spell,&player};unsigned slot=spell.Effects[0].ApplyAuraName==3?0:1;AuraEffect tick{&spell,slot,&dot};assert(tick.CalcPeriodicCritChance(&player,&target)==(talent==858436?25:0));target.taken=-30;assert(tick.CalcPeriodicCritChance(&player,&target)==0);target.taken=0;player.crit.clear();assert(tick.CalcPeriodicCritChance(&player,&target)==0);if (talent==858436)player.crit.push_back(&grant);assert(tick.CalcPeriodicCritChance(nullptr,&target)==0);auto wrong=spell;wrong.SpellFamilyName=3;Aura wrongAura{&wrong,&player};AuraEffect wrongTick{&wrong,0,&wrongAura};assert(wrongTick.CalcPeriodicCritChance(&player,&target)==0);}
 for (unsigned id:{27243u,47897u,116u}){Aura dot{&spells.at(id),&player};AuraEffect tick{dot.m_spellInfo,0,&dot};assert(tick.CalcPeriodicCritChance(&player,&target)==0);}
}
{
 Aura hasteBase{&spells.at(71167),&player},critBase{&spells.at(49868),&player};AuraEffect haste{hasteBase.m_spellInfo,0,&hasteBase},crit{critBase.m_spellInfo,1,&critBase};
 assert(spells.at(71167).Effects[0].Effect==6&&spells.at(71167).Effects[0].ApplyAuraName==316);assert(spells.at(49868).Effects[1].Effect==6&&spells.at(49868).Effects[1].ApplyAuraName==286);
 for (unsigned id:{589u,2944u,34914u}){auto&spell=spells.at(id);unsigned slot=id==34914?1:0;Aura dot{&spell,&player};AuraEffect tick{&spell,slot,&dot};player.haste={&haste};player.crit={&crit};tick.CalculatePeriodic(&player,true,false);assert(tick.m_amplitude==int(spell.Effects[slot].Amplitude*.8f));dot.RefreshDuration(true);assert(dot.duration==14400);assert(tick.CalcPeriodicCritChance(&player,&target)==25);player.haste.clear();player.crit.clear();tick.CalculatePeriodic(&player,true,false);dot.RefreshDuration(true);assert(tick.m_amplitude==spell.Effects[slot].Amplitude&&dot.duration==18000);assert(tick.CalcPeriodicCritChance(&player,&target)==0);}
 player.haste={&haste};player.crit={&crit};Aura warlock{&spells.at(172),&player};AuraEffect wrong{warlock.m_spellInfo,0,&warlock};assert(!player.HasAuraTypeWithAffectMask(316,warlock.m_spellInfo));assert(wrong.CalcPeriodicCritChance(&player,&target)==0);player.haste.clear();player.crit.clear();
}
{
 Aura hasteBase{&spells.at(71167),&player},critBase{&spells.at(49868),&player};AuraEffect haste{hasteBase.m_spellInfo,0,&hasteBase},crit{critBase.m_spellInfo,1,&critBase};
 for (auto [id,duration]:std::vector<std::pair<unsigned,int>>{@SHADOWRANKS@}){auto spell=spells.at(id);spell.nativeDuration=duration;unsigned slot=spell.Effects[0].ApplyAuraName==3?0:1;Aura dot{&spell,&player};dot.duration=dot.maxDuration=duration;AuraEffect tick{&spell,slot,&dot};player.haste={&haste};player.crit={&crit};tick.CalculatePeriodic(&player,true,false);assert(tick.m_amplitude==int(spell.Effects[slot].Amplitude*.8f));dot.RefreshDuration(true);assert(dot.duration==int(duration*.8f));assert(tick.CalcPeriodicCritChance(&player,&target)==25);player.haste.clear();player.crit.clear();tick.CalculatePeriodic(&player,true,false);dot.RefreshDuration(true);assert(dot.duration==duration&&tick.m_amplitude==spell.Effects[slot].Amplitude);assert(tick.CalcPeriodicCritChance(&player,&target)==0);}
}

player.haste.clear();player.crit.clear();
for (auto values:std::vector<std::array<int,5>>{@CHANNEL_CASES@})for (float speed:{.5f,.8f,1.f,1.2f}){unsigned id=values[0],slot=values[1];auto&spell=spells.at(id);spell.nativeDuration=values[2];player.speed=speed;Aura aura{&spell,&player};aura.duration=aura.maxDuration=values[2];AuraEffect tick{&spell,slot,&aura};aura.m_effects[slot]=&tick;
tick.CalculatePeriodic(&player,true,false);assert(tick.m_isPeriodic&&tick.m_amplitude==int(values[3]*speed)&&tick.m_periodicTimer==tick.m_amplitude);tick.m_tickNumber=2;aura.RefreshDuration(true);assert(aura.duration==int(values[2]*speed)&&aura.maxDuration==aura.duration&&tick.m_tickNumber==0);assert(tick.GetTotalTicks()==values[4]);
if (area){receipt<<(comma?",":"")<<"{\"id\":"<<id<<",\"slot\":"<<slot<<",\"duration\":"<<aura.duration<<",\"amplitude\":"<<tick.m_amplitude<<",\"initial\":false}";comma=true;}
}

{
Aura grantAura{&spells.at(49868),&player};AuraEffect grant{grantAura.m_spellInfo,1,&grantAura};
for (auto pair:std::vector<std::pair<unsigned,unsigned>>{@LEECH_CRIT@}){auto&info=spells.at(pair.first);Aura parent{&info,&player};AuraEffect tick{&info,pair.second,&parent};player.crit.clear();assert(tick.CalcPeriodicCritChance(&player,&target)==0);player.crit={&grant};assert(tick.CalcPeriodicCritChance(&player,&target)==0);assert(tick.CalcPeriodicCritChance(nullptr,&target)==0);player.crit.clear();}
}

player.haste.clear();player.crit.clear();
for (unsigned id:{@DOOM_IDS@})for (float speed:{.5f,.8f,1.f,1.2f})
{
 auto&spell=spells.at(id);spell.nativeDuration=60000;player.speed=speed;Aura aura{&spell,&player};aura.duration=aura.maxDuration=60000;AuraEffect tick{&spell,0,&aura};aura.m_effects[0]=&tick;
 tick.CalculatePeriodic(&player,true,false);assert(tick.m_isPeriodic&&tick.m_amplitude==60000&&tick.m_periodicTimer==60000);aura.RefreshDuration(true);assert(aura.duration==60000&&aura.maxDuration==60000&&tick.GetTotalTicks()==1);
 Aura hasteBase{&spells.at(71167),&player};AuraEffect haste{hasteBase.m_spellInfo,0,&hasteBase};player.haste={&haste};assert(!player.HasDurationShorteningPeriodicHaste(&spell));tick.CalculatePeriodic(&player,true,false);aura.RefreshDuration(true);assert(tick.m_amplitude==60000&&aura.duration==60000);player.haste.clear();
 if (area){receipt<<(comma?",":"")<<"{\"id\":"<<id<<",\"slot\":0,\"duration\":60000,\"amplitude\":60000,\"initial\":false}";comma=true;}
}
std::cout<<"Native timing and periodic critical checks passed\n";
}
receipt<<"]";
}

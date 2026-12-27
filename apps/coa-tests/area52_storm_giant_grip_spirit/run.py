from pathlib import Path
import json,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
def block(s,marker):
 a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
exclusive=block(info,'bool SpellInfo::IsAuraExclusiveBySpecificWith(')
specific=block(info,'SpellSpecificType SpellInfo::LoadSpellSpecific() const');a=specific.index('case SPELLFAMILY_MAGE:');b=specific.index('case SPELLFAMILY_WARLOCK:',a);mage=specific[a:b]
symbols=sorted(set(re.findall(r'SPELL_SPECIFIC_\w+',exclusive+mage)))
rows=json.loads(Path(__file__).with_name('mage-armor-records.json').read_text());r=rows['6117']['record'];amount=r[80]-(2**32 if r[80]>=2**31 else 0)+1;assert r[95]==87 and r[110]==126
cases=[]
for key,row in rows.items():
 r=row['record'];expected='SPELL_SPECIFIC_MAGE_ARMOR' if int(key) in [6117,168,30482] else ('SPELL_SPECIFIC_MAGE_POLYMORPH' if int(key)==118 else 'SPELL_SPECIFIC_MAGE_ARCANE_BRILLANCE')
 cases.append(f'{{SpellInfo i;i.SpellFamilyName={r[208]};i.SpellFamilyFlags[0]={r[209]}u;i.Effects[0].ApplyAuraName={r[95]};assert(i.GetSpellSpecific()=={expected});assert(i.IsAuraExclusiveBySpecificWith(&armor)==({expected}==SPELL_SPECIFIC_MAGE_ARMOR));}}')
import os
scope=Path(os.environ['STORM_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text())
for sid,amount in [('30672',-10),('30673',-20)]:
 row=records[sid]['fields'];assert row[72]==6 and row[96]==10 and row[111]==28
 assert row[81]-4294967296+row[75]==amount
assert records['30674']['fields'][72]==0
threat=block((root/'src/server/game/Combat/ThreatManager.cpp').read_text(),'void ThreatManager::UpdateMySpellSchoolModifiers(')
misc=block(unit,'float Unit::GetTotalAuraMultiplierByMiscMask(')
code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <array>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using AuraType=int;using SpellGroup=int;using SpellSpecificType=int;
enum {@ENUMS@};
constexpr int SPELLFAMILY_MAGE=3,SPELL_AURA_MOD_CONFUSE=5,SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN=87,EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,DISPEL_ENRAGE=9,SPELL_AURA_MOD_THREAT=10,MAX_SPELL_SCHOOL=7;
struct SpellInfo{uint32 Dispel=0,SpellFamilyName=3,SpellFamilyFlags[3]{},school=64;struct Effect{int ApplyAuraName=0;}Effects[3];uint32 GetSchoolMask()const{return school;}SpellSpecificType GetSpellSpecific()const{switch(SpellFamilyName){@MAGE@ default:break;}return -1;}bool IsAuraExclusiveBySpecificWith(SpellInfo const*)const;};
int TrackedResourceType(SpellInfo const*){return 0;}
struct AuraEffect{int amount=@AMOUNT@,misc=126;uint32 id=6117;uint32 GetId()const{return id;}int GetMiscValue()const{return misc;}int GetMiscValueB()const{return 0;}int GetEffIndex()const{return 0;}int GetAmount()const{return amount;}SpellInfo const* GetSpellInfo()const{static SpellInfo i;return &i;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;AuraEffectList const& GetAuraEffectsByType(int)const{return auras;}bool HasAura(int)const{return false;}Unit const* ToPlayer()const{return this;}Unit const* GetCharmerOrOwner()const{return nullptr;}bool IsCharmedOwnedByPlayerOrPlayer()const{return true;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;bool IsPlayer()const{return true;}float GetTotalAuraMultiplierByMiscMask(AuraType,uint32)const;float Taken(Unit const* caster,SpellInfo const* spellProto)const;};
namespace AscensionFreePick{bool Applies(Unit const*){return true;}}
namespace Area52Bulwark{bool InsightEffect(int,bool){return false;}}
bool IsAscensionPvpTuningAura(uint32){return false;}
int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
struct Manager{bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,int,uint32,int,std::map<int,int>&){return false;}}manager;Manager* sSpellMgr=&manager;
template<class T>void AddPct(T& v,int n){v+=v*n/100.f;}
namespace Area52WrathPetEffects {bool IsOwnedArea52Pet(Unit const*){return false;}}
@METHODS@

@MISC@
namespace Ascension {bool IsTankStanceAura(uint32){return false;}}
struct ThreatManager {
    Unit* _owner;
    std::array<float,7> _singleSchoolModifiers{};
    std::map<uint32,float> _multiSchoolModifiers;
    bool _inTankStance=false;
    void UpdateMySpellSchoolModifiers();
};
@THREAT@
float Unit::Taken(Unit const* caster,SpellInfo const* spellProto)const{return GetTotalAuraMultiplier(SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN,@PREDICATE@);}
int main(){SpellInfo armor;armor.SpellFamilyFlags[0]=0x10000000;@CASES@ Unit u;AuraEffect aura;u.auras={&aura};for(uint32 school:{1u,2u,4u,8u,16u,32u,64u,127u}){SpellInfo damage;damage.school=school;assert(std::abs(u.Taken(&u,&damage)-((school&126)?(1+@AMOUNT@/100.f):1))<.00001f);u.auras.clear();assert(u.Taken(&u,&damage)==1);u.auras={&aura};}
AuraEffect protection;protection.id=812288;protection.misc=127;protection.amount=-30;
for(uint32 school:{1u,2u,4u,8u,16u,32u,64u,127u}){SpellInfo damage;damage.school=school;u.auras={&protection};assert(std::abs(u.Taken(&u,&damage)-0.7f)<0.00001f);u.auras={&protection,&aura};assert(std::abs(u.Taken(&u,&damage)-(0.7f*((school&126)?(1+@AMOUNT@/100.f):1)))<0.00001f);u.auras.clear();assert(u.Taken(&u,&damage)==1);}
AuraEffect precision;precision.misc=28;
AuraEffect capstone;capstone.id=957339;capstone.misc=127;capstone.amount=-20;
ThreatManager manager{&u,{},{{127,0.1f}},false};
for(int rank:{1,2}){precision.id=rank==1?30672:30673;precision.amount=-rank*10;u.auras={&precision};manager.UpdateMySpellSchoolModifiers();assert(manager._multiSchoolModifiers.empty());assert(!manager._inTankStance);for(int school=0;school<7;++school)assert(std::abs(manager._singleSchoolModifiers[school]-(((1u<<school)&28)?1-rank*0.1f:1))<0.00001f);
u.auras={&precision,&capstone};manager.UpdateMySpellSchoolModifiers();for(int school=0;school<7;++school)assert(std::abs(manager._singleSchoolModifiers[school]-(0.8f*(((1u<<school)&28)?1-rank*0.1f:1)))<0.00001f);}
u.auras={&capstone};manager.UpdateMySpellSchoolModifiers();for(float modifier:manager._singleSchoolModifiers)assert(std::abs(modifier-0.8f)<0.00001f);
u.auras.clear();manager.UpdateMySpellSchoolModifiers();for(float modifier:manager._singleSchoolModifiers)assert(modifier==1);
}

'''.replace('@THREAT@',threat).replace('@MISC@',misc).replace('@ENUMS@',','.join(symbols)).replace('@MAGE@',mage).replace('@AMOUNT@',str(amount)).replace('@METHODS@',exclusive+'\n'+block(unit,'static bool IsAscensionTuningDamageTakenSource(')+'\n'+block(unit,'float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function<bool(AuraEffect const*)> const& predicate) const')).replace('@PREDICATE@',block(unit,'[this, caster, spellProto](AuraEffect const* effect)')).replace('@CASES@',''.join(cases))

player_source=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
has_spell=block(player_source,'bool Player::HasSpell(uint32 spell) const');has_active=block(player_source,'bool Player::HasStoredActiveSpell(uint32 spell) const')
can=block(player_source,'bool Player::CanTitanGrip(');update=block((root/'src/server/game/Entities/Player/PlayerUpdates.cpp').read_text(),'void Player::UpdateTitansGrip()')
assert 'IsInSpec(m_activeSpec)' in has_spell
heal=block(unit,'float Unit::SpellPctHealingModsDone(');heal=heal[heal.index('{')+1:heal.index('    if (AuraEffect const* drums')]
heal=heal.replace('owner->SpellPctHealingModsDone(victim, spellProto, damagetype, includeHealingDonePct)','owner->HealPct(spellProto, includeHealingDonePct)')
code=code.replace('#include <vector>','#include <vector>\n#include <set>')
code=code.replace('struct SpellInfo{','struct SpellInfo{bool HasAttribute(uint32)const{return false;}')
old='float Taken(Unit const* caster,SpellInfo const* spellProto)const;'
new=old+'bool IsCreature()const{return false;}bool IsTotem()const{return false;}Unit* GetOwner()const{return nullptr;}float HealPct(SpellInfo const*,bool=true);float GetTotalAuraMultiplier(AuraType type)const{return GetTotalAuraMultiplier(type,[](AuraEffect const*){return true;});}'
assert old in code;code=code.replace(old,new)
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text()+(root/'src/server/game/Spells/SpellDefines.h').read_text()
names=set(re.findall(r'\b(?:CLASS|ITEM_CLASS|ITEM_SUBCLASS|TRIGGERED|BASE_ATTACK|SPELL_ATTR3|SPELL_ATTR6|SPELLFAMILY|SPELL_AURA|SPELL_SCHOOL_MASK)_[A-Z0-9_]+',can+update+heal))
defs+=(root/'src/server/game/Entities/Unit/Unit.h').read_text()
names.add('BASE_ATTACK');constants=[]
for name in sorted(names):
 if re.search(r'\b'+name+r'\s*=',code):continue
 match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)
 if not match:
  more=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',more)
 if not match and name.startswith('SPELL_SCHOOL_MASK_'):
  school=name.replace('SPELL_SCHOOL_MASK_','SPELL_SCHOOL_');index=re.search(r'\b'+school+r'\s*=\s*(\d+)',defs);assert index,school
  constants.append('constexpr uint32 '+name+'=(1u<<'+index[1]+');');continue
 assert match,name
 constants.append('constexpr uint32 '+name+'='+match[1]+';')
states=block((root/'src/server/game/Entities/Player/Player.h').read_text(),'enum PlayerSpellState')+';'
native=r"""
@CONSTANTS@
@STATES@
struct StoredSpell{PlayerSpellState State=PLAYERSPELL_UNCHANGED;bool Active=true;uint8 specMask=1;bool IsInSpec(uint8 spec)const{return specMask&(1u<<spec);}};
using PlayerSpellMap=std::map<uint32,StoredSpell*>;
struct ItemTemplate{uint32 Class=2,SubClass=1,InventoryType=17;};struct Item{ItemTemplate info;ItemTemplate const*GetTemplate()const{return &info;}};
struct PenaltyAura{uint32 recalcs=0;void RecalculateAmountOfEffects(){++recalcs;}};
using Aura=PenaltyAura;
struct Player{bool area=true,spirit=false,m_canTitanGrip=true,penalty=true;uint8 m_activeSpec=0;PlayerSpellMap m_spells;Item main;std::set<uint32>helperOwners;uint32 helperCasts=0;PenaltyAura aura;
 bool HasSpell(uint32)const;bool HasStoredActiveSpell(uint32)const;bool HasActiveSpell(uint32 id)const{return HasStoredActiveSpell(id);}
 bool HasBurningCommander()const{return false;}bool HasValkyrGrip()const{return false;}bool CanTitanGrip(ItemTemplate const* weapon=nullptr)const;void UpdateTitansGrip();
 uint32 getClass()const{return CLASS_HERO;}uint32 GetGUID()const{return 1;}
 bool HasAura(uint32 id,uint32 caster=0)const{if(id==84867)return spirit;if(id==818047)return caster?helperOwners.contains(caster):!helperOwners.empty();return false;}
 Item const*GetWeaponForAttack(int)const{return &main;}
 void CastSpell(Player* target,uint32 id,uint32){assert(target==this&&id==818047);helperOwners.insert(1);++helperCasts;}
 void RemoveAurasDueToSpell(uint32 id,uint32 caster=0){if(id==49152){penalty=false;return;}assert(id==818047);if(caster)helperOwners.erase(caster);else helperOwners.clear();}
 PenaltyAura*GetAura(uint32 id){assert(id==49152);return penalty?&aura:nullptr;}
};
namespace AscensionFreePick{bool Applies(Player const* p){return p&&p->area;}}
constexpr uint32 SPELL_TITANS_GRIP=46917;
@HAS_SPELL@
@HAS_ACTIVE@
@CAN@
@UPDATE@
float Unit::HealPct(SpellInfo const* spellProto,bool includeHealingDonePct){@HEAL@ return DoneTotalMod;}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@STATES@',states).replace('@HAS_SPELL@',has_spell).replace('@HAS_ACTIVE@',has_active).replace('@CAN@',can).replace('@UPDATE@',update).replace('@HEAL@',heal)
pos=code.index('int main()');code=code[:pos]+native+code[pos:]
helper=records['818047']['fields'];assert helper[71]==0 and helper[72]==6 and helper[96]==136 and helper[81]-2**32+helper[75]==-10
assert not any(int(line.split('\t')[1])==818047 for line in (scope/('sql-'+os.environ['STORM_REALM'])/'groups.tsv').read_text().splitlines())
tests=r"""
{
 StoredSpell root;Player p;p.m_spells[46917]=&root;p.m_canTitanGrip=false;p.spirit=true;p.helperOwners={2};assert(p.HasSpell(46917)&&p.HasStoredActiveSpell(46917));
 p.UpdateTitansGrip();assert(p.helperOwners==std::set<uint32>({1,2})&&p.helperCasts==1);p.UpdateTitansGrip();assert(p.helperCasts==1);
 p.spirit=false;p.UpdateTitansGrip();assert(p.helperOwners==std::set<uint32>{2});p.spirit=true;p.UpdateTitansGrip();assert(p.helperOwners.contains(1)&&p.helperCasts==2);
 p.m_activeSpec=1;p.m_canTitanGrip=true;assert(!p.HasSpell(46917)&&!p.HasStoredActiveSpell(46917));p.UpdateTitansGrip();assert(!p.helperOwners.contains(1)&&p.helperOwners.contains(2));
 p.m_activeSpec=0;root.State=PLAYERSPELL_REMOVED;assert(!p.HasSpell(46917));p.UpdateTitansGrip();assert(!p.helperOwners.contains(1));
 root.State=PLAYERSPELL_UNCHANGED;root.Active=false;assert(p.HasSpell(46917)&&!p.HasStoredActiveSpell(46917));p.UpdateTitansGrip();assert(p.helperOwners.contains(1));
 p.m_spells.clear();p.UpdateTitansGrip();assert(!p.helperOwners.contains(1)&&p.helperOwners.contains(2));
}
{
 AuraEffect penalty;penalty.id=818047;penalty.misc=0;penalty.amount=-10;Unit healer;
 for(uint32 school:{1u,2u,4u,8u,16u,32u,64u,127u}){
  SpellInfo spell;spell.school=school;spell.SpellFamilyName=6;healer.auras={&penalty};assert(std::abs(healer.HealPct(&spell)-.9f)<.00001f);assert(healer.HealPct(&spell,false)==1);
  healer.auras.clear();assert(healer.HealPct(&spell)==1);
  healer.auras={&penalty};spell.SpellFamilyName=SPELLFAMILY_POTION;assert(healer.HealPct(&spell)==1);
 }
}
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]


import struct
auras_source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();dummy=block(auras_source,'void AuraEffect::HandleAuraDummy(')
guard=dummy[dummy.index('    if (!(mode'):dummy.index('    Unit* target')]
refresh=block(dummy,'    if ((GetId() == 84866 || GetId() == 84867) && target->IsPlayer() && AscensionFreePick::Applies(target->ToPlayer()))')
modes=block((root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text(),'enum AuraEffectHandleModes')+';'
unapply=block(unit,'void Unit::_UnapplyAura(AuraApplicationMap::iterator& i, AuraRemoveMode removeMode)')
assert unapply.index('m_appliedAuras.erase(i);')<unapply.index('aurApp->_HandleEffect(itr, false);')
table=auras_source[auras_source.index('pAuraEffectHandler AuraEffectHandler[TOTAL_AURAS]'):];table=table[:table.index('};')]
assert re.findall(r'&AuraEffect::([A-Za-z0-9_]+)',table)[4]=='HandleAuraDummy'
b=(scope/'dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b)
primary=next(r for r in struct.iter_unpack('<234I',b[20:20+n*z]) if r[0]==84867)
assert primary[73]==6 and primary[97]==4
code=code.replace('struct Player{bool area=true','struct Player{bool player=true;uint32 statRefreshes=0,apRefreshes=0;bool IsPlayer()const{return player;}Player* ToPlayer(){return player?this:nullptr;}void UpdateSpellDamageAndHealingBonus(){++statRefreshes;}void UpdateAttackPowerAndDamage(bool=false){++apRefreshes;}bool area=true')
new=modes+'\nstruct PrimaryDummy{uint32 id=84867;uint32 GetId()const{return id;}void Changed(Player* target,uint8 mode){'+guard+refresh+'}};\n'
pos=code.index('int main()');code=code[:pos]+new+code[pos:]
tests=r"""
{StoredSpell root;Player p;p.m_spells[46917]=&root;PrimaryDummy dummy;
p.spirit=true;dummy.Changed(&p,0);assert(p.statRefreshes==0&&p.apRefreshes==0&&p.helperCasts==0);
dummy.Changed(&p,AURA_EFFECT_HANDLE_REAL);assert(p.statRefreshes==1&&p.apRefreshes==2&&p.helperOwners.contains(1));
p.spirit=false;dummy.Changed(&p,AURA_EFFECT_HANDLE_REAL);assert(p.statRefreshes==2&&p.apRefreshes==4&&!p.helperOwners.contains(1));
dummy.id=123;dummy.Changed(&p,AURA_EFFECT_HANDLE_REAL);assert(p.statRefreshes==2);
dummy.id=84867;p.area=false;dummy.Changed(&p,AURA_EFFECT_HANDLE_REAL);assert(p.statRefreshes==2);p.area=true;p.player=false;dummy.Changed(&p,AURA_EFFECT_HANDLE_REAL);assert(p.statRefreshes==2);
}
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Elemental Precision lower-rank threat, school cache/removal and shared-capstone multiplication; native Anger Management all-school30% multiplier, removal and combined Mage Armor; native MageArmor exact magic-school reduction and multiplier removal plus nativeMage classification/exclusivity for3armors,10Intellect/Brilliance andPolymorph. Group stack service neutral; actual removal uses ordinary aura engine.35percent incast regen qualified separately.')

print('PASS native HasSpell andHasStoredActiveSpell/CanTG/UpdateTG: HasSpellalreadychecksactivespec, Spirithelper818047apply/idempotency/Spiritloss/rootremoval/specswitch andforeigncasterpreservation; noownershippredicatechange. Native healingDonePercent prefix+completeGetTotalAuraMultiplier applies10%all-schoolhealing reduction, excludespotions/includePctfalse, restores1afterremoval; inactiveEffect0doesnotadddamagepenalty. AuraCast/storage/group/extrahealingmodifiers neutraladapters; primary-state change hook scheduling separate.')

print('PASS actual native PrimarySpirit dummy-hook guard/body -> UpdateTGapply/removal, real/wrongmode/wrongID/otherrealm/nonplayer controls; pinned84867dummyindex2/aura4handler binding checked and nativeUnapply erasesappliedmapbeforeeffectremoval. Mapstate/cast storage adapted; wholeAuraUnapply notexecuted. ExistingHasSpell alreadychecksactivespec, so noownership fix applied.')

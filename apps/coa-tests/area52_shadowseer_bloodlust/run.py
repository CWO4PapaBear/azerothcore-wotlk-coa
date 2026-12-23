
from pathlib import Path
import json
import struct
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();header=(root/'src/server/game/Spells/SpellMgr.h').read_text()
enums='\n'.join(function(header,'enum '+name)+';' for name in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])
shared=(root/'src/server/shared/SharedDefines.h').read_text();enums+=function(shared,'enum Classes')+';'
loader=function(mgr,'void SpellMgr::LoadSpellProcs(')
loader=loader[loader.index('    do\n'):loader.index('    } while (result->NextRow());')+len('    } while (result->NextRow());')]
gate=function(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')
family=function(mgr,'bool IsValidSpellProcFamily(')
affected=function((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsAffected(')
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for key,record in records.items():
    r=record['fields'];setup.append('{auto& info=manager.info['+key+'];info.Id='+key+';info.ProcFlags='+str(r[34])+';info.ProcChance='+str(r[35])+';info.ProcCharges='+str(r[36])+';info.ManaCost='+str(r[42])+';info.ManaCostPercentage='+str(r[204])+';info.SpellFamilyName='+str(r[208])+';info.SpellFamilyFlags=flag96('+','.join(map(str,r[209:212]))+');')
    for i in range(3):setup.append(f'info.Effects[{i}]={{{r[71+i]},{r[95+i]}}};')
    setup.append('info.first=&info;}')
chains={}
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
    first,spell,rank=map(int,line.split());chains.setdefault(first,[]).append(spell)
for first,chain in chains.items():
    selected=[x for x in chain if str(x) in records]
    if not selected:continue
    assert len(selected)==len(chain) and str(first) in records
    for i,spell in enumerate(selected):setup.append(f'manager.info[{spell}].first=&manager.info[{first}];'+(f'manager.info[{spell}].next=&manager.info[{selected[i+1]}];' if i+1<len(selected) else ''))
rows=[line.split('\t') for line in (scope/('sql-'+os.environ['STORM_REALM'])/'proc.tsv').read_text().splitlines()]
assert len(rows)==35 and all(len(r)==16 for r in rows)
sql='\n'.join('query.rows.push_back({'+','.join('Field{'+str(float(v))+'}' for v in row)+'});' for row in rows)

reader=(root/'src/server/shared/DataStores/ClientDBC.h').read_text();reader='\n'.join(line for line in reader.splitlines() if not line.startswith('#include "'))
impl=(root/'src/server/shared/DataStores/ClientDBC.cpp').read_text();impl='\n'.join(line for line in impl.splitlines() if not line.startswith('#include "'))
native_ranks='\n'.join(function(mgr,signature) for signature in ['void SpellMgr::UnloadSpellInfoChains(', 'void SpellMgr::LoadSpellTalentRanks(', 'std::vector<std::vector<uint32>> SpellMgr::LoadClientSpellRankChains(', 'void SpellMgr::LoadSpellRanks('])
rank_sql=[]
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
    values=line.split();rank_sql.append('rankQuery.rows.push_back({'+','.join('Field{'+v+'}' for v in values)+'});')
bonus_lookup=function(mgr,'SpellBonusEntry const* SpellMgr::GetSpellBonusData(')
bonus_rows=[]
for line in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines():
    values=line.split('\t');bonus_rows.append('manager.mSpellBonusMap['+values[0]+']={'+','.join(str(float(value))+'f' for value in values[1:5])+'};')
extra={'READER':reader+'\n'+impl,'NATIVE_RANKS':native_ranks,'RANK_ROWS':'\n'.join(rank_sql),'SCOPE_IDS':','.join(records),'BONUS_LOOKUP':bonus_lookup,'BONUS_ROWS':'\n'.join(bonus_rows)}

code=Path(__file__).with_name('harness.cpp').read_text()
for key,value in extra.items():code=code.replace('@'+key+'@',value)
for key,value in [('ENUMS',enums),('LOADER',loader),('GATE',gate),('FAMILY',family),('AFFECTED',affected),('SETUP','\n'.join(setup)),('ROWS',sql)]:code=code.replace('@'+key+'@',value)

import re
group_data=json.loads((scope/('full-groups-'+os.environ['STORM_REALM']+'.json')).read_text())
signatures=['void SpellMgr::LoadSpellGroups(', 'void SpellMgr::LoadSpellGroupStackRules(', 'SpellSpellGroupMapBounds SpellMgr::GetSpellSpellGroupMapBounds(', 'bool SpellMgr::IsSpellMemberOfSpellGroup(', 'SpellGroupSpellMapBounds SpellMgr::GetSpellGroupSpellMapBounds(', 'void SpellMgr::GetSetOfSpellsInSpellGroup(SpellGroup group_id, std::set<uint32>& foundSpells) const', 'void SpellMgr::GetSetOfSpellsInSpellGroup(SpellGroup group_id, std::set<uint32>& foundSpells, std::set<SpellGroup>& usedGroups) const', 'bool SpellMgr::IsEffectInSameEffectStackGroup(', 'bool SpellMgr::AddSameEffectStackRuleSpellGroups(', 'SpellGroupStackRule SpellMgr::CheckSpellGroupStackRules(', 'SpellGroupStackRule SpellMgr::GetSpellGroupStackRule(']
functions='\n'.join(function(mgr,sig) for sig in signatures)
spellinfo=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
effect_signatures=['bool SpellEffectInfo::IsAura() const','bool SpellEffectInfo::IsAreaAuraEffect() const','bool SpellEffectInfo::IsUnitOwnedAuraEffect() const']
effect_functions='\n'.join(function(spellinfo,sig) for sig in effect_signatures)
defs=shared+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
constants=[]
for name in sorted(set(re.findall(r'\bSPELL_(?:AURA|EFFECT)_[A-Z0-9_]+',functions+effect_functions))):
 if re.search(r'\b'+name+r'\s*=',code):continue
 match=re.search(r'\b'+name+r'\s*=\s*(\d+)',defs);assert match,name
 constants.append('constexpr uint32 '+name+'='+match[1]+';')
enums=function(header,'enum SpellGroupStackRule')+';\nusing SpellGroup=uint32;using AuraType=uint32;constexpr uint32 SPELL_GROUP_CORE_RANGE_MAX=3,SPELL_GROUP_DB_RANGE_MIN=1000;\n'
types=enums+'\n'.join(constants)+r"""
using SpellSpellGroupMap=std::unordered_multimap<uint32,SpellGroup>;
using SpellGroupSpellMap=std::multimap<SpellGroup,int32>;
using SpellSpellGroupMapBounds=std::pair<SpellSpellGroupMap::const_iterator,SpellSpellGroupMap::const_iterator>;
using SpellGroupSpellMapBounds=std::pair<SpellGroupSpellMap::const_iterator,SpellGroupSpellMap::const_iterator>;
using SpellGroupStackMap=std::unordered_map<SpellGroup,SpellGroupStackRule>;
using SameEffectStackMap=std::unordered_map<SpellGroup,std::unordered_set<uint32>>;
"""
code='#include <cstdio>\n'+code
code=code.replace('#include <unordered_map>','#include <unordered_map>\n#include <unordered_set>')
code=code.replace('struct SpellChainNode;',types+'\nstruct SpellChainNode;')
code=code.replace('bool IsAura()const{return Effect==6;}', 'bool IsAura()const;bool IsAura(AuraType type)const{return IsAura()&&ApplyAuraName==type;}bool IsAreaAuraEffect()const;bool IsUnitOwnedAuraEffect()const;')
code=code.replace('bool IsAffected(uint32,flag96 const&)const;', 'bool IsAffected(uint32,flag96 const&)const;uint8 GetRank()const;bool HasAura(AuraType)const;auto const& GetEffects()const{return Effects;}')
pos=code.index('struct SpellProcEntry')
code=code[:pos]+'\nusing SpellEffectInfo=SpellInfo::Effect;\n'+effect_functions+'\n'+function(spellinfo,'bool SpellInfo::HasAura(')+'\nuint8 SpellInfo::GetRank()const{return ChainEntry?ChainEntry->rank:1;}\n'+code[pos:]
old='struct Database {QueryResult Query(char const*){rankQuery.index=0;return &rankQuery;}}WorldDatabase;'
new=r"""
Query groupQuery,stackQuery;
struct Database{QueryResult Query(char const* sql){QueryResult result=&rankQuery;std::string query(sql);if(query.find("FROM spell_group_stack_rules")!=std::string::npos)result=&stackQuery;else if(query.find("FROM spell_group")!=std::string::npos)result=&groupQuery;result->index=0;return result->rows.empty()?nullptr:result;}}WorldDatabase;
"""
assert old in code;code=code.replace(old,new)
code=code.replace('#define LOG_INFO(...) discard(__VA_ARGS__)','#define LOG_INFO(...) discard(__VA_ARGS__)\n#define LOG_WARN(...) discard(__VA_ARGS__)')
declarations=r"""
    SpellSpellGroupMap mSpellSpellGroup;SpellGroupSpellMap mSpellGroupSpell;SpellGroupStackMap mSpellGroupStack;SameEffectStackMap mSpellSameEffectStack;std::map<uint32,uint32> _spellTwins;
    void LoadSpellGroups();void LoadSpellGroupStackRules();
    SpellSpellGroupMapBounds GetSpellSpellGroupMapBounds(uint32)const;
    bool IsSpellMemberOfSpellGroup(uint32,SpellGroup)const;
    SpellGroupSpellMapBounds GetSpellGroupSpellMapBounds(SpellGroup)const;
    void GetSetOfSpellsInSpellGroup(SpellGroup,std::set<uint32>&)const;
    void GetSetOfSpellsInSpellGroup(SpellGroup,std::set<uint32>&,std::set<SpellGroup>&)const;
    bool IsEffectInSameEffectStackGroup(SpellInfo const*,uint8,SpellGroup)const;
    bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,uint8,uint32,int32,std::map<SpellGroup,int32>&)const;
    SpellGroupStackRule CheckSpellGroupStackRules(SpellInfo const*,SpellInfo const*)const;
    SpellGroupStackRule GetSpellGroupStackRule(SpellGroup)const;
    SpellInfo const* AssertSpellInfo(uint32 id)const{auto* spell=GetSpellInfo(id);assert(spell);return spell;}
"""
code=code.replace('struct SpellMgr {','struct SpellMgr {\n'+declarations)
pos=code.index('int main()');code=code[:pos]+functions+'\n'+code[pos:]
rows='\n'.join('groupQuery.rows.push_back({Field{'+str(group)+'},Field{'+str(spell)+'}});' for group,spell in group_data['members'])
rows+='\n'+'\n'.join('stackQuery.rows.push_back({Field{'+group+'},Field{'+rule+'}});' for group,rule in [line.split('\t') for line in group_data['rules'].splitlines()])
tests=r"""
@ROWS@
manager.LoadSpellGroups();manager.LoadSpellGroupStackRules();

assert(groupQuery.rows.size()==54);
assert(manager.GetSpellInfo(300969)->GetRank()==2);
assert(manager.GetSpellInfo(300969)->GetFirstRankSpell()->Id==300968);
for(auto const& row:groupQuery.rows){auto bounds=manager.mSpellGroupSpell.equal_range(uint32(row[0].value));bool found=false;for(auto it=bounds.first;it!=bounds.second;++it)if(it->second==int32(row[1].value))found=true;assert(found==!(uint32(row[0].value)==2000185&&int32(row[1].value)==300969));}
assert(manager.mSpellGroupSpell.size()==53&&manager.mSpellGroupStack.size()==12);

for(uint32 iteration=0;iteration<2;++iteration){
 assert(manager.CheckSpellGroupStackRules(manager.GetSpellInfo(2825),manager.GetSpellInfo(32182))==SPELL_GROUP_STACK_RULE_EXCLUSIVE_SAME_EFFECT);
 assert(manager.CheckSpellGroupStackRules(manager.GetSpellInfo(20217),manager.GetSpellInfo(26393))==SPELL_GROUP_STACK_RULE_EXCLUSIVE);
 assert(manager.CheckSpellGroupStackRules(manager.GetSpellInfo(20217),manager.GetSpellInfo(67480))==SPELL_GROUP_STACK_RULE_EXCLUSIVE_SAME_EFFECT);
 assert(manager.CheckSpellGroupStackRules(manager.GetSpellInfo(1160),manager.GetSpellInfo(702))==SPELL_GROUP_STACK_RULE_EXCLUSIVE_HIGHEST);
 assert(manager.CheckSpellGroupStackRules(manager.GetSpellInfo(6673),manager.GetSpellInfo(20217))==SPELL_GROUP_STACK_RULE_DEFAULT);
 assert(manager.CheckSpellGroupStackRules(manager.GetSpellInfo(957339),manager.GetSpellInfo(23584))==SPELL_GROUP_STACK_RULE_EXCLUSIVE_SAME_EFFECT);
 std::map<SpellGroup,int32> threats;assert(manager.AddSameEffectStackRuleSpellGroups(manager.GetSpellInfo(957339),0,SPELL_AURA_MOD_THREAT,-20,threats));
 assert(manager.AddSameEffectStackRuleSpellGroups(manager.GetSpellInfo(957339),0,SPELL_AURA_MOD_THREAT,-10,threats));assert(threats.at(2000199)==-20);
 assert(manager.AddSameEffectStackRuleSpellGroups(manager.GetSpellInfo(957339),0,SPELL_AURA_MOD_THREAT,-30,threats));assert(threats.at(2000199)==-30);
 std::map<SpellGroup,int32> wrong;assert(!manager.AddSameEffectStackRuleSpellGroups(manager.GetSpellInfo(957339),0,SPELL_AURA_MOD_DAMAGE_PERCENT_DONE,20,wrong));assert(wrong.empty());
 assert(manager.IsSpellMemberOfSpellGroup(702,1062)&&manager.IsSpellMemberOfSpellGroup(702,1063));
 manager.LoadSpellGroups();manager.LoadSpellGroupStackRules();assert(manager.mSpellGroupSpell.size()==53&&manager.mSpellGroupStack.size()==12);
}
""".replace('@ROWS@',rows)
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]


unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();unit_header=(root/'src/server/game/Entities/Unit/Unit.h').read_text()
highest=function(unit,'int32 Unit::GetHighestExclusiveSameEffectSpellGroupValue(').replace('Unit::','SpeedUnit::')
attack=function(unit,'void Unit::ApplyAttackTimePercentMod(').replace('Unit::','SpeedUnit::').replace('SpeedUnit::ApplyAttackTimePercentMod','SpeedUnit::ApplyNativeAttackTimePercentMod')
percent=function(unit,'void ApplyPercentModFloatVar(')
getattack=function(unit_header,'uint32 GetAttackTime(WeaponAttackType att) const').replace('uint32 GetAttackTime','uint32 SpeedUnit::GetAttackTime')
handler=function((root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::HandleModMeleeRangedSpeedPct(').replace('Unit* target','SpeedUnit* target')
melee_handler=function((root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::HandleModMeleeSpeedPct(').replace('Unit* target','SpeedUnit* target')
modes=function((root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text(),'enum AuraEffectHandleModes')+';'
new=r"""
SpellMgr* sSpellMgr=&manager;
using WeaponAttackType=int;constexpr int OFF_ATTACK=1,RANGED_ATTACK=2,UNIT_FIELD_BASEATTACKTIME=1000;
uint32 AsUnderlyingType(int value){return uint32(value);}
@MODES@
struct AuraEffect;struct AuraApplication;
struct SpeedUnit{
 using AuraEffectList=std::vector<AuraEffect const*>;
 AuraEffectList auras;mutable AuraEffectList filtered;std::array<float,3> fields={2000,2000,2000},m_modAttackSpeedPct={1,1,1};std::array<uint32,3>m_attackTimer={1000,1000,1000};
 float GetFloatValue(int index)const{return fields.at(index-UNIT_FIELD_BASEATTACKTIME);}void SetFloatValue(int index,float value){fields.at(index-UNIT_FIELD_BASEATTACKTIME)=value;}
 uint32 GetAttackTime(WeaponAttackType)const;
 AuraEffectList const& GetAuraEffectsByType(AuraType type)const;
 int32 GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,AuraType,bool=false,int32=0)const;
 void ApplyNativeAttackTimePercentMod(WeaponAttackType,float,bool);
 void ApplyAttackTimePercentMod(WeaponAttackType attack,float amount,bool apply){
  float beforeInterval=GetAttackTime(attack)*m_modAttackSpeedPct[attack];float beforePhase=float(m_attackTimer[attack])/beforeInterval;
  ApplyNativeAttackTimePercentMod(attack,amount,apply);
  float afterInterval=GetAttackTime(attack)*m_modAttackSpeedPct[attack];assert(std::abs(float(m_attackTimer[attack])-beforePhase*afterInterval)<1.01f);
 }

};
struct AuraApplication{SpeedUnit* target;SpeedUnit*GetTarget()const{return target;}};
struct AuraEffect{
 SpellInfo const* info;int32 amount;uint8 index;
 SpellInfo const*GetSpellInfo()const{return info;}int32 GetAmount()const{return amount;}uint8 GetEffIndex()const{return index;}int32 GetMiscValue()const{return 0;}
 AuraType GetAuraType()const{return info->Effects[index].ApplyAuraName;}
 void HandleModMeleeRangedSpeedPct(AuraApplication const*,uint8,bool)const;void HandleModMeleeSpeedPct(AuraApplication const*,uint8,bool)const;
};
SpeedUnit::AuraEffectList const& SpeedUnit::GetAuraEffectsByType(AuraType type)const{filtered.clear();for(auto* aura:auras)if(aura->GetAuraType()==type)filtered.push_back(aura);return filtered;}
@GETATTACK@
@HIGHEST@
@PERCENT@
@ATTACK@
@HANDLER@
@MELEE_HANDLER@
uint8 speedIndex(SpellInfo const* info,uint32 type=SPELL_AURA_MOD_MELEE_HASTE){for(uint8 i=0;i<3;++i)if(info->Effects[i].IsAura(type))return i;assert(false);return 0;}
void checkSpeed(SpeedUnit const& unit,float melee,float ranged=2000){for(unsigned i=0;i<3;++i){float expected=i==2?ranged:melee;assert(std::abs(unit.fields[i]-expected)<.002f);}}
""".replace('@MODES@',modes).replace('@GETATTACK@',getattack).replace('@HIGHEST@',highest).replace('@PERCENT@',percent).replace('@ATTACK@',attack).replace('@HANDLER@',handler).replace('@MELEE_HANDLER@',melee_handler)
pos=code.index('int main()');code=code[:pos]+new+code[pos:]
tests=r"""
for(uint32 id:{6343u,8198u,8204u,8205u,11580u,11581u,25264u,47501u,47502u})for(int32 amount:{-10,-14,-17,-20}){
 auto* info=manager.GetSpellInfo(id);assert(info&&info->GetFirstRankSpell()->Id==6343);
 SpeedUnit unit;AuraApplication app{&unit};AuraEffect slow{info,amount,speedIndex(info)};unit.auras={&slow};
 slow.HandleModMeleeSpeedPct(&app,0,true);checkSpeed(unit,2000);
 slow.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,true);checkSpeed(unit,2000*(1-amount/100.f));
 slow.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,false);checkSpeed(unit,2000);
}
{
 auto* clap=manager.GetSpellInfo(6343);auto* fever=manager.GetSpellInfo(55095);assert(clap&&fever);
 SpeedUnit unit;AuraApplication app{&unit};AuraEffect low{fever,-14,speedIndex(fever)},high{clap,-20,speedIndex(clap)};
 unit.auras={&low};low.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,true);checkSpeed(unit,2280);
 unit.auras.push_back(&high);assert(unit.GetHighestExclusiveSameEffectSpellGroupValue(&high,high.GetAuraType())==-14);
 high.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,true);checkSpeed(unit,2400);
 high.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,false);checkSpeed(unit,2280);unit.auras={&low};
 low.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,false);checkSpeed(unit,2000);
 low.amount=-20;high.amount=-10;unit.auras={&low};low.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,true);checkSpeed(unit,2400);unit.auras.push_back(&high);
 high.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,true);checkSpeed(unit,2400);high.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,false);checkSpeed(unit,2400);
 unit.auras={&low};low.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,false);unit.auras={};checkSpeed(unit,2000);
}
{
 auto* clap=manager.GetSpellInfo(6343);auto* lust=manager.GetSpellInfo(2825);SpeedUnit unit;AuraApplication app{&unit};AuraEffect slow{clap,-10,speedIndex(clap)},haste{lust,30,speedIndex(lust,SPELL_AURA_MOD_MELEE_RANGED_HASTE)};
 unit.auras={&slow};slow.HandleModMeleeSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,true);unit.auras.push_back(&haste);
 assert(unit.GetHighestExclusiveSameEffectSpellGroupValue(&slow,slow.GetAuraType())==0);
 haste.HandleModMeleeRangedSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,true);checkSpeed(unit,2200/1.3f,2000/1.3f);
 haste.HandleModMeleeRangedSpeedPct(&app,AURA_EFFECT_HANDLE_STAT,false);checkSpeed(unit,2200);
}
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]


shaman=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text();bloodlust=function(shaman,'class spell_sha_bloodlust : public SpellScript')+';';heroism=function(shaman,'class spell_sha_heroism : public SpellScript')+';'
delayed=function(shaman,'class aura_area52_bloodlust_sated : public AuraScript')+';'
notifiers=(root/'src/server/game/Grids/Notifiers/GridNotifiers.h').read_text();filter_class=function(notifiers,'class UnitAuraCheck')+';'
auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();duration_update=function(auras,'void Aura::Update(uint32 diff, Unit* caster)').replace('Aura::Update','TimedAura::Update')
caster=function(unit,'void Unit::ApplyCastTimePercentMod(').replace('Unit::','SpeedUnit::')
cast_handler=function((root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::HandleModCastingSpeed(').replace('Unit* target','SpeedUnit* target')
code=code.replace('UNIT_FIELD_BASEATTACKTIME=1000;', 'UNIT_FIELD_BASEATTACKTIME=1000,UNIT_MOD_CAST_SPEED=1003;')
code=code.replace('AuraEffectList auras;mutable AuraEffectList filtered;', 'float castSpeed=1;bool instant=false;void SetInstantCast(bool value){instant=value;}void ApplyCastTimePercentMod(float,bool);AuraEffectList auras;mutable AuraEffectList filtered;')
code=code.replace('return fields.at(index-UNIT_FIELD_BASEATTACKTIME);', 'return index==UNIT_MOD_CAST_SPEED?castSpeed:fields.at(index-UNIT_FIELD_BASEATTACKTIME);')
code=code.replace('fields.at(index-UNIT_FIELD_BASEATTACKTIME)=value;', 'if(index==UNIT_MOD_CAST_SPEED)castSpeed=value;else fields.at(index-UNIT_FIELD_BASEATTACKTIME)=value;')
code=code.replace('void HandleModMeleeSpeedPct(AuraApplication const*,uint8,bool)const;', 'void HandleModMeleeSpeedPct(AuraApplication const*,uint8,bool)const;void HandleModCastingSpeed(AuraApplication const*,uint8,bool)const;')
effect_all=re.search(r'\bEFFECT_ALL\s*(?:=\s*)?(0x[0-9a-fA-F]+|\d+)',shared+(root/'src/server/game/Spells/SpellDefines.h').read_text());assert effect_all
target=int(re.search(r'\bTARGET_UNIT_CASTER_AREA_RAID\s*=\s*(\d+)',shared)[1])
ids={name:int(re.search(r'\b'+name+r'\s*=\s*(\d+)',shaman)[1]) for name in ['SPELL_SHAMAN_SATED','SPELL_SHAMAN_EXHAUSTION']}
data=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',data);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',data[20:20+n*z])}
records=json.loads((scope/'dependency-records.json').read_text());lust=records['2825']['fields'];sated=records['57724']['fields'];exhaustion=records['57723']['fields']
assert lust[95:98]==[65,61,192] and lust[80]+lust[74]==20 and lust[82]+lust[76]==30 and durations[lust[40]]==30000
assert durations[sated[40]]==durations[exhaustion[40]]==600000
assert lust[44]==lust[45]==0 and sated[44]==sated[45]==0
assert '2825\tspell_sha_bloodlust' in (scope/('sql-'+os.environ['STORM_REALM'])/'scripts.tsv').read_text()
assert '32182\tspell_sha_heroism' in (scope/('sql-'+os.environ['STORM_REALM'])/'scripts.tsv').read_text()
assert 'RegisterSpellScript(spell_sha_bloodlust);' in shaman and 'RegisterSpellScript(spell_sha_heroism);' in shaman
new=caster+'\n'+cast_handler+r"""
namespace BloodlustFixture {
namespace Area52MysticRealm{bool enabled=false;bool UsesFreePickEngine(){return enabled;}}
using SpellInfo=::SpellInfo;
constexpr uint32 SPELL_SHAMAN_SATED=@SATED@,SPELL_SHAMAN_EXHAUSTION=@EXHAUSTION@,EFFECT_ALL=@ALL@,EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,TARGET_UNIT_CASTER_AREA_RAID=@TARGET@;
struct ObjectGuid{uint32 value=0;static ObjectGuid const Empty;};ObjectGuid const ObjectGuid::Empty{};
struct Unit;struct TimedAura;
namespace Area52Steward{bool PausesAlignedDuration(TimedAura const*);}
struct TimerInfo{int ManaPerSecond=0,ManaPerSecondPerLevel=0,PowerType=0;};TimerInfo timerInfo;
struct TimedAura{int32 m_duration=0,m_timeCla=0;bool paused=false,removed=false;TimerInfo const*m_spellInfo=&timerInfo;TimedAura(int32 duration=0):m_duration(duration){}void Remove(){removed=true;}void Update(uint32,Unit*);};
namespace Area52Steward{bool PausesAlignedDuration(TimedAura const* aura){return aura->paused;}}
using Powers=int;constexpr int POWER_HEALTH=-2;
struct WorldObject{virtual~WorldObject()=default;virtual Unit const* ToUnit()const{return nullptr;}};
struct Unit:WorldObject{std::map<uint32,TimedAura>auras;std::vector<uint32>casts;Unit const*ToUnit()const override{return this;}bool HasAura(uint32 id,ObjectGuid)const{auto i=auras.find(id);return i!=auras.end()&&i->second.m_duration>0&&!i->second.removed;}void CastSpell(Unit*target,uint32 id,bool triggered){assert(target==this&&triggered&&(id==SPELL_SHAMAN_SATED||id==SPELL_SHAMAN_EXHAUSTION));casts.push_back(id);auras[id]=TimedAura(600000);}uint32 GetLevel()const{return 80;}int GetHealth()const{return 1000;}int GetPower(Powers)const{return 0;}void ModifyHealth(int){assert(false);}void ModifyPower(Powers,int){assert(false);}void Advance(uint32 diff){for(auto&[id,aura]:auras){(void)id;aura.Update(diff,this);}}};
@DURATION@
namespace Acore{@FILTER@}
struct HookRecord{uint32 effect,target,kind;};struct Hook{std::vector<HookRecord>records;void operator+=(HookRecord record){records.push_back(record);}};
std::set<uint32>valid={SPELL_SHAMAN_SATED,SPELL_SHAMAN_EXHAUSTION};
struct SpellScript{virtual~SpellScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*hit=nullptr;Hook OnObjectAreaTargetSelect,AfterHit;Unit*GetHitUnit(){return hit;}bool ValidateSpellInfo(std::initializer_list<uint32>ids){for(auto id:ids)if(!valid.contains(id))return false;return true;}};
using AuraEffectHandleModes=int;constexpr uint32 SPELL_AURA_MOD_CASTING_SPEED_NOT_STACK=65,AURA_EFFECT_HANDLE_REAL=1;
struct AuraScript{virtual~AuraScript()=default;virtual bool Load(){return true;}virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*target=nullptr;Hook AfterEffectRemove;Unit*GetTarget(){return target;}bool ValidateSpellInfo(std::initializer_list<uint32>ids){for(auto id:ids)if(!valid.contains(id))return false;return true;}};
#define PrepareAuraScript(...) public:
#define AuraEffectRemoveFn(method,effect,type,mode) HookRecord{effect,type,mode}
#define PrepareSpellScript(...) public:
#define SpellObjectAreaTargetSelectFn(method,effect,target) HookRecord{effect,target,0}
#define SpellHitFn(...) HookRecord{0,0,1}
@BLOODLUST@
@HEROISM@
@DELAYED@

void CheckDelayed(){
 Area52MysticRealm::enabled=true;
 aura_area52_bloodlust_sated ended;assert(ended.Load()&&ended.Validate(nullptr));valid.erase(SPELL_SHAMAN_SATED);assert(!ended.Validate(nullptr));valid.insert(SPELL_SHAMAN_SATED);ended.Register();assert(ended.AfterEffectRemove.records.size()==1&&ended.AfterEffectRemove.records[0].effect==0&&ended.AfterEffectRemove.records[0].target==65&&ended.AfterEffectRemove.records[0].kind==1);
 spell_sha_bloodlust lust;spell_sha_heroism hero;Unit player;lust.hit=&player;lust.ApplyDebuff();assert(player.casts.empty()&&!player.HasAura(SPELL_SHAMAN_SATED,{}));player.auras.emplace(2825,30000);
 Unit heroActive;heroActive.auras.emplace(32182,40000);Unit eligible;std::list<WorldObject*>targets={&player,&heroActive,&eligible};lust.RemoveInvalidTargets(targets);assert(targets==std::list<WorldObject*>{&eligible});targets={&player,&heroActive,&eligible};hero.RemoveInvalidTargets(targets);assert(targets==std::list<WorldObject*>{&eligible});
 ended.target=&player;player.Advance(29999);assert(player.auras.at(2825).m_duration==1&&player.casts.empty());player.Advance(1);assert(player.auras.at(2825).m_duration==0&&player.casts.empty());ended.ApplySated(nullptr,1);assert(player.casts==std::vector<uint32>{SPELL_SHAMAN_SATED}&&player.auras.at(SPELL_SHAMAN_SATED).m_duration==600000);ended.ApplySated(nullptr,1);assert(player.casts.size()==1);
 player.Advance(599999);targets={&player};lust.RemoveInvalidTargets(targets);assert(targets.empty()&&player.auras.at(SPELL_SHAMAN_SATED).m_duration==1);player.Advance(1);targets={&player};hero.RemoveInvalidTargets(targets);assert(targets.size()==1);
 for(int ending:{1,2,3,4,5}){Unit target;aura_area52_bloodlust_sated removed;assert(removed.Load());removed.target=&target;removed.ApplySated(nullptr,ending);removed.ApplySated(nullptr,ending);assert(target.casts==std::vector<uint32>{SPELL_SHAMAN_SATED}&&target.auras.at(SPELL_SHAMAN_SATED).m_duration==600000);}
 aura_area52_bloodlust_sated missing;missing.ApplySated(nullptr,1);Unit later;missing.target=&later;missing.ApplySated(nullptr,1);assert(later.casts.size()==1);
 Unit heroTarget;hero.hit=&heroTarget;hero.ApplyDebuff();assert(heroTarget.casts==std::vector<uint32>{SPELL_SHAMAN_EXHAUSTION});
 Area52MysticRealm::enabled=false;aura_area52_bloodlust_sated legacy;assert(!legacy.Load());Unit outside;lust.hit=&outside;lust.ApplyDebuff();assert(outside.casts==std::vector<uint32>{SPELL_SHAMAN_SATED});
}

void Check(){
 spell_sha_bloodlust lust;spell_sha_heroism hero;assert(lust.Validate(nullptr)&&hero.Validate(nullptr));valid.erase(SPELL_SHAMAN_EXHAUSTION);assert(!lust.Validate(nullptr)&&!hero.Validate(nullptr));valid.insert(SPELL_SHAMAN_EXHAUSTION);valid.erase(SPELL_SHAMAN_SATED);assert(!lust.Validate(nullptr)&&!hero.Validate(nullptr));valid.insert(SPELL_SHAMAN_SATED);
 lust.Register();hero.Register();assert(lust.OnObjectAreaTargetSelect.records.size()==1&&lust.OnObjectAreaTargetSelect.records[0].effect==EFFECT_ALL&&lust.OnObjectAreaTargetSelect.records[0].target==TARGET_UNIT_CASTER_AREA_RAID);assert(hero.OnObjectAreaTargetSelect.records.size()==3);for(uint32 i=0;i<3;++i)assert(hero.OnObjectAreaTargetSelect.records[i].effect==i&&hero.OnObjectAreaTargetSelect.records[i].target==TARGET_UNIT_CASTER_AREA_RAID);assert(lust.AfterHit.records.size()==1&&hero.AfterHit.records.size()==1);
 Unit healthy,sated,exhausted,both;sated.auras.emplace(SPELL_SHAMAN_SATED,600000);exhausted.auras.emplace(SPELL_SHAMAN_EXHAUSTION,600000);both.auras=sated.auras;both.auras.emplace(SPELL_SHAMAN_EXHAUSTION,600000);WorldObject nonunit;
 for(bool useHero:{false,true}){std::list<WorldObject*>targets={&healthy,&sated,&exhausted,&both,&nonunit};if(useHero)hero.RemoveInvalidTargets(targets);else lust.RemoveInvalidTargets(targets);assert(targets.size()==2&&targets.front()==&healthy&&targets.back()==&nonunit);}
 lust.hit=&healthy;lust.ApplyDebuff();assert(healthy.casts==std::vector<uint32>{SPELL_SHAMAN_SATED});assert(healthy.auras.at(SPELL_SHAMAN_SATED).m_duration==600000);lust.hit=nullptr;lust.ApplyDebuff();assert(healthy.casts.size()==1);
 healthy.auras.emplace(2825,30000);healthy.Advance(29999);assert(healthy.auras.at(2825).m_duration==1&&healthy.auras.at(SPELL_SHAMAN_SATED).m_duration==570001);healthy.Advance(1);assert(healthy.auras.at(2825).m_duration==0&&healthy.auras.at(SPELL_SHAMAN_SATED).m_duration==570000);
 std::list<WorldObject*>blocked={&healthy};lust.RemoveInvalidTargets(blocked);assert(blocked.empty());healthy.Advance(569999);blocked={&healthy};hero.RemoveInvalidTargets(blocked);assert(blocked.empty());healthy.Advance(1);blocked={&healthy};lust.RemoveInvalidTargets(blocked);assert(blocked.size()==1);healthy.Advance(1000);assert(healthy.auras.at(SPELL_SHAMAN_SATED).m_duration==0);
 Unit heroTarget;hero.hit=&heroTarget;hero.ApplyDebuff();assert(heroTarget.casts==std::vector<uint32>{SPELL_SHAMAN_EXHAUSTION});blocked={&heroTarget};lust.RemoveInvalidTargets(blocked);assert(blocked.empty());
 TimedAura paused(30000);paused.paused=true;paused.Update(1000,nullptr);assert(paused.m_duration==30000);
}
}
""".replace('@SATED@',str(ids['SPELL_SHAMAN_SATED'])).replace('@EXHAUSTION@',str(ids['SPELL_SHAMAN_EXHAUSTION'])).replace('@ALL@',effect_all[1]).replace('@TARGET@',str(target)).replace('@DURATION@',duration_update).replace('@FILTER@',filter_class).replace('@BLOODLUST@',bloodlust).replace('@HEROISM@',heroism).replace('@DELAYED@',delayed)
pos=code.index('int main()');code=code[:pos]+new+code[pos:]
tests=r"""
BloodlustFixture::Check();BloodlustFixture::CheckDelayed();
{
 auto* info=manager.GetSpellInfo(2825);auto* other=manager.GetSpellInfo(32182);SpeedUnit unit;AuraApplication app{&unit};AuraEffect lust{info,20,speedIndex(info,65)},hero{other,30,speedIndex(other,65)};
 unit.auras={&lust};lust.HandleModCastingSpeed(&app,AURA_EFFECT_HANDLE_STAT,true);assert(std::abs(unit.castSpeed-1.f/1.2f)<.000001f);
 unit.auras.push_back(&hero);hero.HandleModCastingSpeed(&app,AURA_EFFECT_HANDLE_STAT,true);assert(std::abs(unit.castSpeed-1.f/1.3f)<.000001f);hero.HandleModCastingSpeed(&app,AURA_EFFECT_HANDLE_STAT,false);unit.auras={&lust};assert(std::abs(unit.castSpeed-1.f/1.2f)<.000001f);
 lust.HandleModCastingSpeed(&app,AURA_EFFECT_HANDLE_STAT,false);unit.auras.clear();assert(std::abs(unit.castSpeed-1.f)<.000001f);
 lust.HandleModCastingSpeed(&app,0,true);assert(std::abs(unit.castSpeed-1.f)<.000001f);
 lust.amount=1000;lust.HandleModCastingSpeed(&app,AURA_EFFECT_HANDLE_STAT,true);assert(unit.instant);lust.HandleModCastingSpeed(&app,AURA_EFFECT_HANDLE_STAT,false);assert(!unit.instant);
}
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True,env=dict(os.environ,STORM_RANK_OUTPUT=os.environ.get('STORM_RANK_OUTPUT','/results/ranks-effective-'+os.environ['STORM_REALM']+'.json')))
print('PASS complete native SQL proc hydration/validation/rank loop for all captured rows (exact count asserted), repeat load, real DBC chance/flag fallback and complete native event admission. Improved Stormstrike50/100%cast-only root/replacement paths, rejected helper-hit/unrelated/auto events, recursive authorized-origin interface; StaticShock5/10/15%melee hit eligibility checked. SQL transport, origin ownership service, RNG/cooldown clock and aura execution remain adapters/separate gates; native auto-generation is covered independently.')

print('PASS full native SpellMgr group loading/rank validation/recursive membership and stack-rule construction on54capturedmembers/53nativeaccepted/12rules; exact foreign EtherealGuard300969 rejection asrank2under300968 recorded, repeat reload, Bloodlust/Heroism-family overlap, nested Kings/Sanctuary and Demo/Weakness, negative threat strongest-only and wrong-effect controls. Full native ranks/proc hydration retained. SQL transport adapted; final aura installation/removal and group consumers remain separate gates.')

print('PASS connected native full group/rank load -> highest-slow selector -> AuraEffect speed handler -> Unit attack-time and timer math:9ThunderClapranks/10-14-17-20%time slows, stronger/lower/FrostFever replacement/removal, unrelated Bloodlust30%haste coexistence, ThunderClap2meleeattacks/rangedunchanged,Bloodlustall3/timerphasepreservedwithin1integer-mspernativemodifier. Aura/vector/unitfield transport adapted; native aura amount modifiers and final combat swing delivery separate.')

print('PASS full native Bloodlust/Heroism Validate/filter/AfterHit/Register plus nativeUnitAuraCheck,30sec20%cast/30%attackdata, immediate10minSated and mutualExhaustion exclusion; full nativeAura.Update duration decrements across29999/30000/599999/600000ms, overshoot/pausecontrols. Native aura65casting handler/cast-speedconsumer plus existing192attack/group/timerchecks pass, strongerHeroism replaces/restores20%. AreaRaid/faction/map selection, aura insertion/removal/ScriptMgr transport andStewardpause selector adapted; no gameplay environment.')

print('PASS owner-approved Area52 delayedSated: full nativeBloodlust/Heroismclasses andnewAuraScript Load/Validate/Register/removal callback. NoSatedatapplication/29999ms; nativeAura.Update givesexpiry30000ms, adaptedremove-dispatch applies600000msSatedonce; expiration/earlyremoval andduplicate/missingtarget controls. ActiveBloodlust/Heroism cannotrefresh/replace eachother,10minafterendfilterboundaries; HeroismExhaustion andnonArea52immediateSated preserved. Entire aura removal transport/death/logout/persistence and actualCastSpell delivery are adapters, not livegameplay proof; nativecastspeed/attack/group tests retained.')

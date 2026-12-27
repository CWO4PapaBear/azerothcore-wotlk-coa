
from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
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
records=json.loads((scope/'dependency-records.json').read_text())
import struct
raw=(Path(os.environ['THUNDERPAW_SCOPE'])/'staged/server/Spell.dbc').read_bytes()
magic,n,f,z,pool=struct.unpack_from('<4s4I',raw);assert magic==b'WDBC'
dbc={str(struct.unpack_from('<I',raw,20+i*z)[0]):struct.unpack_from('<'+'I'*f,raw,20+i*z) for i in range(n)}
rank_controls={}
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
 first,ident,rank=map(int,line.split());rank_controls.setdefault(first,[]).append(ident)
for chain in rank_controls.values():
 if any(str(ident) in records for ident in chain):
  for ident in chain:
   if str(ident) not in records:records[str(ident)]={'fields':dbc[str(ident)]}
setup=[]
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
assert len(rows)==52 and all(len(r)==16 for r in rows)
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
group_data=json.loads((scope/'native-slow-groups.json').read_text())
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

with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True,env=dict(os.environ,STORM_RANK_OUTPUT=os.environ.get('STORM_RANK_OUTPUT','/out/thunderpaw-slow-ranks.json')))
print('PASS complete native SQL proc hydration/validation/rank loop for all captured rows (exact count asserted), repeat load, real DBC chance/flag fallback and complete native event admission. Improved Stormstrike50/100%cast-only root/replacement paths, rejected helper-hit/unrelated/auto events, recursive authorized-origin interface; StaticShock5/10/15%melee hit eligibility checked. SQL transport, origin ownership service, RNG/cooldown clock and aura execution remain adapters/separate gates; native auto-generation is covered independently.')

print('PASS full native SpellMgr group loading/rank validation/recursive membership and stack-rule construction on54capturedmembers/53nativeaccepted/12rules; exact foreign EtherealGuard300969 rejection asrank2under300968 recorded, repeat reload, Bloodlust/Heroism-family overlap, nested Kings/Sanctuary and Demo/Weakness, negative threat strongest-only and wrong-effect controls. Full native ranks/proc hydration retained. SQL transport adapted; final aura installation/removal and group consumers remain separate gates.')

print('PASS connected native full group/rank load -> highest-slow selector -> AuraEffect speed handler -> Unit attack-time and timer math:9ThunderClapranks/10-14-17-20%time slows, stronger/lower/FrostFever replacement/removal, unrelated Bloodlust30%haste coexistence, ThunderClap2meleeattacks/rangedunchanged,Bloodlustall3/timerphasepreservedwithin1integer-mspernativemodifier. Aura/vector/unitfield transport adapted; native aura amount modifiers and final combat swing delivery separate.')

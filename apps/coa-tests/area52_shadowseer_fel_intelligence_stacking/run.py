from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();header=(root/'src/server/game/Spells/SpellMgr.h').read_text()
methods='\n'.join(block(mgr,key) for key in ['bool SpellMgr::IsSpellMemberOfSpellGroup(','SpellGroupSpellMapBounds SpellMgr::GetSpellGroupSpellMapBounds(','void SpellMgr::GetSetOfSpellsInSpellGroup(SpellGroup group_id, std::set<uint32>& foundSpells) const','void SpellMgr::GetSetOfSpellsInSpellGroup(SpellGroup group_id, std::set<uint32>& foundSpells,','SpellGroupStackRule SpellMgr::CheckSpellGroupStackRules(','SpellGroupStackRule SpellMgr::GetSpellGroupStackRule('])
methods+='\n'+block(unit,'bool Unit::IsHighestExclusiveAura(')+'\n'+block(unit,'bool Unit::IsHighestExclusiveAuraEffect(')
switch=block(aura[aura.index('bool Aura::CanStackWith('):],'    switch (sSpellMgr->CheckSpellGroupStackRules(').replace('m_spellInfo','incoming')
rank=block(aura[aura.index('bool Aura::CanStackWith('):],'    if (m_spellInfo->IsRankOf(existingSpellInfo)').replace('m_spellInfo','incoming');multi=block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsMultiSlotAura(')
graph=json.loads((scope/'complete-spell-group-graph.json').read_text());rows=[tuple(map(int,line.split())) for line in graph['spell_group'].splitlines()];rules=dict(tuple(map(int,line.split())) for line in graph['spell_group_stack_rules'].splitlines());selected=[row for row in rows if row[0] in [1045,1046,1047,1048,1073]];assert selected==[(1045,52109),(1046,57658),(1047,48090),(1048,-1047),(1048,-1046),(1048,-1045),(1073,54424)] and rules[1048]==4 and rules[1046]==4
setup=''.join('manager.mSpellGroupSpell.emplace('+str(group)+','+str(spell)+');' for group,spell in selected)+'manager.mSpellGroupStack[1046]=SPELL_GROUP_STACK_RULE_EXCLUSIVE_HIGHEST;manager.mSpellGroupStack[1048]=SPELL_GROUP_STACK_RULE_EXCLUSIVE_HIGHEST;'
records=json.loads((scope/'dependency-records.json').read_text());fel=[int(i) for i,v in records.items() if v['name']=='Fel Intelligence'];assert len(fel)==5
for id in fel:
 f=records[str(id)]['fields'];assert f[71:73]==[65,65] and f[95:97]==[29,345] and f[110]==3 and f[86:88]==[1,1]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',block(header,'enum SpellGroupStackRule')+';').replace('@METHODS@',methods).replace('@SWITCH@',switch).replace('@RANK@',rank).replace('@MULTI@',multi).replace('@SETUP@',setup)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native FelIntelligence/Pact/Flametongue/TotemWrath recursivegroup rule, bothorders/AFPonly/legacycontrol and UnitIsHighestExclusiveAura/Effect actual345SP/29INT stronger/weaker/equal/ownerarea retention. All5rank metadata asserted; native rank loader separately proves54424root. Spellgroup/aura container/worldfield transports adapted.')

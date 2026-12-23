from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();mh=(root/'src/server/game/Spells/SpellMgr.h').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/game/Spells/SpellInfo.h').read_text();native='\n'.join(block(mgr,key) for key in ['bool SpellMgr::IsSpellMemberOfSpellGroup(','SpellGroupSpellMapBounds SpellMgr::GetSpellGroupSpellMapBounds(','void SpellMgr::GetSetOfSpellsInSpellGroup(SpellGroup group_id, std::set<uint32>& foundSpells) const','void SpellMgr::GetSetOfSpellsInSpellGroup(SpellGroup group_id, std::set<uint32>& foundSpells,','bool SpellMgr::IsEffectInSameEffectStackGroup(','bool SpellMgr::AddSameEffectStackRuleSpellGroups(','void SpellMgr::LoadSpellGroupStackRules('])
native+='\n'+'\n'.join(block(unit,key) for key in ['float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function','static bool IsAscensionPvpTuningAura(','static bool IsAscensionTuningDamageTakenSource('])
damage=block(unit,'uint32 Unit::SpellDamageBonusTaken(Unit* caster, SpellInfo const* spellProto, uint32 pdamage, DamageEffectType damagetype, uint32 stack, float* agilityDamage)');prefix=damage[damage.index('{')+1:damage.index('    int32 TakenTotal = 0;')];start=damage.index('    TakenTotalMod *= GetTotalAuraMultiplier(');end=damage.index('    if (Player* player',start);consumer='uint32 Unit::DamageTaken(Unit* caster,SpellInfo const* spellProto,uint32 pdamage,DamageEffectType damagetype)const{'+prefix+'float TakenTotalMod=1;'+damage[start:end]+'return uint32(float(pdamage)*TakenTotalMod);}'
corrections=(root/'src/server/game/Spells/SpellInfoCorrections.cpp').read_text();correction='ApplySpellFix({ 51735, 51734, 51726 }, '+block(corrections[corrections.index('    ApplySpellFix({ 51735, 51734, 51726 },'):],'[](SpellInfo* spellInfo)')+');'
fixture=json.loads((scope/'curse-group-controls.json').read_text());assert fixture['control_override_count']==0 and fixture['rules']=='1101\t3\n';records=fixture['records'];setup=[];groups=[];roots={}
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
 first,id,rank=map(int,line.split());roots[id]=first
for line in fixture['members'].splitlines():
 group,id=map(int,line.split());assert id>0;groups.append('manager.mSpellGroupSpell.emplace('+str(group)+','+str(id)+');manager.inverse.emplace('+str(id)+','+str(group)+');')
for key,row in records.items():
 r=row['fields'];setup.append('{auto&s=manager.rows['+key+'];s.Id='+key+';s.first='+str(roots.get(int(key),int(key)))+';s.SpellFamilyName='+str(r[208])+';s.SpellFamilyFlags={'+','.join(map(str,r[209:212]))+'};')
 for i in range(3):setup.append('s.Effects['+str(i)+']={'+','.join(map(str,[r[71+i],r[95+i],r[110+i],r[80+i]-(4294967296 if r[80+i]>=2147483648 else 0)+r[74+i]]))+'};')
 setup.append('}')
names=set(re.findall(r'\b(?:SPELL_AURA|SPELL_ATTR[0-9]+)_[A-Z0-9_]+\b',native+consumer+correction));constants=[]
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
enums=block(mh,'enum SpellGroupStackRule')+';'
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@CONSTANTS@',''.join(constants)).replace('@NATIVE@',native).replace('@CONSUMER@',consumer).replace('@SETUP@',''.join(setup)).replace('@GROUPS@',''.join(groups)).replace('@CORRECTION@',correction)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS complete native LoadSpellGroupStackRules, group membership/recursiveexpansion/effectadmission/AddSameEffect grouping and UnitGetTotalAuraMultiplier, exact damage-source eligibility and native damage-taken earlyguards+schoolfiltered consumer. Capturedcomplete1101rule3 fourroots/all12ranks/nooverride, actualEboncorrection executes. All5Curseranks6/8/9/10/10%, all7schools/mixedschools, everypair among12grouprecords givesstrongest notmultiplication, equal/lower/removal/restore/unrelated5%/independent90%reduction/player+NPCattacker controls; duplicate/reload/emptyrule/invalidrule diagnostics. SQLmap transport and unrelatedaura/world fields adapted; otherdamageTaken stages and resistance mitigation separatelyqualified.')

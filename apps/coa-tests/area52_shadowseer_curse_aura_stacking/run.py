from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
aura=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();ih=(root/'src/server/game/Spells/SpellInfo.h').read_text();defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/game/Spells/SpellMgr.h').read_text()+ih
classification=block(block(info,'SpellSpecificType SpellInfo::LoadSpellSpecific('),'        case SPELLFAMILY_WARLOCK:');native='SpellSpecificType SpellInfo::LoadSpellSpecific()const{switch(SpellFamilyName){'+classification+'}return SPELL_SPECIFIC_NORMAL;}\n'+'\n'.join(block(info,key) for key in ['SpellSpecificType SpellInfo::GetSpellSpecific(','bool SpellInfo::IsAuraExclusiveBySpecificWith(','bool SpellInfo::IsAuraExclusiveBySpecificPerCasterWith(','bool SpellInfo::IsRankOf(','bool SpellInfo::IsDifferentRankOf(','bool SpellInfo::IsMultiSlotAura('])+'\n'+block(aura,'bool Aura::AscensionSharesSpecificSlot(')+'\n'+block(aura,'bool Aura::CanStackWith(')
names=set(re.findall(r'\b(?:SPELL_AURA|SPELLFAMILY|SPELL_ATTR[0-9]+)_[A-Z0-9_]+',native));names.update(['SPELL_ATTR0_PASSIVE','DISPEL_CURSE']);constants=[block(ih,'enum SpellSpecificType')+';',block((root/'src/server/game/Spells/SpellMgr.h').read_text(),'enum SpellGroupStackRule')+';']
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());ids=next(row for row in q if row['key']=='ability:2765')['all_ranks'];setup=[]
for id in ids:
 r=records[str(id)]['fields'];assert r[208]==5 and r[2]==2 and not(r[5]&0x44);setup.append('{auto&s=rows['+str(id)+'];s.Id='+str(id)+';s.root=&rows[1490];s.Dispel='+str(r[2])+';s.attrs='+str(r[4])+';s.attrs3='+str(r[7])+';s.SpellFamilyName='+str(r[208])+';s.SpellFamilyFlags={'+','.join(map(str,r[209:212]))+'};')
 for i in range(3):setup.append('s.Effects['+str(i)+'].ApplyAuraName='+str(r[95+i])+';s.Effects['+str(i)+'].TriggerSpell='+str(r[116+i])+';')
 setup.append('s._spellSpecific=s.LoadSpellSpecific();assert(s._spellSpecific==SPELL_SPECIFIC_CURSE);}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@FUNCTIONS@',native).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native AuraCanStackWith/AscensionSharesSpecificSlot, native rank/multislot and Warlock-specific classification/cache/exclusivity/percaster methods: all5CurseElements25rankpairs same/foreign caster rejectcoexistence, selfinstance accepted, anotherCurse syntheticcontrol exclusive per caster butforeign/unrelated permitted. No selectedStingSpecialist/Curseweaver source, native slotclass compiled/executed noempower path. Capturedgroup1101rule3 simulateddispatch (separatefullnativeloader qualified), vehicle/item/world/aura-owner transport adapted; no newrepair.')

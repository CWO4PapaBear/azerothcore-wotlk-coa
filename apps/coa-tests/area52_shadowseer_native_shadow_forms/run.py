from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
take=extract((root/'src/server/game/Spells/Spell.cpp').read_text(),'bool Spell::TakeReagents(')
shape=extract((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'SpellCastResult SpellInfo::CheckShapeshift(')
definitions=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text()+(root/'src/server/game/Entities/Unit/UnitDefines.h').read_text()
names=['SPELL_EFFECT_HEAL','SPELL_EFFECT_HEAL_PCT','SPELL_EFFECT_HEAL_MAX_HEALTH','SPELL_EFFECT_LEARN_SPELL','SPELL_AURA_PERIODIC_HEAL','SPELL_AURA_MOD_SHAPESHIFT','SPELL_ATTR0_NOT_SHAPESHIFTED','SPELL_ATTR0_PASSIVE','SPELL_ATTR2_ALLOW_WHILE_NOT_SHAPESHIFTED','SHAPESHIFT_FLAG_STANCE','SHAPESHIFT_FLAG_CAN_ONLY_CAST_SHAPESHIFT_SPELLS','ITEM_FLAG_NO_REAGENT_COST']
constants=[]
for name in names:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',definitions);assert m,name
 constants.append('constexpr uint32 '+name+'='+m[1]+';')
raw=(scope/'dbc/SpellShapeshiftForm.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);native_forms={r[0]:r for r in struct.iter_unpack('<'+str(f)+'I',raw[20:20+n*z])};assert 28 in native_forms;shadow_flags=native_forms[28][19]
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());rows=[];forms=[]
for entry in queue:
 if entry['kind']!='ability':continue
 for id in entry['all_ranks']:
  r=records[str(id)]['fields'];reagents=[(x^0x80000000)-0x80000000 for x in r[52:60]]
  assert not any(x>0 and n for x,n in zip(reagents,r[60:68]))
  rows.append('{SpellInfo info;info.Id='+str(id)+';info.Reagent={'+','.join(map(str,reagents))+'};info.ReagentCount={'+','.join(map(str,r[60:68]))+'};Player actor;Spell cast;cast.m_caster=&actor;cast.m_spellInfo=&info;assert(cast.TakeReagents());assert(actor.removed.empty()&&actor.quests==0&&!actor.recovery&&!actor.session.kicked&&Area52::Wallet::calls==0);}')
  forms.append('{SpellInfo info;info.Id='+str(id)+';info.Attributes='+str(r[4])+';info.AttributesEx2='+str(r[6])+';info.Stances='+str(r[12]+(r[13]<<32))+'ULL;info.StancesNot='+str(r[14]+(r[15]<<32))+'ULL;sSpellShapeshiftFormStore.row.flags1='+str(shadow_flags)+'u;for(uint32 form:{0u,28u}){auto result=info.CheckShapeshift(form);if(result!=SPELL_CAST_OK)std::fprintf(stderr,"spell%u form%u result%d\\n",info.Id,form,result);assert(result==SPELL_CAST_OK);}info.StancesNot|=1ULL<<27;assert(info.CheckShapeshift(28)==SPELL_FAILED_NOT_SHAPESHIFT);}')

raw=(scope/'dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);controls={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z]) if r[0] in [585,14914,2050,2060,2061,5185,635]};assert len(controls)==7
for id,r in controls.items():
 forms.append('{SpellInfo info;info.Id='+str(id)+';info.Attributes='+str(r[4])+';info.AttributesEx2='+str(r[6])+';info.Stances='+str(r[12]+(r[13]<<32))+'ULL;info.StancesNot='+str(r[14]+(r[15]<<32))+'ULL;sSpellShapeshiftFormStore.row.flags1='+str(shadow_flags)+'u;assert(info.CheckShapeshift(0)==SPELL_CAST_OK);assert(info.CheckShapeshift(28)==SPELL_FAILED_NOT_SHAPESHIFT);}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('#include <array>','#include <array>\n#include <cstdio>').replace('@CONSTANTS@','\n'.join(constants)).replace('@TAKE@',take).replace('@SHAPE@',shape).replace('@ROWS@','\n'.join(rows)).replace('@FORMS@','\n'.join(forms))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native CheckShapeshift for',len(forms),'original ability rank records in normal and actual mounted Shadowform28 flags',shadow_flags,'; explicit forbidden-form negative for each. Also native TakeReagents unchanged positive/negative controls. Inventory services adapted; other unselected forms deliberately outside this gate.')

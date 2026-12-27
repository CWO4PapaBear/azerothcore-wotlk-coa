from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(text,key):
 a=text.index(key);b=text.index('{',a)+1;n=1
 while n:n+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def dbc(path):
 data=path.read_bytes();magic,n,f,z,s=struct.unpack_from('<4s4I',data);assert magic==b'WDBC' and len(data)==20+n*z+s
 return {r[0]:r for r in struct.iter_unpack('<'+str(z//4)+'I',data[20:20+n*z])}
before=dbc(scope/'dbc/Spell.dbc');after=dbc(scope/'staged/server/Spell.dbc');shapes=dbc(scope/'dbc/SpellShapeshiftForm.dbc')
assert all(len(r)==234 for r in after.values());assert set(after)-set(before)=={987620,987621,987622,987623}
frostbrand={8033,8038,10456,16355,16356,25500,58794,58795,58796}
def description(path):
 data=path.read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',data);pool=data[20+n*z:]
 return {r[0]:re.sub(r'\s*@ext:\|c[0-9a-fA-F]{8}(?:VERIFIED|CERTIFIED)\|r:ext@','',pool[r[170]:pool.index(0,r[170])].decode()).rstrip() for r in struct.iter_unpack('<'+str(z//4)+'I',data[20:20+n*z])}
oldtext=description(scope/'dbc/Spell.dbc');newtext=description(scope/'staged/server/Spell.dbc')
assert {i for i in before if before[i][:170]+before[i][171:]!=after[i][:170]+after[i][171:] or oldtext[i]!=newtext[i]}=={2983,8696,11305,86358,86380,997129,997121,81111,92832,830822,30798,830798,965986,17003,17004,17005}|frostbrand
for i in frostbrand|{81111}:assert {j for j,(a,b) in enumerate(zip(before[i],after[i])) if a!=b}=={170}
for i in [17003,17004,17005]:
 assert {j for j,(a,b) in enumerate(zip(before[i],after[i])) if a!=b and j!=170}=={96,97}
 assert oldtext[i]==newtext[i]
assert {j for j,(a,b) in enumerate(zip(before[830822],after[830822])) if a!=b}=={170}
assert {j for j,(a,b) in enumerate(zip(before[997121],after[997121])) if a!=b}=={72,74,80,95,96,113,117,170}
for i in [2983,8696,11305,86380]:assert {j for j,(a,b) in enumerate(zip(before[i],after[i])) if a!=b}=={6,12,170}
assert {j for j,(a,b) in enumerate(zip(before[86358],after[86358])) if a!=b}=={170}
assert all(after[i][12]==144 and after[i][95]==275 and after[i][4]&64 and after[i][4]&128 for i in [987620,987621])
assert all(after[i][41]==0 and after[i][46]==1 for i in [987620,987621])
original=json.loads((scope/'build.decoded.json').read_text());candidate=json.loads((scope/'staged/build.candidate.json').read_text())
assert {k for k in original if original[k]!=candidate[k]}=={'Description'}
summary=json.loads((scope/'creation-reference.json').read_text())['rows'][0]['strings']['53']
assert candidate['Description'].split('\n\n### ROTATION',1)[0]=='### OVERVIEW\n'+summary
assert original['Description'].split('\n\n### ROTATION',1)[1].replace('If Voltaic Discharge >= 3','If Volatile Discharge > 3')==candidate['Description'].split('\n\n### ROTATION',1)[1]
info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();shared=(root/'src/server/shared/SharedDefines.h').read_text();enums=(root/'src/server/shared/DataStores/DBCEnums.h').read_text()
def number(name):
 match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',shared+'\n'+enums+'\n'+(root/'src/server/game/Entities/Unit/UnitDefines.h').read_text());assert match,name
 return int(match[1],0)
constants='enum SpellAttr0{SPELL_ATTR0_NOT_SHAPESHIFTED='+str(number('SPELL_ATTR0_NOT_SHAPESHIFTED'))+'};\nenum SpellAttr2{SPELL_ATTR2_ALLOW_WHILE_NOT_SHAPESHIFTED='+str(number('SPELL_ATTR2_ALLOW_WHILE_NOT_SHAPESHIFTED'))+'};\n'
for name in ['SHAPESHIFT_FLAG_STANCE','SHAPESHIFT_FLAG_CAN_ONLY_CAST_SHAPESHIFT_SPELLS','SPELL_EFFECT_HEAL','SPELL_EFFECT_HEAL_PCT','SPELL_EFFECT_HEAL_MAX_HEALTH','SPELL_EFFECT_LEARN_SPELL']:
 constants+='constexpr unsigned '+name+'='+str(number(name))+';\n'
rows=[]
queue=json.loads((scope/'queue.json').read_text())
shaman_ids={i for r in queue if r['root'] in [403,51490] for i in r['all_ranks']}
for i in sorted({2983,8696,11305,86358,86380,46968,421,133,324,8004,1064,987620,987621}|shaman_ids):
 a=after[i];b=before.get(i,a)
 rows.append('{'+','.join(map(str,[i,a[4],a[6],a[12],a[14],a[208],a[209],a[210],a[211],a[122],a[123],a[124],b[4],b[6],b[12],b[14]]))+'}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@SHAMAN_IDS@',','.join(map(str,sorted(shaman_ids)))).replace('@CONSTANTS@',constants).replace('@CHECK@',block(info,'SpellCastResult SpellInfo::CheckShapeshift(')).replace('@AFFECTED@',block(info,'bool SpellInfo::IsAffected(')).replace('@REMOVAL@',block(aura,'bool Aura::IsRemovedOnShapeLost(')).replace('@ROWS@',','.join(rows)).replace('@SHAPES@',','.join('{'+str(i)+',{'+str(shapes[i][19])+'}}' for i in [1,2,3,4,5,8,16,17,18,19,27,29,31] if i in shapes))
grants=(root/'src/server/coa/AscensionMysticSpellGrants.h').read_text();assert '{997129, 987620, 5487}' in grants and '{997129, 987621, 5487}' in grants
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();assert 'if (checkForm && sScriptMgr->CanIgnoreShapeshift(this))' in (root/'src/server/game/Spells/Spell.cpp').read_text()
assert 'if (spellInfo->Stances & (uint64(1) << (GetMiscValue() - 1)))' in effects
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual CheckShapeshift and IsAffected and IsRemovedOnShapeLost: Sprint/Avatar failing baselines, Bear/DireBear/Cat access without losing humanoid access; existing Heroic Leap access; other-form restrictions preserved. Lei Shen helper masks allow only Lightning Bolt/Thunderstorm/Shockwave families in Bear/DireBear and lose their permission on exit. Raw data paired-field scope checked. Native grant ownership, passive activation, client transport and full integration build remain separate gates; no live gameplay claim.')

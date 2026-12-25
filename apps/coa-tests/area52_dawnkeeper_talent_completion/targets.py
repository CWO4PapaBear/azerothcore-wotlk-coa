from pathlib import Path
import json,os,re,struct,tempfile,subprocess
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text())
raw=(scope/'dbc/Spell.dbc').read_bytes();_,n,f,z,ss=struct.unpack_from('<4s4I',raw);pool=raw[20+n*z:]
for fields in struct.iter_unpack('<234I',raw[20:20+n*z]):
 offset=fields[136];name=pool[offset:pool.find(b'\0',offset)].decode(errors='replace')
 if name in ['Divine Hymn','Circle of Healing','Greater Heal']:records[str(fields[0])]={'name':name,'fields':list(fields)}
source=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();setup=[];roots={}
for first,id,rank in json.loads((scope/'ranks-effective-dawnkeeper.json').read_text()):
 roots[id]=first
for id,v in records.items():
 r=v['fields'];setup.append('{auto&s=manager.rows['+id+'];s.Id='+id+';s.SpellFamilyName='+str(r[208])+';s.SpellFamilyFlags={'+','.join(str(x)+'u' for x in r[209:212])+'};s.AttributesEx3='+str(r[7])+'u;')
 for i in range(3):setup.append('s.Effects['+str(i)+']={'+','.join(str(x)+'u' for x in [r[71+i],r[95+i],r[116+i]])+',{'+','.join(str(x)+'u' for x in r[122+3*i:125+3*i])+'},'+str(struct.unpack('<i',struct.pack('<I',r[110+i]))[0])+'};')
 setup.append('}')
for id,first in roots.items():setup.append('manager.roots['+str(id)+']='+str(first)+';')
raw=(scope/'dbc/SpellAffect.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert f==3
for r in struct.iter_unpack('<3I',raw[20:20+n*z]):
 if r[1] in [20237,20238,20239,20359,20360,20361,27789,27790,827790,63731,63735,63734,31834]:setup.append('affects.push_back({'+str(r[1])+'u,'+str(r[2])+'u});')
expected={920237:{635,19750,20473,25912,25914,760106,954801,954848,954849,954927,954928,954929,954930,954931,954932},920359:{635,19750,20473,25912,25914,760106},916266:{},947509:{47509},965385:{53563}}

for id in [20237,20238,20239]:expected[id]=expected[920237]
for id in [20359,20360,20361]:expected[id]=expected[920359]
for id in [27789,27790,827790]:expected[id]=set()
for id in [63731,63735,63734]:expected[id]={2060,596}
expected[31834]={635,596}
cases=[]
for id,slots in [(i,[0]) for i in [20237,20238,20239,20359,20360,20361]]+[(i,[1]) for i in [27789,27790,827790]]+[(i,[0,1]) for i in [63731,63735,63734]]+[(31834,[0])]:
 for slot in slots:
  tests=[]
  for target,record in records.items():
   name=record['name'];first=roots.get(int(target),int(target));want=first in expected[id]
   if id in [63731,63735,63734]:want=record['fields'][208]==6 and (name=='Prayer of Healing' or (name=='Greater Heal' and bool(record['fields'][209]&4096)))
   if id in [27789,27790,827790]:
    want=record['fields'][208]==6 and name in ['Prayer of Healing','Holy Nova','Divine Hymn','Circle of Healing']
    if not any(record['fields'][92:95]):continue
   if id==965385 and slot==1 and first in [53652,53653,53654]:want=True
   if id==916266:want=name in (['Earthliving Weapon (Passive)','Frostbrand Weapon (Passive)'] if slot==0 else ['Flametongue Weapon (Passive)'])
   tests.append('check('+target+'u,'+str(want).lower()+');')
  op=records[str(id)]['fields'][110+slot]
  cases.append('{SpellModifier mod;mod.spellId='+str(id)+';mod.op='+str(op)+';mod.mask=manager.rows.at('+str(id)+').Effects['+str(slot)+'].SpellClassMask;auto check=[&](unsigned id,bool expected){bool actual=manager.rows.at(id).IsAffectedBySpellMod(&mod);if(actual!=expected)std::fprintf(stderr,"modifier%u target%u expected%u actual%u\\n",mod.spellId,id,expected,actual);assert(actual==expected);};'+'\n'.join(tests)+'}')
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
names=['SPELL_EFFECT_SCHOOL_DAMAGE','SPELL_EFFECT_WEAPON_DAMAGE','SPELL_EFFECT_WEAPON_DAMAGE_NOSCHOOL','SPELL_EFFECT_NORMALIZED_WEAPON_DMG','SPELL_EFFECT_HEALTH_LEECH','SPELL_AURA_PERIODIC_DAMAGE','SPELL_AURA_PERIODIC_DAMAGE_PERCENT','SPELL_AURA_PERIODIC_LEECH'];constants=[]
for name in names:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defs);assert m;constants.append('constexpr unsigned '+name+'='+m[1]+';')
code=Path(__file__).with_name('targets.cpp').read_text().replace('@FUNCTIONS@','\n'.join(block(source,k) for k in ['std::unordered_map<uint32, std::vector<int32>> const& SpellAffectTargets()','bool SpellInfo::IsAffected(','bool SpellInfo::IsAffectedBySpellMods(','bool SpellInfo::IsAffectedBySpellMod('])).replace('@DAMAGEFUNCTION@',block(source,'    bool DealsDamage(')).replace('@CONSTANTS@','\n'.join(constants)).replace('@SETUP@','\n'.join(setup)).replace('@CASES@','\n'.join(cases))

with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native SpellInfo target-modifier admission for all ranks HealingLight/SanctifiedLight and HolyReach radius against captured records plus all mounted CircleOfHealing/DivineHymn variants. Actual SpellAffect table and family masks; modifier creation/arithmetic and final area grid separate.')

from pathlib import Path
import json,os,re,struct,tempfile,subprocess
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text());source=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();setup=[];roots={}
for first,id,rank in json.loads((scope/'ranks-effective-dawnkeeper.json').read_text()):
 roots[id]=first
for id,v in records.items():
 r=v['fields'];setup.append('{auto&s=manager.rows['+id+'];s.Id='+id+';s.SpellFamilyName='+str(r[208])+';s.SpellFamilyFlags={'+','.join(str(x)+'u' for x in r[209:212])+'};s.AttributesEx3='+str(r[7])+'u;')
 for i in range(3):setup.append('s.Effects['+str(i)+']={'+','.join(str(x)+'u' for x in [r[71+i],r[95+i],r[116+i]])+',{'+','.join(str(x)+'u' for x in r[122+3*i:125+3*i])+'},'+str(struct.unpack('<i',struct.pack('<I',r[110+i]))[0])+'};')
 setup.append('}')
for id,first in roots.items():setup.append('manager.roots['+str(id)+']='+str(first)+';')
raw=(scope/'dbc/SpellAffect.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert f==3
for r in struct.iter_unpack('<3I',raw[20:20+n*z]):
 if r[1] in [920237,920359,916266,947509,965385]:setup.append('affects.push_back({'+str(r[1])+'u,'+str(r[2])+'u});')
expected={920237:{635,19750,20473,25912,25914,760106,954801,954848,954849,954927,954928,954929,954930,954931,954932},920359:{635,19750,20473,25912,25914,760106},916266:{},947509:{47509},965385:{53563}}
cases=[]
for id,slots in [(920237,[0]),(920359,[0]),(916266,[0,1]),(947509,[0]),(965385,[0,1])]:
 for slot in slots:
  tests=[]
  for target,record in records.items():
   name=record['name'];first=roots.get(int(target),int(target));want=first in expected[id]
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
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=effects.index('    if (((GetId() == 956339');b=effects.index('    return amount;',a);scaling=effects[a:b];amounts=[]
for id in [920237,920359,916266,947509,965385]:
 r=records[str(id)]['fields']
 for slot in range(3):
  if r[71+slot]!=6:continue
  bp=struct.unpack('<i',struct.pack('<I',r[80+slot]))[0];amount=bp+r[74+slot];amounts.append('{%du,%du,%du,%du,%d,{%du,%du,%du}}'%((id,slot,r[95+slot],r[110+slot],amount)+tuple(r[122+3*slot:125+3*slot])))
amountcode=Path(__file__).with_name('amounts.cpp').read_text().replace('CALCULATE',block(effects,'void AuraEffect::CalculateSpellMod()')).replace('SCALING',scaling).replace('CASECOUNT',str(len(amounts))).replace('CASES',','.join(amounts))
with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 for name,body in [('targets',code),('amounts',amountcode)]:
  (p/(name+'.cpp')).write_text(body);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/(name+'.cpp')),'-o',str(p/name)],check=True);subprocess.run([str(p/name)],check=True)
print('PASS native SpellInfo family/SpellAffect targeting for HealingLight,SanctifiedLight,ElementalWeapons against all captured records; actual AuraEffect CalculateSpellMod and native stack amount calculation for1..3copies and recalculation to1. World,aura stores and cast delivery adapted; equipment refresh/cleanup separate.')

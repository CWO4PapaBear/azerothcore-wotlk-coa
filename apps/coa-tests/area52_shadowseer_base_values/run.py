from pathlib import Path
import json,os,struct,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text();native=block(s,'int32 SpellEffectInfo::CalcValue(')+'\n'+block(s,'int32 SpellEffectInfo::CalcBaseValue(')+'\n'+block((ROOT/'src/server/coa/Area52Worldforged.inc').read_text(),'int32 WorldforgedAmount(');defs=(ROOT/'src/server/shared/SharedDefines.h').read_text()+(ROOT/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();constants=[]
for name in sorted(set(re.findall(r'\bSPELL_(?:AURA|EFFECT|ATTR[0-9]+)_[A-Z0-9_]+\b',native))):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for key,entry in records.items():
 r=entry['fields']
 for i in range(3):
  if not r[71+i]:continue
  per=struct.unpack('<f',struct.pack('<I',r[77+i]))[0];signed=lambda n:n if n<2147483648 else n-4294967296
  cases.append('{'+','.join(map(str,[int(key),r[37],r[38],r[39],i,r[71+i],r[95+i],signed(r[80+i]),signed(r[74+i])]))+','+repr(per)+'f}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native).replace('@CASES@',','.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(ROOT/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
(scope/'base-value-receipt.json').write_text(json.dumps({'status':'PASSED','effects':len(cases),'levels':[1,80],'native_functions':['SpellEffectInfo::CalcValue','SpellEffectInfo::CalcBaseValue'],'limits':'Player-controlled neutral BG/script/combo/spellmod services. Native DBC-to-base level/random math and exact recoil custom basepoint roundtrip execute; stat scaling, crit, mitigation and trigger routing qualified separately.'},indent=2));print('PASS',len(cases),'actual recursive effect records through whole native CalcValue/CalcBaseValue, all80 player levels and random endpoints; null-caster base controls and exact resolved-damage recoil roundtrip. No gameplay claim.')

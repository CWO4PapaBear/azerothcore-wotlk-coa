from pathlib import Path
import hashlib,json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
inc=(root/'src/server/coa/Area52Worldforged.inc').read_text();epic=(root/'src/server/coa/AscensionMysticKnightEpics.cpp').read_text();world=block(epic,'class EpicWorld')+';';hook=block(epic,'    void OnLoadSpellCustomAttr(');hook=hook[:hook.index('        ConfigureWorldforged(info);')+len('        ConfigureWorldforged(info);')]+'\n    }';configure=block(inc,'void ConfigureWorldforged(')
neutral='\n'.join('void '+name+'(SpellInfo*){}' for name in re.findall(r'\b(Configure[A-Za-z0-9]+)\(info\)',hook) if name!='ConfigureWorldforged')
definitions=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/SpellInfo.h').read_text();constants=[]
for name in ['SPELL_EFFECT_APPLY_AURA','SPELL_AURA_DUMMY','SPELL_AURA_MOD_STAT','SPELL_ATTR4_AURA_EXPIRES_OFFLINE','SPELL_ATTR0_CU_FORCE_AURA_SAVING']:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',definitions+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text());assert m,name;constants.append('constexpr std::uint64_t '+name+'='+m[1]+'ULL;')
records=json.loads((scope/'dependency-records.json').read_text());ids=[781504,781300,780999,781301,781505];setup=[]
for id in ids:
 r=records[str(id)]['fields'];setup.append('{auto& s=original['+str(id)+'];s.Id='+str(id)+';s.ProcFlags='+str(r[34])+';')
 for i in range(3):setup.append('s.Effects['+str(i)+']={'+str(r[71+i])+','+str(r[95+i])+','+str(r[110+i])+','+str(r[116+i])+',{'+','.join(str(x)+'u' for x in r[122+3*i:125+3*i])+'}};')
 setup.append('}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@WORLD@',world).replace('@HOOK@',hook).replace('@CONFIGURE@',configure).replace('@NEUTRAL@',neutral).replace('@CONSTANTS@','\n'.join(constants)).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);result=subprocess.run([str(p/'test')],check=True,text=True,capture_output=True)
observed=[list(map(int,line.split())) for line in result.stdout.splitlines()];assert len(observed)==15
configured={str(id):dict(records[str(id)]) for id in ids}
for id,slot,effect,aura,misc,trigger,a,b,c in observed:
 fields=configured[str(id)]['fields']=list(configured[str(id)]['fields']);fields[71+slot]=effect;fields[95+slot]=aura;fields[110+slot]=misc;fields[116+slot]=trigger;fields[122+3*slot:125+3*slot]=[a,b,c]
(scope/'wizard-configured-metadata.json').write_text(json.dumps({'source_sha256':hashlib.sha256(inc.encode()).hexdigest(),'records':configured,'limits':'Actual earlyconfig/metadata prefix and ConfigureWorldforged executed; unrelated epics configuration neutral. Metadata source fields outside tested subset hydrated separately.'},indent=2))
print('PASS actual EpicWorld config guard→metadata hook prefix→ConfigureWorldforged before late owner readiness: raw beforeconfig, hero/live active, enable/classmodel/realmtype negatives; parent allapplyaura becomes dummy/no masks/triggers, helper/E1/E2 disabled, offlineexpiration/forcesaving flags exact. Observed native configured rows exported for full CalculateSpellMod no-self-modification tests.')

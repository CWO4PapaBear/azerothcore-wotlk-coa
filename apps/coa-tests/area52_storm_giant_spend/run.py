
from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
s=(root/'src/server/game/Spells/Spell.cpp').read_text();a=s.index('void Spell::TakePower(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text())
ids={spell for item in queue if item['kind']=='ability' for spell in item['all_ranks']};ids.update(spell for first,spell,rank in ranks if first in [978823,978826]);assert len(ids)==212
cases=[]
for spell in sorted(ids):
 r=records[str(spell)]['fields'];power=r[41] if r[41]<2147483648 else r[41]-4294967296;assert power in [-2,0,1]
 cases.append(f'Run({spell},{power},{r[42]+r[204]*(10 if power==-2 else 20 if power==0 else 50)});')
old=(root/'apps/coa-tests/area52_steward_power_spend/run.py').read_text();start=old.index("code=r'''")+len("code=r'''");code=old[start:old.index("'''.replace",start)]
code=code.replace('int mana=10000,spent=0,last=0;','int mana=10000,spent=0,last=0,health=10000,healthSpent=0,refundCalls=0;bool refund=false;')
code=code.replace('void ApplySpellMod(uint32,int,uint32&,Spell*){}','void ApplySpellMod(uint32,int,uint32& cost,Spell*){++refundCalls;if(refund)cost/=2;}')
code=code.replace('int ModifyHealth(int n){return n;}','int ModifyHealth(int n){health+=n;healthSpent-=n;return n;}')
code=code.replace('int irand(int low,int){return low;}','int rngHigh=0;int irand(int low,int high){return rngHigh?high:low;}')
code=code.replace('uint32 GetUnitTargetGUID(){return 0;}','uint32 id=0;uint32 GetUnitTargetGUID(){return id;}')
start=code.index('void Run(');end=code.index('int main()',start)
code=code[:start]+r'''
void Run(uint32 id,int power,uint32 cost){
 Info info;info.Id=id;info.PowerType=power;
 for(int exclusion=0;exclusion<4;++exclusion){Player p;Spell spell{&p,&info,cost,nullptr,nullptr,{}, {}};if(exclusion==1)spell.m_triggeredByAuraSpell=&info;if(exclusion==2)spell.m_CastItem=&info;if(exclusion==3)p.cheat=true;spell.TakePower();
 int expected=exclusion?0:int(cost);assert(p.spent==(power==POWER_HEALTH?0:expected));assert(p.healthSpent==(power==POWER_HEALTH?expected:0));assert(p.last==((power==POWER_MANA&&expected)?12345:0));}
 if(power==POWER_RAGE){for(int miss=0;miss<=4;++miss)for(bool refund:{false,true})for(int high:{0,1}){
 Player p;p.refund=refund;rngHigh=high;Spell spell{&p,&info,cost,nullptr,nullptr,{17},{{17,miss}}};spell.TakePower();bool failed=miss==4;uint32 adjusted=failed&&refund?cost/2:cost;
 assert(p.spent==int(failed?(high?adjusted/4:0):cost));assert(p.refundCalls==int(failed));assert(p.last==0);assert(spell.m_powerCost==adjusted);
 }}
}
'''+code[end:]
code=code.replace('@FUNCTION@',s[a:b]).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native TakePower across212selected/granted ranks: mana/rage/health spending, mana five-second timestamp, item/aura-triggered/cheat exclusions, rage hit/block/absorb/reflect full spending and failed-hit random endpoints with/without refund modifier. Base costs are pinned to the separate native CalcPowerCost fixture. RNG/player storage/spellmod service are adapters; cast scheduling and individual refund-aura eligibility remain separate.')

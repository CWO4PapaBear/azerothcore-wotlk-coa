from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Spells/Spell.cpp').read_text();native=block(source,'if (std::vector<int32> const* spell_triggered = sSpellMgr->GetSpellLinked(m_spellInfo->Id))')
rows=[line.split('\t') for line in (scope/'sql/linked.tsv').read_text().splitlines()];records=json.loads((scope/'dependency-records.json').read_text());links=[]
for row in rows:
 origin,child,type=map(int,row[:3])
 if origin>0 and type==0 and records.get(str(origin),{}).get('name')=='Holy Nova':
  assert records[str(origin)]['fields'][71]==2 and records[str(child)]['fields'][71]==10
  links.append((origin,child))
assert len(links)==9
code=r"""
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using int32=std::int32_t;
struct Unit{unsigned calls=0,removed=0,last=0;Unit*recipient=nullptr;void RemoveAurasDueToSpell(unsigned n){removed=n;}void CastSpell(Unit*t,unsigned id,bool triggered){assert(triggered);++calls;last=id;recipient=t;}};
struct Info{unsigned Id;};
struct Manager{std::map<unsigned,std::vector<int>>links;std::vector<int>const*GetSpellLinked(unsigned id){auto it=links.find(id);return it==links.end()?nullptr:&it->second;}}manager,*sSpellMgr=&manager;
struct Targets{Unit*target=nullptr;Unit*GetUnitTarget(){return target;}};
struct Spell{Unit*m_caster;Info*m_spellInfo;Targets m_targets;void Finish(){@NATIVE@}};
int main(){Unit caster,other;Info info;Spell spell{&caster,&info,{}};@CASES@ info.Id=999;unsigned calls=caster.calls;spell.Finish();assert(caster.calls==calls);manager.links[999]={-123};spell.Finish();assert(caster.removed==123&&caster.calls==calls);}
""".replace('@NATIVE@',native).replace('@CASES@',''.join('manager.links['+str(origin)+']={'+str(child)+'};info.Id='+str(origin)+';for(Unit*t:{static_cast<Unit*>(nullptr),&other}){spell.m_targets.target=t;unsigned before=caster.calls;spell.Finish();assert(caster.calls==before+1&&caster.last=='+str(child)+'&&caster.recipient==(t?t:&caster));}' for origin,child in links))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS all9 actual HolyNova damage->heal SQL linked-casts through exact native finish dispatcher, explicit/self target routing, exactly one child per cast, unlinked and negative-removal controls. Heal/damage effect endpoints, eligibility/radius and coefficient consumers covered separately; no live cast claim.')

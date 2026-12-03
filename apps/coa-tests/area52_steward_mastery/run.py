from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/coa/AscensionFreePickRules.cpp').read_text()
def method(marker):
 a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
rows=json.loads(Path(__file__).with_name('mastery-records.json').read_text());init=[]
for r in rows:
 z='Entry e;e.Id='+str(r['id'])+';e.Spells={'+','.join(map(str,r['spells']))+'};'
 for src,dst in [('AE','AE'),('TE','TE'),('flags','Flags'),('level','Level'),('quality','Quality'),('qualityCost','QualityCost'),('group','Group'),('Class','Class'),('Tab','Tab'),('points','Points'),('requiredPoints','RequiredPoints')]:z+='e.'+dst+'='+str(r[src])+';'
 for src,dst in [('masteries','Masteries'),('required','Required'),('investment','Investment'),('connected','Connected')]:z+='e.'+dst+'={'+','.join(map(str,r[src]))+'};'
 init.append('{'+z+'c.Entries[e.Id]=e;}')
code=r'''
#include "AscensionFreePick.h"
#include <algorithm>
#include <cassert>
#include <string_view>
namespace AscensionFreePick {
@METHODS@
}
using namespace AscensionFreePick;
int main(){Catalog c;c.Budgets[1]={80,71};@INIT@
for(unsigned mastery:{1312u,1318u,1369u}){std::vector<KnownEntry> members;for(auto const&[id,e]:c.Entries)if(e.Masteries[0]==mastery)members.push_back({id,1});assert(members.size()>=3);for(auto const& member:members){auto selected=IncludeMemberMasteries(c,{member});assert(selected.size()==2&&selected[1].EntryId==mastery);assert(c.Entries.at(member.EntryId).AE==1);assert(Validate(c,80,{member}));auto again=IncludeMemberMasteries(c,selected);assert(again.size()==2);std::vector<KnownEntry> wanted;assert(PlanMasteryRemoval(c,selected,member.EntryId,wanted));assert(wanted.size()==1&&wanted[0].EntryId==mastery);assert(PlanMasteryRemoval(c,selected,mastery,wanted)&&wanted.empty());}
auto all=IncludeMemberMasteries(c,members);assert(all.size()==members.size()+1);assert(Validate(c,80,members));auto saved=c.Budgets[1];c.Budgets[1].AE=members.size();assert(!Validate(c,80,members));c.Budgets[1].AE=members.size()+1;assert(Validate(c,80,members));c.Budgets[1]=saved;
// Prove member quality exemption while retaining actual mastery quality cost.
auto altered=c;for(auto const& member:members)altered.Entries[member.EntryId].QualityCost=100;assert(Validate(altered,80,members));altered.Entries[mastery].QualityCost=100;assert(!Validate(altered,80,members));
std::vector<KnownEntry> wanted;assert(PlanMasteryRemoval(c,all,mastery,wanted)&&wanted.empty());assert(!PlanMasteryRemoval(c,{},mastery,wanted));}
}
'''.replace('@METHODS@','\n'.join(method(x) for x in ['Result Refuse(','Result::operator bool()','Result PlanMasteryRemoval(','std::vector<KnownEntry> IncludeMemberMasteries(','Result Validate('])).replace('@INIT@','\n'.join(init))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS exact3selected mastery families/10members native IncludeMemberMasteries/Validate/PlanMasteryRemoval: autoaddition/idempotence,1AE each+1mastery, membergem exemption, mastery own gem cost, member removal retains mastery, mastery removal removes dependents. Player spell synchronization covered separately by savedplan/login/lifecycle suites.')

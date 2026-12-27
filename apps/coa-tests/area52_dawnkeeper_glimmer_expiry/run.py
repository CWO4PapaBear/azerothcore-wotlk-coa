from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();header=(root/'src/server/game/Spells/Auras/SpellAuras.h').read_text()
native=block(unit,'void Unit::RemoveOwnedAura(AuraMap::iterator&')+'\n'+block(aura,'void Aura::UnregisterSingleTarget(')
assert 'bool IsExpired() const { return !GetDuration();}' in header
r=json.loads((scope/'dependency-records.json').read_text());raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);dur={x[0]:x[1] for x in struct.iter_unpack('<4i',raw[20:20+n*z])};duration=dur[r['979201']['fields'][40]];assert duration>0
code=r"""
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <vector>
using AuraRemoveMode=unsigned;
#define ASSERT(x) assert(x)
#define LOG_INFO(...) ((void)0)
#define LOG_ERROR(...) ((void)0)
struct Aura;struct Unit{using AuraMap=std::multimap<unsigned,Aura*>;AuraMap m_ownedAuras;std::vector<Aura*>m_removedAuras;std::list<Aura*>single;auto&GetSingleCastAuras(){return single;}void RemoveOwnedAura(AuraMap::iterator&,unsigned);};
struct Aura{unsigned id=979201;bool m_isSingleTarget=true,removed=false;int duration=@DURATION@;Unit*caster,*owner;bool IsRemoved(){return removed;}bool IsSingleTarget(){return m_isSingleTarget;}Unit*GetCaster(){return caster;}void SetIsSingleTarget(bool n){m_isSingleTarget=n;}void _Remove(unsigned){removed=true;}void UnregisterSingleTarget();bool IsExpired()const{return !GetDuration();}int GetDuration()const{return duration;}};
@NATIVE@
int main(){Unit caster,foreign,target;Aura a,b;a.caster=&caster;a.owner=&target;b.caster=&foreign;b.owner=&target;caster.single.push_back(&a);foreign.single.push_back(&b);target.m_ownedAuras.emplace(a.id,&a);target.m_ownedAuras.emplace(b.id,&b);a.duration=1;assert(!a.IsExpired());a.duration=0;assert(a.IsExpired());for(auto it=target.m_ownedAuras.begin();it!=target.m_ownedAuras.end();)if(it->second->IsExpired())target.RemoveOwnedAura(it,1);else ++it;assert(a.removed&&!a.IsSingleTarget()&&caster.single.empty()&&target.m_removedAuras.size()==1);assert(!b.removed&&foreign.single.size()==1&&target.m_ownedAuras.size()==1);b.duration=0;auto it=target.m_ownedAuras.begin();target.RemoveOwnedAura(it,1);assert(target.m_ownedAuras.empty()&&foreign.single.empty());Aura lost;lost.caster=nullptr;lost.UnregisterSingleTarget();assert(!lost.IsSingleTarget());}
""".replace('@NATIVE@',native).replace('@DURATION@',str(duration))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS actual Glimmer duration identity, native IsExpired/RemoveOwnedAura/UnregisterSingleTarget; own expiry removes caster singlecast pointer and preserves foreign active mark, missing caster handled. Full native AuraUpdate timer and Glimmer handler/exclusivity tests separate; _Remove application teardown is adapted.')

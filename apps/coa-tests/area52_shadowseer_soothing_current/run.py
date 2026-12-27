from pathlib import Path
import os,json,struct,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/coa/AscensionTaming.cpp').read_text();a=s.index('constexpr std::array<uint32, 4> SOOTHING_KISS');b=s.index('class AscensionTamingSpellData',a);native=block(s,'enum PetKitSpells')+';\n'+s[a:b]+block(s,'class AscensionTamingSpellData')+';'
b=(T/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);dur={r[0]:r[1] for r in struct.iter_unpack('<Iiii',b[20:20+n*z])};assert dur[1]==10000 and dur[21]==-1
r=json.loads((T/'dependency-records.json').read_text());ids=[int(i) for i,v in r.items() if v['name']=='Soothing Kiss'];assert ids==[6360,7813,11784,11785,27275]
for id in ids:assert r[str(id)]['fields'][40]==(1 if id==27275 else 0)
code=r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <map>
#include <initializer_list>
namespace AscensionFreePick{bool Enabled(){return false;}}
using uint32=unsigned;constexpr int GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR=1,SPELL_ATTR3_ONLY_ON_PLAYER=1,TARGET_UNIT_DEST_AREA_ALLY=1,EFFECT_0=0;
struct Duration{int milliseconds;};struct Store{std::map<unsigned,Duration>rows{{1,{10000}},{21,{-1}}};Duration const*LookupEntry(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}sSpellDurationStore;
struct SpellEffectInfo{struct Target{int GetTarget(){return 0;}}TargetA;void*RadiusEntry=nullptr;};struct SpellInfo{unsigned Id=0,AttributesEx3=0;Duration const*DurationEntry=nullptr;std::array<SpellEffectInfo,3>Effects;};
struct Manager{SpellInfo const*GetSpellInfo(unsigned){return nullptr;}}manager;auto*sSpellMgr=&manager;
struct GlobalScript{GlobalScript(char const*,std::initializer_list<int>){}virtual void OnLoadSpellCustomAttr(SpellInfo*){}};
@NATIVE@
int main(){AscensionTamingSpellData hook;for(unsigned id:{6360u,7813u,11784u,11785u,27275u}){SpellInfo info;info.Id=id;if(id==27275)info.DurationEntry=sSpellDurationStore.LookupEntry(1);hook.OnLoadSpellCustomAttr(&info);assert(info.DurationEntry&&info.DurationEntry->milliseconds==(id==27275?10000:-1));auto*same=info.DurationEntry;hook.OnLoadSpellCustomAttr(&info);assert(info.DurationEntry==same);info.DurationEntry=sSpellDurationStore.LookupEntry(1);hook.OnLoadSpellCustomAttr(&info);assert(info.DurationEntry->milliseconds==10000);}SpellInfo other;other.Id=1;hook.OnLoadSpellCustomAttr(&other);assert(!other.DurationEntry);}
""".replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
(T/'soothing-kiss-current-contract.json').write_text(json.dumps({'status':'OWNER_DECISION_REQUIRED','native_metadata_verified':True,'lower4_duration_ms':-1,'rank5_duration_ms':10000,'reason':'Whole native AscensionTamingSpellData explicitly fillsmissingduration withUntilCancelled21 foronly4lowerIDs, highest27275 raw1=10sec.','mechanics':'all5native meleehaste138=-10percent andflatnegative threat independentlyqualified; durationnotchanged.','activated':False},indent=2))
print('PASS characterization legacySoothingKiss5ranks wholeAscensionTamingSpellData metadata hook: lower4infinite,highest10sec, repeat stable/existingduration/unrelated controls. Original behavior confirmed; no durationfix chosen or qualification claim.')

from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 s=(ROOT/'src/server/coa/Area52Steward.inc').read_text();s=s[s.index('class area52_steward_metadata'):];a=s.index('void OnLoadSpellCustomAttr(');b=s.index('{',a)+1;depth=1
 while depth:depth+=(s[b]=='{')-(s[b]=='}');b+=1
 method=s[a:b].replace(' override','')
 code="""#include <cassert>
constexpr int EFFECT_0=0,EFFECT_2=2,SPELL_AURA_DUMMY=4,SPELL_AURA_MOD_HEALING_RECEIVED=283;
namespace Area52MysticRealm {bool enabled=true;bool UsesFreePickEngine(){return enabled;}}
namespace Area52Steward {constexpr int Aligned=986160,SynchronizeSpell=986165,TimeBind=986164,TimeBound=986161;}
struct Duration{int Duration;};struct Store{Duration permanent{-1},ten{10000},three{3000},eight{8000};Duration* LookupEntry(int id){return id==21?&permanent:id==1?&ten:id==27?&three:&eight;}}sSpellDurationStore;
struct Effect{int ApplyAuraName=107,Amplitude=0;};struct SpellInfo{int Id;Duration* DurationEntry;Effect Effects[3];};
struct Metadata {"""+method+"""};
int main(){Metadata m;SpellInfo ready{944403,&sSpellDurationStore.three,{}};m.OnLoadSpellCustomAttr(&ready);assert(ready.DurationEntry->Duration==-1&&ready.Effects[0].ApplyAuraName==4);m.OnLoadSpellCustomAttr(&ready);assert(ready.DurationEntry->Duration==-1);SpellInfo biding{944402,&sSpellDurationStore.ten,{}};biding.Effects[0].ApplyAuraName=4;m.OnLoadSpellCustomAttr(&biding);assert(biding.DurationEntry->Duration==10000);Area52MysticRealm::enabled=false;SpellInfo other{944403,&sSpellDurationStore.three,{}};m.OnLoadSpellCustomAttr(&other);assert(other.DurationEntry->Duration==3000&&other.Effects[0].ApplyAuraName==107);}
"""
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS extracted metadata: permanent ready, no spell modifier, ten-second Biding, repeated load and other-realm isolation')
if __name__=='__main__':main()

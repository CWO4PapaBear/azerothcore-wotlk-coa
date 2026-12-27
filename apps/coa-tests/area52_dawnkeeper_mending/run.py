from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=block((root/'src/server/scripts/Spells/spell_priest.cpp').read_text(),'class spell_pri_prayer_of_mending_heal')
code=r'''
#include <cassert>
using int32=int;
constexpr unsigned EFFECT_0=0,SPELL_PRIEST_T9_HEALING_2P=67201,SPELL_PRIEST_TWIN_DISCIPLINE_R1=47586,SPELL_PRIEST_SPIRITUAL_HEALING_R1=14898,SPELL_PRIEST_DIVINE_PROVIDENCE_R1=47562;
using SpellEffIndex=int;
template<class T,class U>void AddPct(T&v,U p){v+=v*p/100;}
struct AuraEffect{int amount=5;int GetAmount()const{return amount;}};
struct Unit{bool realm=true;AuraEffect twin;Unit*ToPlayer(){return this;}AuraEffect*GetAuraEffect(unsigned,unsigned){return nullptr;}AuraEffect*GetAuraEffectOfRankedSpell(unsigned id,unsigned){return id==47586?&twin:nullptr;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
struct Script{Unit*owner;int value=100;Unit*GetOriginalCaster(){return owner;}int GetEffectValue(){return value;}void SetEffectValue(int n){value=n;}@METHOD@};
int main(){Unit owner;for(int rank=1;rank<=5;++rank){owner.twin.amount=rank;Script script{&owner,100};script.HandleHeal(0);assert(script.value==100);assert(script.value*(100+rank)/100==100+rank);owner.realm=false;script.value=100;script.HandleHeal(0);assert(script.value==100+rank);owner.realm=true;}Script absent{nullptr,100};absent.HandleHeal(0);assert(absent.value==100);}
'''.replace('@METHOD@',block(s,'void HandleHeal('))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS actual Prayer of Mending heal handler omits duplicate Twin multiplier on Area52 for all5talent ranks; legacy manual bonus and missing original caster preserved. Whole native Holy multiplier checked by healing_school; charge/jump/resource/native delivery remain separate gates.')

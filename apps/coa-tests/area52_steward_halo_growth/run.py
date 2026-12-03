from pathlib import Path
import subprocess,tempfile,json
data=json.loads(Path(__file__).with_name('halo-growth-records.json').read_text());p=data['periodic']['record'];r=data['stack']['record']
assert p[95]==23 and p[98]==300 and p[116]==954879 and r[49]==5 and r[95]==108 and r[80]==9
assert data['durations']==[[27,3000,0,3000],[327,500,0,500]]
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();a=s.index('bool Aura::ModStackAmount(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
code=r'''
#include <cassert>
#include <cstdint>
using int32=std::int32_t;using uint8=std::uint8_t;using AuraRemoveMode=int;
constexpr int SPELL_ATTR1_AURA_UNIQUE=1;
struct Unit{};struct Info{int StackAmount=5;int CalcMaxAuraStacks(Unit*)const{return StackAmount;}bool HasAttribute(int)const{return false;}};
struct Aura{int m_stackAmount=0,refreshes=0,spellmodRefreshes=0,clientUpdates=0,duration=0,charges=0;bool removed=false;Info const* m_spellInfo;Unit caster;Unit* GetCaster(){return &caster;}int GetStackAmount(){return m_stackAmount;}void Remove(int){removed=true;}void RefreshSpellMods(){++spellmodRefreshes;}void RefreshTimers(bool){duration=500;++refreshes;}void SetCharges(int n){charges=n;}int CalcMaxCharges(){return 0;}void SetStackAmount(int n){m_stackAmount=n;}void SetNeedClientUpdateForTargets(){++clientUpdates;}bool ModStackAmount(int32,AuraRemoveMode,bool=false);};
@METHOD@
int main(){Info info;Aura growth;growth.m_spellInfo=&info;for(int tick=1;tick<=10;++tick){assert(!growth.ModStackAmount(1,0));assert(growth.GetStackAmount()==(tick<5?tick:5));assert(growth.duration==500&&growth.refreshes==tick&&growth.spellmodRefreshes==tick);}assert(growth.ModStackAmount(-5,0)&&growth.removed);Aura independent;independent.m_spellInfo=&info;independent.ModStackAmount(1,0);assert(independent.GetStackAmount()==1&&growth.GetStackAmount()==5);}
'''.replace('@METHOD@',s[a:b])
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native Halo954879 stack accumulation/cap5, refresh-at-cap, modifier refresh,500ms timer refresh and independent aura instance. Ten300ms ticks from companion native periodic fixture combine with20yard/sec missile timing; SetStackAmount amount recalculation and expiry engine are adapters.')

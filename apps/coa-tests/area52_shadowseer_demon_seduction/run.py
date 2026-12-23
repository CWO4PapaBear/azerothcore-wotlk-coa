from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
s=(ROOT/'src/server/scripts/Spells/spell_warlock.cpp').read_text()
a=s.index('class spell_warl_seduction');a=s.index('void HandleAuraApply',a);b=s.index('{',a);n=1;i=b+1
while n:
 n+=(s[i]=='{')-(s[i]=='}');i+=1
body=s[a:i]
assert 'AuraEffectApplyFn(spell_warl_seduction::HandleAuraApply, EFFECT_0, SPELL_AURA_MOD_STUN, AURA_EFFECT_HANDLE_REAL)' in s
code=r"""
#include <cassert>
#include <vector>
struct AuraEffect{};using AuraEffectHandleModes=int;
struct ObjectGuid{static constexpr int Empty=0;};
enum{SPELL_AURA_PERIODIC_DAMAGE=1,SPELL_AURA_PERIODIC_DAMAGE_PERCENT=2,SPELL_AURA_PERIODIC_LEECH=3};
struct Unit{Unit* owner=nullptr;bool glyph=false;int protectedAura=32409;std::vector<int> removed;Unit* GetOwner(){return owner;}bool GetAuraEffectDummy(int id){assert(id==56250);return glyph;}int* GetAura(int id){assert(id==32409);return &protectedAura;}void RemoveAurasByType(int type,int=0,int* except=nullptr){if(type==1)assert(except==&protectedAura);removed.push_back(type);}};
struct Script{Unit* caster=nullptr;Unit target;Unit* GetCaster(){return caster;}Unit* GetTarget(){return &target;}
@BODY@
};
int main(){Script s;s.HandleAuraApply(nullptr,0);assert(s.target.removed.empty());Unit pet,owner;s.caster=&pet;s.HandleAuraApply(nullptr,0);assert(s.target.removed.empty());pet.owner=&owner;s.HandleAuraApply(nullptr,0);assert(s.target.removed.empty());owner.glyph=true;s.HandleAuraApply(nullptr,0);assert((s.target.removed==std::vector<int>{1,2,3}));owner.glyph=false;s.target.removed.clear();s.HandleAuraApply(nullptr,0);assert(s.target.removed.empty());}
""".replace('@BODY@',body)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS extracted Seduction callback: caster/owner/glyph absence, glyph present removes three DoT types with SW:D exclusion argument; exact stun/real registration asserted. Aura store removal and dispatch adapted; DBC/native stun covered separately.')

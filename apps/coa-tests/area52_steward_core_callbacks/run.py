from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,signature):
 start=s.index(signature);end=s.index('{',start)+1;depth=1
 while depth:
  depth+=(s[end]=='{')-(s[end]=='}');end+=1
 return s[start:end]
w=(root/'src/server/scripts/Spells/spell_warlock.cpp').read_text();w=w[w.index('class spell_warl_curse_of_doom'):]
m=(root/'src/server/scripts/Spells/spell_mage.cpp').read_text();m=m[m.index('class spell_mage_arcane_blast'):]
code=r'''
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;using SpellEffIndex=int;using AuraEffectHandleModes=int;
constexpr int AURA_REMOVE_BY_DEATH=1,TRIGGERED_FULL_MASK=1,SPELL_WARLOCK_CURSE_OF_DOOM_EFFECT=18662;
using AuraRemoveMode=int;struct AuraEffect{};
struct Unit{bool xp=true;int casts=0;uint32 spell=0;Unit* target=nullptr;Unit* ToPlayer(){return this;}bool isHonorOrXPTarget(Unit*){return xp;}
 void CastSpell(Unit* t,uint32 s,int,void* =nullptr,AuraEffect const* =nullptr){++casts;spell=s;target=t;}};
struct Application{int mode=1;int GetRemoveMode(){return mode;}};
struct Curse{Unit* caster=nullptr;Unit target;Application app;bool expired=true;
 Unit* GetCaster(){return caster;}Unit* GetTarget(){return &target;}Application* GetTargetApplication(){return &app;}bool IsExpired(){return expired;}
 @REMOVE@
};
struct Effect{uint32 TriggerSpell=0;};struct Info{Effect Effects[3];};
struct Blast{uint32 _triggerSpellId=0;Unit caster;Info info;int prevented=0;
 Info* GetSpellInfo(){return &info;}void PreventHitDefaultEffect(int){++prevented;}Unit* GetCaster(){return &caster;}
 @TRIGGER@
 @AFTER@
};
int main(){
 Unit caster;Curse doom;doom.caster=&caster;AuraEffect effect;
 doom.OnRemove(&effect,0);assert(caster.casts==1&&caster.spell==18662&&caster.target==&doom.target);
 doom.expired=false;doom.OnRemove(&effect,0);assert(caster.casts==1);
 doom.expired=true;doom.app.mode=0;doom.OnRemove(&effect,0);assert(caster.casts==1);
 doom.app.mode=1;caster.xp=false;doom.OnRemove(&effect,0);assert(caster.casts==1);
 doom.caster=nullptr;doom.OnRemove(&effect,0);
 Blast blast;blast.info.Effects[1].TriggerSpell=36032;blast.HandleTriggerSpell(1);blast.HandleTriggerSpell(1);
 assert(blast.prevented==2&&blast.caster.casts==0);blast.HandleAfterCast();assert(blast.caster.casts==1&&blast.caster.spell==36032&&blast.caster.target==&blast.caster);
}
'''.replace('@REMOVE@',method(w,'void OnRemove(')).replace('@TRIGGER@',method(m,'void HandleTriggerSpell(')).replace('@AFTER@',method(m,'void HandleAfterCast('))
assert 'AfterEffectRemove += AuraEffectRemoveFn(spell_warl_curse_of_doom::OnRemove' in w
assert 'AfterCast += SpellCastFn(spell_mage_arcane_blast::HandleAfterCast);' in m
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS actual Curse of Doom removal conditions (expired/death/XP target/caster) and Arcane Blast delayed one-cast stack trigger across duplicate effect hook. Does not qualify damage, ranks, hit ownership, cooldowns, SQL bindings or aura-stack cost/consumption.')

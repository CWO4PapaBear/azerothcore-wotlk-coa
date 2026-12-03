from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text()
def body(signature):
 start=s.index(signature);end=s.index('{',start)+1;depth=1
 while depth:
  depth+=(s[end]=='{')-(s[end]=='}');end+=1
 return s[start:end]
assert 'OnHit += SpellHitFn(spell_area52_arcane_orb_damage::HandleDamage);' in s
assert 'RegisterSpellScript(spell_area52_arcane_orb_damage);' in s
code=r'''
#include <cassert>
#include <cstdint>
#include <set>
using uint32=std::uint32_t;using int32=std::int32_t;using ObjectGuid=std::uint64_t;
namespace Area52MysticRealm { bool active=true; bool UsesFreePickEngine(){return active;} }
struct Row {uint32 Creature,Payload;};
struct npc_ascension_summoned_effect {
 Row const* row=nullptr;std::set<ObjectGuid> arcaneOrbHits;
 @METHOD@
};
struct Unit {ObjectGuid guid=1;ObjectGuid GetGUID(){return guid;}};
struct Creature:Unit {
 npc_ascension_summoned_effect* ai=nullptr;
 Creature* ToCreature(){return this;}
 npc_ascension_summoned_effect* AI(){return ai;}
};
#define CAST_AI(type,pointer) (pointer)
struct Info {uint32 Id;};
struct Callback {
 Creature* caster;Unit* target;Info info;int32 damage;
 Creature* GetCaster(){return caster;} Unit* GetHitUnit(){return target;}
 Info* GetSpellInfo(){return &info;} int32 GetHitDamage(){return damage;}
 void SetHitDamage(int32 value){damage=value;}
 @CALLBACK@
};
int main(){
 for(uint32 spell:{955034u,955048u,955049u,955050u,955051u,955052u,955053u}) {
  Row row{840040,spell};npc_ascension_summoned_effect ai;ai.row=&row;
  Creature caster;caster.ai=&ai;Unit a;a.guid=71;Unit b;b.guid=72;
  Callback cb{&caster,&a,{spell},101};cb.HandleDamage();assert(cb.damage==101);
  cb.damage=101;cb.HandleDamage();assert(cb.damage==50);
  cb.damage=101;cb.HandleDamage();assert(cb.damage==50);
  cb.target=&b;cb.damage=100;cb.HandleDamage();assert(cb.damage==100);
  npc_ascension_summoned_effect second;second.row=&row;caster.ai=&second;
  cb.target=&a;cb.damage=100;cb.HandleDamage();assert(cb.damage==100);
  cb.target=nullptr;cb.damage=100;cb.HandleDamage();assert(cb.damage==100);
  assert(second.ArcaneOrbDamage(spell,88,0)==0);assert(!second.arcaneOrbHits.contains(88));
  assert(second.ArcaneOrbDamage(spell,88,-1)==-1);assert(!second.arcaneOrbHits.contains(88));
  assert(second.ArcaneOrbDamage(spell+100,88,100)==100);assert(!second.arcaneOrbHits.contains(88));
  Area52MysticRealm::active=false;assert(second.ArcaneOrbDamage(spell,88,100)==100);assert(!second.arcaneOrbHits.contains(88));Area52MysticRealm::active=true;
  Row sibling{840037,spell};second.row=&sibling;assert(second.ArcaneOrbDamage(spell,88,100)==100);assert(!second.arcaneOrbHits.contains(88));
  second.row=nullptr;assert(second.ArcaneOrbDamage(spell,88,100)==100);
 }
}
'''.replace('@METHOD@',body('int32 ArcaneOrbDamage(')).replace('@CALLBACK@',body('void HandleDamage()'))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS seven Orb payloads: production callback + per-orb target history; first/new-target/new-orb, repeated noncompounding half, odd rounding, nonpositive damage, wrong payload, sibling and realm guards. Hit admission, immunity and native damage engine are adapters; SQL and full build separate.')

from pathlib import Path
import subprocess
import tempfile

CLI_DESCRIPTION = "Verify Lightning Shield proc ownership, direction and ranked damage selection."
root = Path(__file__).resolve().parents[3]
source = (root/'src/server/scripts/Spells/spell_shaman.cpp').read_text()
start = source.index('class spell_sha_lightning_shield : public AuraScript')
end = source.index('\n};', start) + 3
handler = source[start:end].replace('class spell_sha_lightning_shield', 'struct spell_sha_lightning_shield', 1)
code = r'''
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <vector>
using uint8=std::uint8_t;
using uint32=std::uint32_t;
constexpr uint32 SPELL_SHAMAN_LIGHTNING_SHIELD_DAMAGE_R1=26364;
constexpr int EFFECT_0=0,SPELL_AURA_PROC_TRIGGER_SPELL=42;
#define PrepareAuraScript(...)
#define AuraCheckProcFn(...) 0
#define AuraEffectProcFn(...) 0
struct SpellInfo { uint8 rank; uint8 GetRank() const {return rank;} };
struct AuraEffect { uint32 id; uint32 GetId() const {return id;} };
struct Unit;
struct Cast {Unit* caster;Unit* target;uint32 spell;AuraEffect const* effect;};
std::vector<Cast> casts;
struct Unit {
 void CastSpell(Unit* target,uint32 spell,AuraEffect const* effect) {casts.push_back({this,target,spell,effect});}
};
struct ProcEventInfo {
 Unit* actor;Unit* actionTarget;
 Unit* GetActor() const {return actor;}
 Unit* GetActionTarget() const {return actionTarget;}
};
struct AuraScript {
 Unit* owner=nullptr;bool prevented=false;int DoCheckProc=0,OnEffectProc=0;
 virtual bool Validate(SpellInfo const*) {return true;}
 virtual void Register() {}
 Unit* GetTarget() {return owner;}
 bool ValidateSpellInfo(std::initializer_list<uint32>) {return true;}
 void PreventDefaultAction() {prevented=true;}
};
constexpr uint32 shieldIds[]={324,325,905,945,8134,10431,10432,25469,25472,49280,49281};
constexpr uint32 damageIds[]={26364,26365,26366,26367,26369,26370,26363,26371,26372,49278,49279};
struct Manager {
 SpellInfo info{};
 uint32 GetSpellTwinSource(uint32 id) {return id>=1100000?id-1100000:id;}
 SpellInfo const* GetSpellInfo(uint32 id) {
  for(unsigned i=0;i<11;++i)if(shieldIds[i]==id){info.rank=i+1;return &info;}
  assert(false);return nullptr;
 }
 uint32 GetSpellWithRank(uint32 first,uint8 rank) {assert(first==26364&&rank>=1&&rank<=11);return damageIds[rank-1];}
 uint32 GetSpellTwinFor(uint32 id,uint32 related) {return id+(related>=1100000?1100000:0);}
} manager,*sSpellMgr=&manager;
''' + handler + r'''
int main() {
 Unit player,enemy,unrelated;
 unsigned checks=0;
 for(unsigned offset:{0u,1100000u})for(unsigned rank=0;rank<11;++rank) {
  AuraEffect effect{shieldIds[rank]+offset};
  auto run=[&](Unit* owner,Unit* actor,Unit* target,bool accepted,Unit* expectedCaster,Unit* expectedTarget) {
   spell_sha_lightning_shield script;script.owner=owner;ProcEventInfo event{actor,target};casts.clear();
   bool allowed=script.CheckProc(event);assert(allowed==accepted);
   if(allowed)script.HandleProc(&effect,event);
   assert(casts.size()==unsigned(accepted));
   if(accepted) {
    assert(script.prevented&&casts[0].caster==expectedCaster&&casts[0].target==expectedTarget);
    assert(casts[0].spell==damageIds[rank]+offset&&casts[0].effect==&effect);
   } else assert(!script.prevented);
   ++checks;
  };
  run(&player,&enemy,&player,true,&player,&enemy);
  run(&player,&player,&enemy,false,nullptr,nullptr);
  run(&enemy,&player,&enemy,true,&enemy,&player);
  run(&player,&enemy,&unrelated,false,nullptr,nullptr);
  run(&player,&player,&player,false,nullptr,nullptr);
  run(&player,nullptr,&player,false,nullptr,nullptr);
  run(&player,&enemy,nullptr,false,nullptr,nullptr);
  run(nullptr,&enemy,&player,false,nullptr,nullptr);
 }
 assert(checks==176);
}
'''
with tempfile.TemporaryDirectory() as directory:
    temporary = Path(directory)
    (temporary/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(temporary/'test.cpp'),'-o',str(temporary/'test')],check=True)
    subprocess.run([str(temporary/'test')],check=True)
print('PASS 176 actual-handler role/rank cases: owner retaliation, outgoing rejection, enemy-owned shield, null/self/unrelated events; SpellMgr and cast boundaries adapted.')

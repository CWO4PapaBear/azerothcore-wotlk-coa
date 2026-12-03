from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/scripts/Spells/spell_mage.cpp').read_text();s=s[s.index('class spell_mage_clearcasting'):];a=s.index('    bool CheckProc(');b=s.index('    void SpellSlinger');method=s[a:b]
code=r'''
#include <cassert>
#include <cstdint>
#include <set>
using uint32=std::uint32_t;
constexpr int SPELLFAMILY_MAGE=3,SPELL_MAGE_MISSILE_BARRAGE_PROC=44401;
struct SpellInfo{uint32 Id=5143;int SpellFamilyName=3;uint32 SpellFamilyFlags[3]{0x800,0,0};};
struct Player{bool area=true,barrage=true;std::set<uint32>allowed{5143,900001,900002};bool MatchesSpellInteraction(uint32 id,uint32 original){return original==5143&&allowed.contains(id);}Player* ToPlayer(){return this;}bool HasAura(int id){return id==44401&&barrage;}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}bool MatchesSpellInteraction(Player*p,uint32 id,uint32 original){return p&&original==5143&&p->allowed.contains(id);}}
struct ProcEventInfo{SpellInfo const* info;SpellInfo const*GetSpellInfo(){return info;}};
struct Script{Player p;Player*GetTarget(){return &p;}
'''+method+r'''
};
int main(){Script s;SpellInfo info;ProcEventInfo e{&info};assert(!s.CheckProc(e));info.Id=900002;info.SpellFamilyName=0;info.SpellFamilyFlags[0]=0;assert(!s.CheckProc(e));s.p.barrage=false;assert(s.CheckProc(e));s.p.barrage=true;info.Id=986165;assert(s.CheckProc(e));info.Id=900002;s.p.area=false;assert(s.CheckProc(e));info.SpellFamilyName=3;info.SpellFamilyFlags[0]=0x800;assert(!s.CheckProc(e));e.info=nullptr;assert(s.CheckProc(e));}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Clearcasting priority callback: original, authorized recursive replacement, no buff, additive helper exclusion, other-mode legacy, null event. Resolver adapter; shared resolver qualification remains separate.')

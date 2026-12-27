from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/coa/AscensionFreePick.cpp').read_text()
a=s.index('bool SynchronizeSharedTalentBuffs(');b=s.index('bool SynchronizeTalentRanks(',a)
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <set>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr int SPELL_LINK_CAST=0,SPELL_LINK_HIT=1000000,SPELL_LINK_AURA=2000000;
struct EffectData{uint32 Effect=6,TriggerSpell=0;};struct Info{std::vector<EffectData> effects;auto const&GetEffects()const{return effects;}};
struct Manager{std::map<uint32,Info> infos;std::map<int,std::vector<int>> links;Info const*GetSpellInfo(uint32 id){auto i=infos.find(id);return i==infos.end()?nullptr:&i->second;}std::vector<int> const*GetSpellLinked(int id){auto i=links.find(id);return i==links.end()?nullptr:&i->second;}}manager;Manager*sSpellMgr=&manager;
struct Aura{int caster=1;int GetCasterGUID()const{return caster;}};struct App{Aura aura;Aura const*GetBase()const{return &aura;}};
struct Player{bool area=true;bool IsInWorld(){return true;}std::map<uint32,int> learned;std::set<uint32>active,denied;std::map<uint32,App*>auras;auto const&GetSpellMap(){return learned;}bool HasActiveSpell(uint32 id){return active.contains(id);}auto const&GetAppliedAuras(){return auras;}int GetGUID(){return 1;}bool HasAura(uint32 id,int caster){return auras.contains(id)&&auras[id]->aura.caster==caster;}void RemoveAurasDueToSpell(uint32 id,int){auras.erase(id);}};
namespace AscensionMysticEnchant{bool ready=true;bool BuffSourcesReady(Player*){return ready;}bool CanRetainBuffSource(Player*p,uint32 id){return !p->denied.contains(id);}}
struct Group{uint32 Parent;std::vector<uint32>Children;};std::vector<Group>LinkedSpellGroups;
bool Applies(Player*p){return p&&p->area;}
'''+s[a:b]+r'''
int main(){App buff,parent;for(auto pair:std::vector<std::pair<uint32,uint32>>{{34935,34936},{34938,34936},{34939,34936},{14144,14143},{14148,14149},{47245,71162},{47246,71165},{47246,410605},{18094,17941},{18095,17941},{56218,17941}}){auto [owner,helper]=pair;Player p;p.auras[helper]=&buff;assert(SynchronizeSharedTalentBuffs(&p));assert(p.auras.empty());if(helper!=17941)manager.infos[owner].effects.push_back({6,helper});p.learned[owner]=1;p.active.insert(owner);p.auras[helper]=&buff;assert(!SynchronizeSharedTalentBuffs(&p));p.active.clear();assert(SynchronizeSharedTalentBuffs(&p));p.auras[helper]=&buff;p.learned[helper]=1;p.active.insert(helper);assert(!SynchronizeSharedTalentBuffs(&p));p.active.clear();p.auras[owner]=&parent;assert(!SynchronizeSharedTalentBuffs(&p));p.denied.insert(owner);assert(SynchronizeSharedTalentBuffs(&p));p.auras.clear();p.auras[helper]=&buff;p.area=false;assert(!SynchronizeSharedTalentBuffs(&p));p.area=true;AscensionMysticEnchant::ready=false;assert(!SynchronizeSharedTalentBuffs(&p));AscensionMysticEnchant::ready=true;assert(SynchronizeSharedTalentBuffs(&p));assert(!SynchronizeSharedTalentBuffs(&p));}Player p;p.learned[47245]=1;p.active.insert(47245);p.auras={{71162,&buff},{71165,&buff},{410605,&buff}};assert(SynchronizeSharedTalentBuffs(&p));assert(p.auras.size()==1&&p.auras.contains(71162));}

'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native current-source graph: eight parent/helper pairs, max-remove-lower, independently learned/helper grants, denied source, readiness, other mode and repeated sync. Existing shared-helper fixture covers recursive edges/cycles/foreign caster/bounds. Authorization API separately qualified.')

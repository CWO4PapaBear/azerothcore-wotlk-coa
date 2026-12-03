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
int main(){App buff,grace,natural,parent;Player p;p.auras={{12536,&buff},{16886,&grace},{410401,&natural}};AscensionMysticEnchant::ready=false;assert(!SynchronizeSharedTalentBuffs(&p));assert(p.auras.size()==3);AscensionMysticEnchant::ready=true;assert(SynchronizeSharedTalentBuffs(&p));assert(p.auras.empty());
manager.infos[11213].effects={{6,812537}};manager.infos[812537].effects={{183,12536}};p.learned[11213]=1;p.active.insert(11213);p.auras[12536]=&buff;assert(!SynchronizeSharedTalentBuffs(&p));p.active.clear();assert(SynchronizeSharedTalentBuffs(&p));
p.auras={{16886,&grace},{410401,&natural},{61346,&parent}};manager.infos[61346].effects={{6,410401}};manager.infos[410401].effects={{6,16886}};assert(!SynchronizeSharedTalentBuffs(&p));p.denied.insert(61346);assert(SynchronizeSharedTalentBuffs(&p));assert(!p.auras.contains(16886)&&!p.auras.contains(410401));
p.auras.clear();p.learned[12536]=1;p.active.insert(12536);p.auras[12536]=&buff;assert(!SynchronizeSharedTalentBuffs(&p));p.active.clear();
p.auras[270815]=&parent;manager.infos[270815].effects={{164,12536}};assert(SynchronizeSharedTalentBuffs(&p));p.auras[12536]=&buff;manager.infos[270815].effects={{0,12536}};assert(SynchronizeSharedTalentBuffs(&p));
p.auras[12536]=&buff;manager.infos[270815].effects={{6,270815},{6,12536}};assert(!SynchronizeSharedTalentBuffs(&p));
p.auras.clear();p.auras[12536]=&buff;p.auras[1000]=&parent;for(uint32 n=1000;n<1260;++n)manager.infos[n].effects={{6,n+1}};assert(!SynchronizeSharedTalentBuffs(&p));assert(p.auras.contains(12536));
p.auras.clear();buff.aura.caster=2;p.auras[12536]=&buff;assert(!SynchronizeSharedTalentBuffs(&p));}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native shared helper cleanup: recursive/independent grants, current active ownership, unavailable parent, mutually stale helpers, remove/disabled edges, cycles, conservative bound, external caster. Enchant authorization API requires separate native fixture.')

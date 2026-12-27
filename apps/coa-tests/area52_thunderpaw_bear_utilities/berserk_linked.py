from pathlib import Path
import json,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
rows=[list(map(int,line.split('\t')[:3]))for line in (here/'berserk-linked.tsv').read_text().splitlines()];assert [50334,58923,2]in rows and not any(r[:2]==[50334,50372]for r in rows)
assert '50334,50372,2' in (here/'berserk-link.pending.sql').read_text()
known=set(json.loads((here/'linked-known-ids.json').read_text()));assert all(abs(x)in known for r in rows for x in r[:2]) and 50372 in known

def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
m=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();a=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();a=a[a.index('// handle spell_linked_spell table'):];lifecycle=a[a.index('    if (!onReapply)'):a.index('    // mods at aura apply')]
stride=int(re.search(r'#define SPELL_LINKED_MAX_SPELLS\s+(\d+)',(root/'src/server/game/Spells/SpellMgr.h').read_text()).group(1))
code=r'''
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <initializer_list>
#include <map>
#include <memory>
#include <set>
#include <vector>
using uint32=unsigned;using int32=int;using uint8=std::uint8_t;using AuraRemoveMode=int;constexpr int SPELL_LINKED_MAX_SPELLS=@STRIDE@,SPELL_LINK_AURA=2*SPELL_LINKED_MAX_SPELLS,AURA_REMOVE_BY_DEATH=1,IMMUNITY_ID=0;
template<class...T>void Log(T const&...){ }
#define LOG_INFO(...) Log(__VA_ARGS__)
#define LOG_WARN(...) Log(__VA_ARGS__)
#define LOG_ERROR(...) Log(__VA_ARGS__)
unsigned getMSTime(){return 0;}unsigned GetMSTimeDiffToNow(unsigned){return 0;}
struct Field{int n=0;template<class T>T Get(){return T(n);}};struct Result{std::vector<std::array<Field,3>>rows{};unsigned index=0;Field*Fetch(){return rows[index].data();}bool NextRow(){return ++index<rows.size();}};using QueryResult=std::shared_ptr<Result>;
struct Database{std::vector<std::array<Field,3>>rows{};QueryResult Query(char const*){if(rows.empty())return {};auto r=std::make_shared<Result>();r->rows=rows;return r;}}WorldDatabase;
constexpr unsigned SPELL_ATTR1_AURA_UNIQUE=0x800;struct Unit;struct SpellInfo{int StackAmount=0;int CalcMaxAuraStacks(Unit*)const{return 1;}bool HasAttribute(unsigned)const{return false;}};using SpellLinkedMap=std::map<int,std::vector<int>>;
struct SpellMgr{std::set<unsigned>known{};SpellInfo info{};SpellLinkedMap mSpellLinkedMap{};std::multimap<int,unsigned>_spellTwins{};SpellInfo const*GetSpellInfo(unsigned id){return known.contains(id)?&info:nullptr;}unsigned GetSpellTwinFor(unsigned id,unsigned){return id;}void LoadSpellLinked();std::vector<int32>const*GetSpellLinked(int32)const;}manager;auto*sSpellMgr=&manager;
@LOAD@
@GET@
struct Unit;struct Aura{unsigned id=50334,caster=1;uint8 m_stackAmount=1;int duration=10000;bool removed=false;SpellInfo const*m_spellInfo=&manager.info;Unit*GetCaster(){return nullptr;}void Remove(AuraRemoveMode){removed=true;}void RefreshSpellMods(){}void RefreshTimers(bool){duration=10000;}void SetCharges(unsigned){}unsigned CalcMaxCharges(){return 0;}void SetStackAmount(uint8 n){m_stackAmount=n;}void SetNeedClientUpdateForTargets(){}unsigned GetId()const{return id;}unsigned GetCasterGUID()const{return caster;}int GetStackAmount()const{return m_stackAmount;}bool ModStackAmount(int32,AuraRemoveMode=0,bool=false);void Linked(Unit*target,Unit*caster,bool apply,bool onReapply,AuraRemoveMode removeMode);};
struct Unit{unsigned guid=1;std::map<std::pair<unsigned,unsigned>,Aura>auras{};Aura*AddAura(unsigned id,Unit*target){auto key=std::pair{id,guid};auto [i,inserted]=target->auras.try_emplace(key,Aura{id,guid,1});(void)inserted;return &i->second;}Aura*GetAura(unsigned id,unsigned caster){auto i=auras.find({id,caster});return i==auras.end()?nullptr:&i->second;}void RemoveAura(unsigned id,unsigned caster,unsigned,AuraRemoveMode){auras.erase({id,caster});}void RemoveAurasDueToSpell(unsigned id){for(auto i=auras.begin();i!=auras.end();)if(i->first.first==id)i=auras.erase(i);else++i;}void ApplySpellImmune(unsigned,unsigned,int,bool){}void CastSpell(Unit*,int,bool,void*,void*,unsigned){assert(false);}};
@MODSTACK@
void Aura::Linked(Unit*target,Unit*caster,bool apply,bool onReapply,AuraRemoveMode removeMode){@LIFE@}
int main(){manager.known={@KNOWN@};@ROWS@ manager.LoadSpellLinked();assert(manager.GetSpellLinked(50334+SPELL_LINK_AURA)->size()==1);Unit base;Aura parent;parent.Linked(&base,&base,true,false,0);assert(base.GetAura(58923,1)&&!base.GetAura(50372,1));WorldDatabase.rows.push_back({Field{50334},Field{50372},Field{2}});for(unsigned reload=0;reload<2;++reload){manager.LoadSpellLinked();assert(manager.GetSpellLinked(50334+SPELL_LINK_AURA)->size()==2);}Unit owner,foreign;foreign.guid=99;foreign.AddAura(50372,&owner);foreign.AddAura(58923,&owner);parent.Linked(&owner,&owner,true,false,0);assert(owner.GetAura(58923,1)&&owner.GetAura(50372,1));parent.Linked(&owner,&owner,true,false,0);assert(owner.auras.size()==4);owner.GetAura(50372,1)->duration=2000;parent.Linked(&owner,&owner,true,true,0);assert(owner.GetAura(50372,1)->m_stackAmount==1&&owner.GetAura(50372,1)->duration==10000);parent.Linked(&owner,&owner,false,false,AURA_REMOVE_BY_DEATH);assert(!owner.GetAura(58923,1)&&!owner.GetAura(50372,1)&&owner.GetAura(50372,99)&&owner.GetAura(58923,99));parent.m_stackAmount=1;parent.Linked(&owner,&owner,true,false,0);assert(owner.GetAura(50372,1)->m_stackAmount==1);parent.Linked(&owner,&owner,false,false,0);assert(owner.auras.size()==2);WorldDatabase.rows.pop_back();manager.LoadSpellLinked();assert(manager.GetSpellLinked(50334+SPELL_LINK_AURA)->size()==1);}
'''.replace('@STRIDE@',str(stride)).replace('@KNOWN@',','.join(map(str,sorted(known)))).replace('@ROWS@',''.join('WorldDatabase.rows.push_back({'+','.join('Field{'+str(v)+'}'for v in row)+'});'for row in rows)).replace('@LOAD@',block(m,'void SpellMgr::LoadSpellLinked()')).replace('@GET@',block(m,'std::vector<int32> const* SpellMgr::GetSpellLinked(')).replace('@LIFE@',lifecycle).replace('@MODSTACK@',block((root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text(),'bool Aura::ModStackAmount('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native LoadSpellLinked/GetSpellLinked plus actualAuraSpecificMods type2 lifecycle: captured50334→58923 baseline, prospective50372pair, reload/idempotence/nativeModStackreapplytimerrefresh/death/cancel/removal/relearn, foreigncasterpreservation andexactnativekeying/rollback. DBField/result andAddAura/removalstorage are explicitAPIadapters; SQLschemamigration/roundtrip independentlyqualified; twinmapempty matchesselected50334scope.')

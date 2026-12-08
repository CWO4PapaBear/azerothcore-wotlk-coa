from pathlib import Path
import subprocess,tempfile,re,os
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Entities/Pet/Pet.cpp').read_text();a=s.index('void Pet::_SaveAuras(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
method=s[a:b]
db=(root/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text();ids=['CHAR_DEL_PET_AURAS','CHAR_INS_PET_AURA'];queries={}
for ident in ids:
 m=re.search(r'PrepareStatement\('+ident+r',\s*((?:"(?:[^"\\]|\\.)*"\s*)+),\s*(CONNECTION_\w+)\)',db);assert m and m[2]=='CONNECTION_ASYNC',ident
 queries[ident]=''.join(re.findall(r'"([^"]*)"',m[1]))
code=r'''
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
#include <memory>
#include <iostream>
using int32=std::int32_t;using uint8=std::uint8_t;using uint64=std::uint64_t;
constexpr int CHAR_DEL_PET_AURAS=0,CHAR_INS_PET_AURA=1,MAX_SPELL_EFFECTS=3,IN_MILLISECONDS=1000,CREATURE_TYPE_DEMON=3,SPELL_ATTR0_NO_AURA_CANCEL=1,SPELL_ATTR1_NO_AURA_ICON=2,SPELL_AURA_TRANSFORM=56,AURA_INTERRUPT_FLAG_CHANGE_MAP=4;
struct ObjectGuid{uint64 value=0;static ObjectGuid Empty;uint64 GetRawValue()const{return value;}bool operator==(ObjectGuid const&o)const{return value==o.value;}};ObjectGuid ObjectGuid::Empty;
struct Owner{Owner*ToPlayer(){return this;}bool HasSpell(int){return false;}}owner;namespace AscensionFreePick{bool Applies(Owner*){return false;}}
struct Info{bool positive=true,transform=false;int attrs=0,AuraInterruptFlags=0;bool IsPositive(){return positive;}bool HasAttribute(int f){return (attrs&f)!=0;}bool HasAura(int){return transform;}};
struct Effect{int GetBaseAmount(){return 7;}int GetAmount(){return 21;}bool CanBeRecalculated(){return true;}};
struct Aura{int id=900010,duration=120000;bool save=true,petAura=false,permanent=false;ObjectGuid caster{99};Info info;Effect effect;int GetId(){return id;}ObjectGuid GetCasterGUID(){return caster;}bool CanBeSaved(){return save;}bool IsPermanent(){return permanent;}int GetDuration(){return permanent?-1:duration;}int GetMaxDuration(){return GetDuration();}Info*GetSpellInfo(){return &info;}Effect*GetEffect(int slot){return slot==0?&effect:nullptr;}int GetStackAmount(){return 3;}int GetCharges(){return 2;}};using AuraMap=std::map<int,Aura*>;
struct CharacterDatabasePreparedStatement{int id;std::vector<long long>v;void SetData(unsigned n,long long value){if(v.size()<=n)v.resize(n+1);v[n]=value;}};
struct Database{CharacterDatabasePreparedStatement*GetPreparedStatement(int id){return new CharacterDatabasePreparedStatement{id,{}};}}CharacterDatabase;
struct Transaction{std::vector<std::unique_ptr<CharacterDatabasePreparedStatement>>rows;void Append(CharacterDatabasePreparedStatement*p){rows.emplace_back(p);}};using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Charm{int GetPetNumber(){return 900001;}}charm;
struct Pet{Charm*m_charmInfo=&charm;AuraMap m_ownedAuras;Owner*GetOwner(){return &owner;}int GetCreatureType(){return 2;}int GetEntry(){return 900002;}bool IsAlive(){return true;}ObjectGuid GetGUID(){return {99};}bool IsPetAura(Aura*a){return a->petAura;}void _SaveAuras(CharacterDatabaseTransaction);};
@METHOD@
int main(){Pet p;Aura a[9];for(int i=0;i<9;++i){a[i].id+=i;p.m_ownedAuras[i]=&a[i];}a[1].permanent=true;a[1].caster={123456};a[2].duration=59999;a[3].save=false;a[4].petAura=true;a[5].permanent=true;a[5].info.positive=false;a[6].info.attrs=SPELL_ATTR0_NO_AURA_CANCEL;a[7].info.attrs=SPELL_ATTR1_NO_AURA_ICON;a[8].info.transform=true;auto t=std::make_shared<Transaction>();p._SaveAuras(t);assert(t->rows.size()==3);for(auto const&row:t->rows){std::cout<<row->id;for(auto v:row->v)std::cout<<'\t'<<v;std::cout<<'\n';}a[0].info.AuraInterruptFlags=AURA_INTERRUPT_FLAG_CHANGE_MAP;auto rejected=std::make_shared<Transaction>();p._SaveAuras(rejected);assert(rejected->rows.size()==2);}
'''.replace('@METHOD@',method)
socket=os.environ['STEWARD_FIXTURE_SOCKET']
def sql(s):return subprocess.check_output(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=s,text=True)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 rows=subprocess.check_output([str(p/'check')],text=True).splitlines();statements=[]
 for row in rows:
  values=list(map(int,row.split('\t')));q=queries[ids[values[0]]]
  for value in values[1:]:q=q.replace('?',str(value),1)
  assert '?' not in q;statements.append(q+';')
 sql('START TRANSACTION;'+''.join(statements)+'COMMIT;')
 expected='900001\t0\t900010\t1\t1\t3\t21\t0\t0\t7\t0\t0\t120000\t120000\t2\n900001\t123456\t900011\t1\t1\t3\t21\t0\t0\t7\t0\t0\t-1\t-1\t2\n'
 assert sql('SELECT * FROM pet_aura ORDER BY spell;')==expected
 sql('START TRANSACTION;'+''.join(statements)+'COMMIT;');assert sql('SELECT * FROM pet_aura ORDER BY spell;')==expected
print('PASS full native Pet::_SaveAuras filtering/serialization through actual ASYNC SQL: self caster sentinel, external caster, permanent positive and timed auras, masks/stacks/amounts/baseamounts/duration/charges; short/unsavable/pet-derived/permanent-negative/hidden/transform/map-change exclusions. Actual exact schema isolated MySQL readback and repeat save. Native load effect recreation is separate.')

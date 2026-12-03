from pathlib import Path
import subprocess,tempfile,re,os,json
root=Path(__file__).resolve().parents[3];here=Path(__file__).parent
db=(root/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
pet=(root/'src/server/game/Entities/Pet/Pet.cpp').read_text()
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
def method(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
a=pet.index('stmt = CharacterDatabase.GetPreparedStatement(CHAR_REP_CHAR_PET);');b=pet.index('trans->Append(stmt);',a)
binding=pet[a:b]
load=method(player,'void Player::_LoadPetStable(')
queries={}
for ident in ['CHAR_REP_CHAR_PET','CHAR_SEL_CHAR_PETS','CHAR_DEL_CHAR_PET_BY_ID','CHAR_DEL_CHAR_PET_BY_SLOT']:
 m=re.search(r'PrepareStatement\('+ident+r',\s*"([^"]+)",\s*(CONNECTION_\w+)\)',db);assert m and m[2]=='CONNECTION_ASYNC',ident
 queries[ident]=m[1]
code=r'''
#include <cassert>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <array>
#include <optional>
#include <memory>
#include <type_traits>
using uint8=std::uint8_t;using uint16=std::uint16_t;using uint32=std::uint32_t;using ReactStates=int;using PetType=int;using PetSaveMode=int;
constexpr int MAX_PET_STABLES=4,PET_SAVE_AS_CURRENT=0,PET_SAVE_FIRST_STABLE_SLOT=1,PET_SAVE_LAST_STABLE_SLOT=4,PET_SAVE_NOT_IN_SLOT=100,CHAR_REP_CHAR_PET=1,UNIT_CREATED_BY_SPELL=1,UNIT_FIELD_PETEXPERIENCE=2,UNIT_FIELD_BYTES_2=3,UNIT_CAN_BE_RENAMED=1,POWER_HAPPINESS=4;
#define LOG_ERROR(...) ((void)0)
struct Statement{std::array<std::string,17> values;template<class T>void SetData(int n,T v){if constexpr(std::is_same_v<T,std::string>)values[n]=v;else values[n]=std::to_string(v);}}statement;
struct Database{Statement*GetPreparedStatement(int){return &statement;}}CharacterDatabase;
namespace GameTime{struct Time{int count(){return 1700000123;}};Time GetGameTime(){return {};}}
struct Charm{int GetPetNumber(){return 900001;}}charm;
struct Pet{Charm*m_charmInfo=&charm;int GetEntry(){return 900002;}int GetNativeDisplayId(){return 900003;}int GetUInt32Value(int f){return f==UNIT_CREATED_BY_SPELL?91634:1234;}int getPetType(){return 1;}int GetLevel(){return 37;}int GetReactState(){return 2;}std::string GetName(){return "StewardDragon";}bool HasByteFlag(int,int,int){return true;}int GetPower(int){return 456789;}void Serialize(){Statement*stmt=nullptr;int ownerLowGUID=900004,curhealth=12345,curmana=6789,mode=0;std::string actionBar="129 6603 193 2649 ";@BIND@ assert(stmt==&statement);}};
struct Field{std::string v;template<class T>T Get(){if constexpr(std::is_same_v<T,std::string>)return v;else return T(std::stoull(v));}};
struct Result{std::vector<Field>fields;Field*Fetch(){return fields.data();}bool NextRow(){return false;}};using PreparedQueryResult=std::shared_ptr<Result>;
struct PetStable{struct PetInfo{uint32 PetNumber=0,CreatureId=0,DisplayId=0,Level=0,Experience=0,Health=0,Mana=0,Happiness=0,LastSaveTime=0,CreatedBySpellId=0;int ReactState=0,Type=0;bool WasRenamed=false;std::string Name,ActionBar;};int MaxStabledPets=0;std::optional<PetInfo>CurrentPet;std::array<std::optional<PetInfo>,4>StabledPets;std::vector<PetInfo>UnslottedPets;};
struct Player{std::unique_ptr<PetStable>m_petStable;void _LoadPetStable(uint8,PreparedQueryResult);};
@LOAD@
int main(int argc,char**argv){if(argc==1){Pet p;p.Serialize();for(auto const&v:statement.values)std::cout<<v<<'\n';return 0;}std::ifstream f(argv[1]);std::string line;std::getline(f,line);std::stringstream input(line);auto result=std::make_shared<Result>();while(std::getline(input,line,'\t'))result->fields.push_back({line});assert(result->fields.size()==16);Player p;p._LoadPetStable(2,result);assert(p.m_petStable&&p.m_petStable->CurrentPet);auto const&r=*p.m_petStable->CurrentPet;assert(r.PetNumber==900001&&r.CreatureId==900002&&r.DisplayId==900003&&r.Level==37&&r.Experience==1234&&r.ReactState==2&&r.Name=="StewardDragon"&&!r.WasRenamed&&r.Health==12345&&r.Mana==6789&&r.Happiness==456789&&r.LastSaveTime==1700000123&&r.CreatedBySpellId==91634&&r.Type==1&&r.ActionBar=="129 6603 193 2649 ");}
'''.replace('@BIND@',binding).replace('@LOAD@',load)
socket=os.environ['STEWARD_FIXTURE_SOCKET']
def sql(s,check=True):
 return subprocess.run(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=s,text=True,capture_output=True,check=check)
def bind(query,values):
 for v in values:query=query.replace('?',"'"+str(v).replace("'","''")+"'",1)
 assert '?' not in query
 return query+';'
with tempfile.TemporaryDirectory() as temp:
 p=Path(temp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 values=subprocess.check_output([str(p/'check')],text=True).splitlines();assert len(values)==17
 sql('DROP TABLE IF EXISTS character_pet,pet_spell,pet_aura,pet_spell_cooldown,area52_draft_pet;'+(here/'pet-schema.sql.txt').read_text()+(here/'pet-draft-schema.sql.txt').read_text())
 save=bind(queries['CHAR_DEL_CHAR_PET_BY_ID'],[values[0]])+bind(queries['CHAR_DEL_CHAR_PET_BY_SLOT'],[values[2],0,4,1])+bind(queries['CHAR_REP_CHAR_PET'],values)
 sql('START TRANSACTION;'+save+'COMMIT;')
 read=bind(queries['CHAR_SEL_CHAR_PETS'],[values[2]])
 original=sql(read).stdout;assert original
 (p/'row.tsv').write_text(original);subprocess.run([str(p/'check'),str(p/'row.tsv')],check=True)
 sql('START TRANSACTION;'+save+'COMMIT;');assert sql(read).stdout==original

 failure=sql('START TRANSACTION;'+bind(queries['CHAR_DEL_CHAR_PET_BY_ID'],[values[0]])+'INSERT INTO pet_spell VALUES(900001,2649,193),(900001,2649,193);COMMIT;',False)
 assert failure.returncode!=0 and '1062' in failure.stderr
 assert sql(read).stdout==original and sql('SELECT COUNT(*) FROM pet_spell;').stdout.strip()=='0'
 assert sql(bind(queries['CHAR_SEL_CHAR_PETS'],[900099])).stdout==''
print('PASS exact native17-field Pet Save serialization -> native ASYNC-registered SQL on actual InnoDB/utf8mb4 schema -> actual Player::_LoadPetStable restoration, repeated replacement and injected transaction rollback/owner isolation. Native CommitTransaction worker compatibility is separately checked by pet-registration. This fixture does not alter async acknowledgement semantics; pet aura/spell/cooldown serializer roundtrips remain separate.')
import runpy
runpy.run_path(str(here/'pet-spells-run.py'),run_name='__main__')
runpy.run_path(str(here/'pet-auras-run.py'),run_name='__main__')

#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <map>
#include <memory>
#include <set>
#include <vector>
using uint32=uint32_t;using uint16=uint16_t;using uint8=uint8_t;
@ENUMS@
constexpr unsigned CHAR_DEL_PET_SPELLS=1,CHAR_INS_PET_SPELL=2,CHAR_DEL_PET_SPELL_COOLDOWNS=3,CHAR_INS_PET_SPELL_COOLDOWN=4,IN_MILLISECONDS=1000,infinityCooldownDelayCheck=100000,SPELL_COOLDOWN_FLAG_NONE=0;
#define LOG_ERROR(...) ((void)0)
#define LOG_DEBUG(...) ((void)0)
struct Field{unsigned value=0;template<class T>T Get(){return T(value);}};
struct Result{std::vector<std::vector<Field>>rows;unsigned index=0;Field*Fetch(){return rows.at(index).data();}bool NextRow(){return ++index<rows.size();}};using PreparedQueryResult=std::shared_ptr<Result>;
struct CharacterDatabasePreparedStatement{unsigned id;std::vector<unsigned>v;template<class T>void SetData(unsigned i,T n){if(v.size()<=i)v.resize(i+1);v[i]=unsigned(n);}};
struct Transaction{std::vector<std::unique_ptr<CharacterDatabasePreparedStatement>>rows;void Append(CharacterDatabasePreparedStatement*s){rows.emplace_back(s);}};using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Database{CharacterDatabasePreparedStatement*GetPreparedStatement(unsigned id){return new CharacterDatabasePreparedStatement{id,{}};}}CharacterDatabase;
namespace GameTime{struct Time{unsigned value;unsigned count(){return value;}};Time GetGameTime(){return {1000};}Time GetGameTimeMS(){return {100000};}}
struct Charm{unsigned number=777;unsigned GetPetNumber(){return number;}};
struct SpellRecord{};struct Manager{std::set<unsigned>valid;SpellRecord record;SpellRecord const*GetSpellInfo(unsigned id){return valid.contains(id)?&record:nullptr;}}manager;auto*sSpellMgr=&manager;
struct PetSpell{ActiveStates active=ACT_DISABLED;PetSpellState state=PETSPELL_NEW;PetSpellType type=PETSPELL_NORMAL;};using PetSpellMap=std::map<unsigned,PetSpell>;
struct Cooldown{unsigned end,category;};using CreatureSpellCooldowns=std::map<unsigned,Cooldown>;using PacketCooldowns=std::map<unsigned,unsigned>;struct WorldPacket{};
struct Owner{unsigned packets=0;void SendDirectMessage(WorldPacket*){++packets;}};
struct Pet{Charm charm;Charm*m_charmInfo=&charm;PetSpellMap m_spells;CreatureSpellCooldowns m_CreatureSpellCooldowns;Owner*owner=nullptr;void _SaveSpells(CharacterDatabaseTransaction);void _LoadSpells(PreparedQueryResult);void _SaveSpellCooldowns(CharacterDatabaseTransaction);void _LoadSpellCooldowns(PreparedQueryResult);void addSpell(unsigned id,ActiveStates active,PetSpellState state){if(manager.valid.contains(id))m_spells[id]={active,state,PETSPELL_NORMAL};}void _AddCreatureSpellCooldown(unsigned id,unsigned category,unsigned milliseconds){m_CreatureSpellCooldowns[id]={100000+milliseconds,category};}Owner*GetOwner(){return owner;}void BuildCooldownPacket(WorldPacket&,unsigned flag,PacketCooldowns const&c){assert(!flag&&!c.empty());}};
@NATIVE@
int main(){std::vector<unsigned>grants={@GRANTS@};manager.valid.insert(grants.begin(),grants.end());for(auto active:{ACT_DISABLED,ACT_ENABLED,ACT_PASSIVE})for(auto state:{PETSPELL_UNCHANGED,PETSPELL_CHANGED,PETSPELL_NEW}){Pet p;for(unsigned id:grants)p.m_spells[id]={active,state,PETSPELL_NORMAL};p.m_spells[900001]={ACT_PASSIVE,PETSPELL_NEW,PETSPELL_FAMILY};p.m_spells[900002]={ACT_DISABLED,PETSPELL_REMOVED,PETSPELL_NORMAL};auto tx=std::make_shared<Transaction>();p._SaveSpells(tx);assert(tx->rows.size()==89&&tx->rows[0]->id==CHAR_DEL_PET_SPELLS&&tx->rows[0]->v==std::vector<unsigned>{777});assert(!p.m_spells.contains(900002)&&p.m_spells.contains(900001));auto result=std::make_shared<Result>();for(unsigned i=1;i<tx->rows.size();++i){auto const&r=*tx->rows[i];assert(r.id==CHAR_INS_PET_SPELL&&r.v[0]==777&&r.v[2]==unsigned(active));result->rows.push_back({{r.v[1]},{r.v[2]}});}Pet restored;restored._LoadSpells(result);assert(restored.m_spells.size()==88);for(unsigned id:grants){assert(restored.m_spells.at(id).active==active&&restored.m_spells.at(id).state==PETSPELL_UNCHANGED);assert(p.m_spells.at(id).state==PETSPELL_UNCHANGED);}auto tx2=std::make_shared<Transaction>();p._SaveSpells(tx2);assert(tx2->rows.size()==tx->rows.size());for(unsigned i=0;i<tx->rows.size();++i)assert(tx2->rows[i]->v==tx->rows[i]->v);restored._LoadSpells(nullptr);}
for(unsigned id:grants){Pet p;Owner owner;p.owner=&owner;p.m_CreatureSpellCooldowns={{id,{105500,12}},{900001,{101000,3}},{900002,{200001,4}}};auto tx=std::make_shared<Transaction>();p._SaveSpellCooldowns(tx);assert(tx->rows.size()==2&&tx->rows[0]->id==CHAR_DEL_PET_SPELL_COOLDOWNS&&tx->rows[1]->id==CHAR_INS_PET_SPELL_COOLDOWN);assert(!p.m_CreatureSpellCooldowns.contains(900001)&&p.m_CreatureSpellCooldowns.contains(900002));auto const&r=tx->rows[1]->v;assert(r[0]==777&&r[1]==id&&r[2]==12&&r[3]==1005);auto result=std::make_shared<Result>();result->rows={{{id},{12},{1005}},{{id},{12},{1000}},{{900003},{12},{2000}}};Pet restored;restored.owner=&owner;restored._LoadSpellCooldowns(result);assert(restored.m_CreatureSpellCooldowns.size()==1&&restored.m_CreatureSpellCooldowns.at(id).end==105000&&restored.m_CreatureSpellCooldowns.at(id).category==12&&owner.packets==1);restored._LoadSpellCooldowns(nullptr);assert(restored.m_CreatureSpellCooldowns.empty());}
}

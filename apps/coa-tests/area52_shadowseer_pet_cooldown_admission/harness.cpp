#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <utility>
using uint32=uint32_t;using uint16=uint16_t;
constexpr unsigned SPELLMOD_COOLDOWN=1,SPELL_COOLDOWN_FLAG_NONE=0,SPELL_ATTR0_NOT_IN_COMBAT_ONLY_PEACEFUL=@PEACE@,SPELL_FAILED_AFFECTING_COMBAT=1;
namespace GameTime{unsigned now=100000;struct Time{unsigned value;unsigned count()const{return value;}};Time GetGameTimeMS(){return {now};}}
struct SpellInfo{unsigned Id=0,category=0,RecoveryTime=0,CategoryRecoveryTime=0,attrs=0;unsigned GetCategory()const{return category;}bool HasAttribute(unsigned a)const{return attrs&a;}bool CanBeUsedInCombat()const;};
struct Manager{std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}bool HasSpellCooldownOverride(unsigned){return false;}}manager;auto*sSpellMgr=&manager;
using SpellCategorySet=std::set<std::pair<bool,unsigned>>;using SpellCategoryStore=std::map<unsigned,SpellCategorySet>;SpellCategoryStore sSpellsByCategoryStore;
struct WorldPacket{};struct Player{bool half=false;void ApplySpellMod(unsigned,unsigned op,unsigned&v){assert(op==SPELLMOD_COOLDOWN);if(half)v/=2;}bool IsPlayer(){return true;}Player*ToPlayer(){return this;}void SendDirectMessage(WorldPacket*){}};
struct CreatureSpellCooldown{unsigned end=0,category=0;};using CreatureSpellCooldowns=std::map<unsigned,CreatureSpellCooldown>;
struct Creature{Player*owner=nullptr;bool combat=false;CreatureSpellCooldowns m_CreatureSpellCooldowns;Player*GetSpellModOwner(){return owner;}bool IsCharmed(){return false;}Player*GetCharmer(){return owner;}void BuildCooldownPacket(WorldPacket&,unsigned,unsigned,unsigned){}void _AddCreatureSpellCooldown(unsigned,uint16,unsigned);void AddSpellCooldown(unsigned,unsigned,unsigned,bool,bool);unsigned GetSpellCooldown(unsigned)const;bool HasSpellCooldown(unsigned)const;bool IsInCombat(){return combat;}};
int traceStanceCast(int result,int){return result;}
@NATIVE@
void Run(unsigned id,unsigned category,unsigned spell,unsigned group,unsigned attrs){for(bool owner:{false,true})for(bool half:{false,true}){manager.rows[id]={id,category,spell,group,attrs};sSpellsByCategoryStore.clear();if(category)sSpellsByCategoryStore[category]={{false,id},{false,999999}};Player p;p.half=half;Creature pet;pet.owner=owner?&p:nullptr;GameTime::now=100000;pet.AddSpellCooldown(id,0,0,false,false);unsigned expected=spell?spell:(category?group:0);if(owner&&half)expected/=2;assert(pet.GetSpellCooldown(id)==expected&&pet.HasSpellCooldown(id)==bool(expected));if(expected){GameTime::now+=expected-1;assert(pet.HasSpellCooldown(id)&&pet.GetSpellCooldown(id)==1);++GameTime::now;assert(!pet.HasSpellCooldown(id)&&pet.GetSpellCooldown(id)==0);}GameTime::now=100000;pet.AddSpellCooldown(id,0,1234,false,false);assert(pet.GetSpellCooldown(id)==1234);pet.AddSpellCooldown(999998,0,1234,false,false);assert(!pet.HasSpellCooldown(999998));auto const&i=manager.rows[id];pet.combat=false;assert(Admission(&pet,&i,true)==0);pet.combat=true;assert(Admission(&pet,&i,true)==((attrs&SPELL_ATTR0_NOT_IN_COMBAT_ONLY_PEACEFUL)?1:0));assert(Admission(&pet,&i,false)==0);}}
int main(){@CASES@}

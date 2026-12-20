#include <cassert>
#include <chrono>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <set>
#include <utility>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using uint64=std::uint64_t;using int64=std::int64_t;
constexpr int ALLSPELLHOOK_ON_HIT_RESULT=0,SPELL_MISS_NONE=0,SPELL_COOLDOWN_FLAG_NONE=0,SMSG_MODIFY_COOLDOWN=0;
namespace GameTime {std::chrono::milliseconds GetGameTimeMS(){return std::chrono::milliseconds(1000);}}
struct SpellInfo {uint32 Id=403;};
struct Player;
struct Unit {Player* player=nullptr;Player* ToPlayer(){return player;}};
struct WorldPacket {WorldPacket()=default;WorldPacket(int,int){}template<class T>WorldPacket& operator<<(T const&){return *this;}};
struct Cooldown {uint32 end=0;};
using SpellCooldowns=std::map<uint32,Cooldown>;
struct Manager {std::map<uint32,uint32> roots;uint32 GetFirstSpellInChain(uint32 spell){auto it=roots.find(spell);return it==roots.end()?spell:it->second;}}manager,*sSpellMgr=&manager;
struct Player:Unit {
    bool area=true;
    unsigned removed=0,packets=0;
    SpellCooldowns m_spellCooldowns;
    std::set<std::pair<uint32,uint32>> auras;
    Player(){player=this;}
    uint32 GetGUID()const{return 1;}
    bool HasAura(uint32 spell,uint32 owner)const{return auras.contains({spell,owner});}
    bool MatchesSpellInteraction(uint32 spell,uint32 original)const{return manager.GetFirstSpellInChain(spell)==original||(spell==997083&&original==403);}
    SpellCooldowns const& GetSpellCooldownMap()const{return m_spellCooldowns;}
    void ModifySpellCooldown(uint32,int32);
    void RemoveSpellCooldown(uint32 spell,bool update){assert(update);m_spellCooldowns.erase(spell);++removed;}
    void BuildCooldownPacket(WorldPacket&,int,uint32,uint32){}
    void SendDirectMessage(WorldPacket*){++packets;}
};
@MODIFY@
namespace AscensionFreePick {bool Applies(Player const* player){return player&&player->area;}}
struct Spell {Unit* caster;SpellInfo info;Unit* GetCaster(){return caster;}SpellInfo const* GetSpellInfo(){return &info;}};
struct AllSpellScript {
    AllSpellScript(char const*,std::initializer_list<int>){}
    virtual void OnSpellHitResult(Spell*,Unit*,uint8,uint32,uint32,bool){}
};
unsigned rolls=0,lastChance=0;bool nextRoll=true;
bool roll_chance_i(unsigned chance){++rolls;lastChance=chance;return chance==100||nextRoll;}
@NATIVE@
void reset(Player& player){player.m_spellCooldowns={{16166,{5000}},{59159,{5000}},{123,{5000}}};player.removed=player.packets=0;rolls=0;lastChance=0;nextRoll=true;}
int main(){
    @SETUP@
    area52_shamanism_cooldowns script;
    Unit target;
    for(unsigned rank=1;rank<=3;++rank)for(uint32 spellId:{@ELIGIBLE@,997083u}){
        Player player;player.auras={{62096+rank,1}};
        Spell spell{&player,{spellId}};
        reset(player);script.OnSpellHitResult(&spell,&target,0,100,0,false);
        assert(rolls==1&&lastChance==(rank==3?100:33*rank));assert(player.m_spellCooldowns.at(16166).end==4000&&player.m_spellCooldowns.at(59159).end==4000&&player.m_spellCooldowns.at(123).end==5000);
        reset(player);nextRoll=false;script.OnSpellHitResult(&spell,&target,0,100,0,false);assert(player.m_spellCooldowns.at(16166).end==(rank==3?4000u:5000u));
        reset(player);for(unsigned hit=0;hit<3;++hit)script.OnSpellHitResult(&spell,&target,0,100,0,false);assert(rolls==3&&player.m_spellCooldowns.at(16166).end==2000);
        reset(player);player.m_spellCooldowns[16166].end=1500;player.m_spellCooldowns[59159].end=1000;script.OnSpellHitResult(&spell,&target,0,100,0,false);assert(!player.m_spellCooldowns.contains(16166)&&!player.m_spellCooldowns.contains(59159)&&player.removed==2);
        reset(player);player.m_spellCooldowns.clear();script.OnSpellHitResult(&spell,&target,0,100,0,false);assert(player.m_spellCooldowns.empty());
        reset(player);script.OnSpellHitResult(nullptr,&target,0,100,0,false);script.OnSpellHitResult(&spell,nullptr,0,100,0,false);script.OnSpellHitResult(&spell,&target,1,100,0,false);script.OnSpellHitResult(&spell,&target,0,0,0,false);assert(!rolls&&player.m_spellCooldowns.at(16166).end==5000);
        player.area=false;script.OnSpellHitResult(&spell,&target,0,100,0,false);assert(!rolls);player.area=true;player.auras={{62099,2}};script.OnSpellHitResult(&spell,&target,0,100,0,false);assert(!rolls);player.auras.clear();script.OnSpellHitResult(&spell,&target,0,100,0,false);assert(!rolls);
    }
    Player player;player.auras={{62099,1}};Spell other{&player,{45284}};reset(player);script.OnSpellHitResult(&other,&target,0,100,0,true);assert(!rolls);other.info.Id=6343;script.OnSpellHitResult(&other,&target,0,100,0,false);assert(!rolls);other.caster=&target;script.OnSpellHitResult(&other,&target,0,100,0,false);assert(!rolls);
}

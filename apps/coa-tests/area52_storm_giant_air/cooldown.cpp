
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
using uint16=std::uint16_t;using uint32=std::uint32_t;
@HOOKS@
std::map<uint32,uint32> roots;
struct Player;
struct Unit {Player* player=nullptr;Player* ToPlayer()const{return player;}};
struct Player:Unit {
    bool realm=true,world=true,active=true,blade=true;uint32 auraOwner=1;
    std::map<uint32,int> cooldowns={{17364,20000},{17379,20000},{17373,5000},{978823,20000},{979079,20000},{51490,20000}};
    std::vector<uint32> removed;
    std::map<uint32,std::set<uint32>> origins;
    Player(){player=this;}
    bool IsInWorld()const{return world;}uint32 GetGUID()const{return 1;}
    bool HasAura(uint32 id,uint32 owner)const{return id==954831&&active&&owner==auraOwner;}
    bool MatchesSpellInteraction(uint32 id,uint32 original)const{auto found=roots.find(id);if (found!=roots.end()&&(found->second==original||(blade&&found->second==978823&&original==17364)))return true;auto inherited=origins.find(id);return inherited!=origins.end()&&inherited->second.contains(original);}
    auto const& GetSpellCooldownMap()const{return cooldowns;}
    bool HasSpellCooldown(uint32 id)const{auto it=cooldowns.find(id);return it!=cooldowns.end()&&it->second>10000;}
    void RemoveSpellCooldown(uint32 id,bool update){assert(update);removed.push_back(id);cooldowns.erase(id);}
};
namespace AscensionFreePick {bool Applies(Player const* p){return p&&p->realm;}}
struct SpellInfo {uint32 Id=0;float Speed=0.0f;uint32 EquippedItemSubClassMask=0;};
struct Spell {bool triggered=false;std::map<uint32,uint32> values;bool IsTriggered()const{return triggered;}uint32 GetScriptValue(uint32 id)const{auto it=values.find(id);return it==values.end()?0:it->second;}void SetScriptValue(uint32 id,uint32 value){values[id]=value;}};
struct AllSpellScript {
    std::vector<uint16> hooks;
    AllSpellScript(char const*,std::vector<uint16> enabled):hooks(enabled){}
    virtual void OnSpellBeforeEffects(Spell*,Unit*,SpellInfo const*){}
};
@NATIVE@
int main()
{
@ROOTS@
    area52_air_ascendance callback;assert(callback.hooks==std::vector<uint16>{ALLSPELLHOOK_ON_BEFORE_EFFECTS});
    for (uint32 id:{@CASTS@})
    {
        Player player;Spell spell;SpellInfo info{id};callback.OnSpellBeforeEffects(&spell,&player,&info);
        assert(player.removed==std::vector<uint32>({17364,17379,978823,979079}));
        assert(player.cooldowns.contains(51490)&&player.cooldowns.contains(17373));
        player.cooldowns[17364]=20000;callback.OnSpellBeforeEffects(&spell,&player,&info);assert(player.removed.size()==4&&player.cooldowns.contains(17364));
    }
    for (unsigned test=0;test<10;++test)
    {
        Player player;Spell spell;SpellInfo info{403};Unit npc;
        if (test==0)spell.triggered=true;
        if (test==1)player.active=false;
        if (test==2)player.auraOwner=2;
        if (test==3)player.realm=false;
        if (test==4)player.world=false;
        if (test==5)info.Id=17364;
        callback.OnSpellBeforeEffects(test==6?nullptr:&spell,test==7?nullptr:test==8?&npc:&player,test==9?nullptr:&info);
        assert(player.removed.empty());
    }
    Player player;Spell spell;SpellInfo info{1999999};callback.OnSpellBeforeEffects(&spell,&player,&info);assert(player.removed.empty());
    player.origins[info.Id]={403};player.blade=false;callback.OnSpellBeforeEffects(&spell,&player,&info);assert(player.removed==std::vector<uint32>({17364,17379}));assert(player.cooldowns.contains(978823)&&player.cooldowns.contains(979079));
}

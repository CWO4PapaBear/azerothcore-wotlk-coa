#include <cassert>
#include <chrono>
#include <functional>
#include <initializer_list>
#include <map>
#include <vector>
using uint32=unsigned;using SpellEffIndex=unsigned;using namespace std::chrono_literals;
constexpr unsigned DARKNESS=965739,MIND_SHOCK=965738,PRIEST_MIND_BLAST_FLAG0=8192;
struct SpellInfo{unsigned Id;};struct Manager{std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
bool IsPriestSpell(SpellInfo const*info,unsigned,unsigned){return info&&info->Id!=686;}
struct Player{bool player=true,area=true,aura=true;std::map<unsigned,unsigned>cooldowns;struct Events{std::vector<std::function<void()>>pending;template<class T>void AddEventAtOffset(T fn,std::chrono::milliseconds delay){assert(delay==1ms);pending.emplace_back(fn);}}m_Events;Player*ToPlayer(){return player?this:nullptr;}auto const&GetSpellCooldownMap(){return cooldowns;}void RemoveSpellCooldown(unsigned id,bool){cooldowns.erase(id);}bool HasAura(unsigned id){return id==MIND_SHOCK&&aura;}void RemoveAurasDueToSpell(unsigned id){assert(id==MIND_SHOCK);aura=false;}};
namespace AscensionFreePick{bool Applies(Player*player){return player&&player->area;}}
@RESET@
struct Script{Player*caster;SpellInfo info{965739};Player*GetCaster(){return caster;}SpellInfo const*GetSpellInfo(){return &info;}
@CALLBACK@
};
int main(){for(unsigned id:{@RANKS@})manager.rows.emplace(id,SpellInfo{id});manager.rows.emplace(686,SpellInfo{686});for(unsigned pulse:{965738u,965739u})for(bool area:{false,true}){Player player;player.area=area;for(unsigned id:{@RANKS@})player.cooldowns[id]=9000;player.cooldowns[686]=7000;Script script{&player,{pulse}};script.HandleDummy(0);assert(player.cooldowns.size()==1&&player.cooldowns.at(686)==7000);assert(player.m_Events.pending.size()==unsigned(!area&&pulse==965739));for(auto fn:player.m_Events.pending)fn();assert(player.aura==(area||pulse!=965739));}Player npc;npc.player=false;npc.cooldowns[8092]=5000;Script script{&npc,{965739}};script.HandleDummy(0);assert(npc.cooldowns.at(8092)==5000);}

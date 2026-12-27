#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <vector>
#include "AscensionMysticSpellGrants.h"
using uint32=std::uint32_t;
constexpr int PLAYERSPELL_TEMPORARY=1,PLAYERSPELL_NEW=2,SPEC_MASK_ALL=3;
struct Setting { uint32 value=0; };
struct Known { int State=0; };
struct Session { bool logout=false; bool PlayerLogout() { return logout; } };
struct Player
{
    bool realm=true;
    bool owned=true;
    uint32 level=80;
    uint32 GetLevel() const { return level; }
    Session session;
    std::map<std::string,std::vector<Setting>> settings;
    std::map<uint32,Known*> known;
    std::map<uint32,uint32> m_temporarySpellReplacements;
    std::set<uint32> auras;
    Session* GetSession() { return &session; }
    auto FindPlayerSettings(std::string const& key) const
    { auto i=settings.find(key);return i==settings.end()?nullptr:&i->second; }
    void UpdatePlayerSetting(std::string const& key,uint32 index,uint32 value)
    { auto& rows=settings[key];if(rows.size()<=index)rows.resize(index+1);rows[index].value=value; }
    auto const& GetSpellMap() const { return known; }
    bool HasSpell(uint32 id) const { return known.contains(id); }
    bool HasActiveSpell(uint32 id) const { return HasSpell(id); }
    bool HasAura(uint32 id) const { return auras.contains(id); }
    void SetTemporarySpellReplacement(uint32 from,uint32 to) { m_temporarySpellReplacements[from]=to; }
    void learnSpell(uint32 id,bool,bool,bool) { if (!known.contains(id))known[id]=new Known; }
    void removeSpell(uint32 id,int,bool) { if (known.contains(id))delete known[id];known.erase(id); }
    std::vector<uint32> GetSpellInteractionOrigins(uint32) const;
    bool MatchesSpellInteraction(uint32,uint32) const;
};
namespace AscensionFreePick
{
bool Applies(Player const* p) { return p&&p->realm; }
struct SpellLearningScope { SpellLearningScope(Player*,std::set<uint32>const&) { } };
}
namespace AscensionMysticEnchant
{
uint32 LocustViperCast(Player const*,uint32 id) { return id; }
}
bool Applies(Player const* p) { return AscensionFreePick::Applies(p); }
struct SpellInfo { uint32 SpellLevel=0; };
struct Manager
{
    std::map<uint32,uint32> roots;
    std::map<uint32,SpellInfo> info;
    SpellInfo const* GetSpellInfo(uint32 id) { return &info[id]; }
    uint32 GetFirstSpellInChain(uint32 id) { return roots.contains(id)?roots[id]:id; }
    uint32 GetNextSpellInChain(uint32) { return 0; }
} manager;
Manager* sSpellMgr=&manager;
struct State { std::set<uint32> Applied={978236}; } stateValue;
bool GrantsActive(Player* p,uint32 enchant) { return p->owned&&enchant==978236; }
bool InvestmentMet(Player* p,int,bool) { return p->owned; }
struct Catalog { std::map<uint32,int> BySpell={{978236,1}}; } Data;
using namespace AscensionMysticEnchant;
@NATIVE@
int main()
{
    Player player;
    player.auras.insert(978236);
    unsigned count=0;
    for(auto const& grant:AscensionMysticEnchant::SpellGrants)
    {
        if (grant.Enchant!=978236)continue;
        ++count;
        player.learnSpell(grant.Requires,false,false,false);
        manager.roots[grant.Requires]=grant.Spell==978823?17364:1464;
        SetGrantedSpell(&player,978236,grant.Spell,true,false);
        assert(player.HasSpell(grant.Spell));
        assert(player.MatchesSpellInteraction(grant.Spell,grant.Spell==978823?17364:1464));
        if (grant.Spell==978823)
        {
            assert(player.MatchesSpellInteraction(978840,17364));
            assert(player.MatchesSpellInteraction(978840,978823));
            player.auras.erase(978236);assert(!player.MatchesSpellInteraction(978840,17364));
            player.auras.insert(978236);
            player.removeSpell(978823,3,false);assert(!player.MatchesSpellInteraction(978840,17364));
            SetGrantedSpell(&player,978236,978823,true,false);
        }
        SetGrantedSpell(&player,978236,grant.Spell,true,false);
        assert(player.settings["core.freepick.mystic.grant."+std::to_string(grant.Spell)].size()==2);
        player.removeSpell(grant.Spell,3,false);
        SetGrantedSpell(&player,978236,grant.Spell,true,false);
        assert(player.HasSpell(grant.Spell));
        SetGrantedSpell(&player,978236,grant.Spell,false,false);
        assert(!player.HasSpell(grant.Spell)&&player.HasSpell(grant.Requires));
        SetGrantedSpell(&player,978236,grant.Spell,true,false);
        SetGrantedSpell(&player,999999,grant.Spell,true,false);
        SetGrantedSpell(&player,978236,grant.Spell,false,false);
        assert(player.HasSpell(grant.Spell));
        SetGrantedSpell(&player,999999,grant.Spell,false,false);
        assert(!player.HasSpell(grant.Spell));
    }
    assert(count==9);
    Player independent;independent.learnSpell(978823,false,false,false);
    SetGrantedSpell(&independent,978236,978823,true,false);
    SetGrantedSpell(&independent,978236,978823,false,false);
    assert(independent.HasSpell(978823));
    Player other;other.realm=false;SetGrantedSpell(&other,978236,978823,true,false);
    assert(!other.HasSpell(978823));
    other.realm=true;other.session.logout=true;SetGrantedSpell(&other,978236,978823,true,false);
    assert(!other.HasSpell(978823));
    @ELIGIBILITY@
}

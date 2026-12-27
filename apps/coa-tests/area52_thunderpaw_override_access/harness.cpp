#include <cassert>
#include <map>
#include <set>
#include <vector>
using uint32=unsigned;constexpr unsigned SPELL_AURA_ASCENSION_OVERRIDE_SPELL=337;
struct SpellInfo{unsigned Id=0,SpellLevel=1,rank=1,first=0,next=0;bool passive=false;struct Effect{int MiscValue=20243,MiscValueB=0,DieSides=0,BasePoints=997476;}Effects[3]{};bool IsPassive()const{return passive;}SpellInfo const*GetFirstRankSpell()const;SpellInfo const*GetNextRankSpell()const;unsigned GetRank()const{return rank;}};
using SpellEffectInfo=SpellInfo::Effect;
struct Manager{std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
SpellInfo const*SpellInfo::GetFirstRankSpell()const{return manager.GetSpellInfo(first?first:Id);}SpellInfo const*SpellInfo::GetNextRankSpell()const{return manager.GetSpellInfo(next);}
struct AuraEffect{SpellInfo const*info;unsigned GetEffIndex()const{return 0;}SpellInfo const*GetSpellInfo()const{return info;}int GetAmount()const{return info->Effects[0].BasePoints+info->Effects[0].DieSides;}};
struct Player{unsigned level=1;std::set<unsigned>stored;std::vector<AuraEffect const*>effects;bool HasStoredActiveSpell(unsigned id)const{return stored.contains(id);}unsigned GetLevel()const{return level;}auto const&GetAuraEffectsByType(unsigned type)const{assert(type==337);return effects;}bool HasActiveSpell(unsigned)const;};
@ACTIVE@
void LeiAccess(unsigned original,std::vector<unsigned> const& replacements)
{
    SpellInfo enchant;
    enchant.Effects[0].MiscValue = original;
    enchant.Effects[0].BasePoints = replacements.front();
    AuraEffect aura{&enchant};
    for (unsigned level = 1; level <= 80; ++level)
    {
        Player player;
        player.level = level;
        player.effects = {&aura};
        unsigned rank = 0;
        for (auto const& [id, info] : manager.rows)
            if (info.GetFirstRankSpell()->Id == original && info.SpellLevel <= level && info.rank >= rank)
            {
                player.stored = {id};
                rank = info.rank;
            }
        for (unsigned id : replacements)
        {
            auto const& info = manager.rows.at(id);
            bool expected = info.SpellLevel <= level && info.rank <= rank;
            assert(player.HasActiveSpell(id) == expected);
            assert(player.HasActiveSpell(id) == expected);
        }
        player.effects.clear();
        for (unsigned id : replacements)
            assert(!player.HasActiveSpell(id));
        player.effects = {&aura};
        player.stored.clear();
        for (unsigned id : replacements)
            assert(!player.HasActiveSpell(id));
        for (unsigned id : replacements)
        {
            player.stored = {id};
            player.effects.clear();
            assert(player.HasActiveSpell(id));
        }
    }
}
int main(){@SETUP@ LeiAccess(6343,{92806,92807,92808,92809,92810,92811,92812,92813,92814});LeiAccess(324,{92815,92816,92817,92818,92819,92820,92821,92822,92823,92824,92825});LeiAccess(17364,{92826,93689,93690,93691,93692,93693,93694,93695}); SpellInfo enchant;AuraEffect aura{&enchant};for(unsigned level=1;level<=80;++level){Player p;p.level=level;p.effects={&aura};unsigned originalRank=0;for(auto const&[id,info]:manager.rows)if(info.GetFirstRankSpell()->Id==20243&&info.SpellLevel<=level&&info.rank>=originalRank){p.stored.clear();p.stored.insert(id);originalRank=info.rank;}for(unsigned id=997476;id<=997480;++id){auto const&info=manager.rows.at(id);bool expected=info.SpellLevel<=level&&info.rank<=originalRank;assert(p.HasActiveSpell(id)==expected);assert(p.HasActiveSpell(id)==expected);}p.effects.clear();assert(!p.HasActiveSpell(997476));p.effects={&aura};p.stored.clear();assert(!p.HasActiveSpell(997476));p.stored.insert(997476);p.effects.clear();assert(p.HasActiveSpell(997476));}
Player p;p.level=80;p.stored={20243};p.effects={&aura};assert(p.HasActiveSpell(997476));enchant.Effects[0].DieSides=1;assert(!p.HasActiveSpell(997476));enchant.Effects[0].DieSides=0;enchant.Effects[0].MiscValueB=1;assert(!p.HasActiveSpell(997476));enchant.Effects[0].MiscValueB=0;enchant.Effects[0].MiscValue=0;assert(!p.HasActiveSpell(997476));enchant.Effects[0].MiscValue=20243;enchant.Effects[0].BasePoints=123;assert(!p.HasActiveSpell(997476));}

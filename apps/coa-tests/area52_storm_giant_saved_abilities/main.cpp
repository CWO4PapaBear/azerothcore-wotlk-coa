PreparedQueryResult stored(std::string const& value){auto result=std::make_shared<Rows>();result->rows={{{Field{"preference"},Field{"7"}}},{{Field{"core.ascension_freepick_entries"},Field{value}}}};return result;}
int main(){
    using namespace AscensionFreePick;
    struct Ability {uint32 id;std::vector<uint32> selected,chain;};
    std::vector<Ability> catalog={@CATALOG@};
    std::string all;
    for(auto const& ability:catalog){Data.Entries[ability.id]={ability.selected};all+=std::to_string(ability.id*10+ability.selected.size())+" ";auto const& ranks=ability.chain;for(unsigned i=0;i<ranks.size();++i){manager.info[ranks[i]]={ranks[i],false};manager.next[ranks[i]]=i+1<ranks.size()?ranks[i+1]:0;manager.roots[ranks[i]]=ranks.front();ClassSpells.insert(ranks[i]);}}
    for(bool optional:{false,true}){
        sWorld->optional=optional;
        Player p;p.inWorld=false;p._LoadCharacterSettings(stored(all));
        assert(KnownEntries(&p).size()==44&&p.approved.empty());
        p.sessionAvailable=false;assert(!RestoreSelectedAbilitiesForLogin(&p));assert(p.m_spells.empty());
        p.sessionAvailable=true;p.session.loading=false;assert(!RestoreSelectedAbilitiesForLogin(&p));assert(p.m_spells.empty());
        p.session.loading=true;p.inWorld=true;assert(!RestoreSelectedAbilitiesForLogin(&p));assert(p.m_spells.empty());
        p.inWorld=false;assert(RestoreSelectedAbilitiesForLogin(&p));
        for(auto const& ability:catalog){for(auto spell:ability.selected)assert(p.HasSpell(spell));for(auto spell:ability.chain)if(std::find(ability.selected.begin(),ability.selected.end(),spell)==ability.selected.end())assert(!p.HasSpell(spell));}
        assert(!RestoreSelectedAbilitiesForLogin(&p));
        for(auto const& ability:catalog)for(auto spell:ability.selected){p.m_spells[spell]->State=PLAYERSPELL_REMOVED;p.m_spells[spell]->specMask=0;}
        assert(RestoreSelectedAbilitiesForLogin(&p));assert(!RestoreSelectedAbilitiesForLogin(&p));
        auto serialized=PlayerSettingsStore::SerializeSettingsData(*p.FindPlayerSettings("core.ascension_freepick_entries"));
        Player reload;reload.inWorld=false;reload._LoadCharacterSettings(stored(serialized));assert(RestoreSelectedAbilitiesForLogin(&reload));for(auto const& ability:catalog)for(auto spell:ability.selected)assert(reload.HasSpell(spell));
        Player empty;empty.inWorld=false;empty._LoadCharacterSettings(stored("garbage -1 4294967296 999999991"));assert(!RestoreSelectedAbilitiesForLogin(&empty));assert(empty.m_spells.empty());
        empty.m_spells[900002]=new State;empty._LoadCharacterSettings(stored(all));assert(RestoreSelectedAbilitiesForLogin(&empty));assert(empty.HasSpell(900002));
        Player other;other.inWorld=false;other.freepick=false;other._LoadCharacterSettings(stored(all));assert(!RestoreSelectedAbilitiesForLogin(&other));assert(other.m_spells.empty());
    }
    Data.Entries[1148]={{411000,411001,411002}};TalentSpells={411000,411001,411002};for(uint32 spell:TalentSpells)manager.info[spell]={spell};Player talent;talent.inWorld=false;talent._LoadCharacterSettings(stored("11483"));assert(!RestoreSelectedAbilitiesForLogin(&talent));assert(talent.m_spells.empty());
}

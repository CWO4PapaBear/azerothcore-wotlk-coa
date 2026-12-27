PreparedQueryResult stored(std::string const& value){auto result=std::make_shared<Rows>();result->rows={{{Field{"preference"},Field{"7"}}},{{Field{"core.ascension_freepick_entries"},Field{value}}}};return result;}
int main(){
    using namespace AscensionFreePick;
    std::vector<std::pair<uint32,std::vector<uint32>>> catalog={@CATALOG@};
    for(auto const& [id,ranks]:catalog){Data.Entries[id]={ranks};for(unsigned i=0;i<ranks.size();++i){manager.info[ranks[i]]={ranks[i]};manager.next[ranks[i]]=i+1<ranks.size()?ranks[i+1]:0;manager.roots[ranks[i]]=ranks.front();TalentSpells.insert(ranks[i]);ClassSpells.insert(ranks[i]);}}
    auto data=[&](unsigned mode){std::string value;for(auto const& [id,ranks]:catalog){unsigned rank=mode==1?1:mode==2?ranks.size():(id%ranks.size())+1;value+=std::to_string(id*10+rank)+" ";}return value;};
    auto check=[&](Player const& p,unsigned mode){for(auto const& [id,ranks]:catalog){unsigned rank=mode==1?1:mode==2?ranks.size():(id%ranks.size())+1;for(unsigned i=0;i<ranks.size();++i){assert(p.HasSpell(ranks[i])==(i<rank));assert(p.HasAura(ranks[i])==(i+1==rank));}}};
    for(unsigned mode:{1u,2u,3u}){
        Player p;p.inWorld=false;p._LoadCharacterSettings(stored(data(mode)));
        assert(!p.FindPlayerSettings("preference"));assert(KnownEntries(&p).size()==24);
        assert(p.approved.empty());assert(!SynchronizeTalentRanks(&p));assert(p.m_spells.empty());
        p.inWorld=true;assert(SynchronizeTalentRanks(&p));check(p,mode);assert(!SynchronizeTalentRanks(&p));
        p.auras.clear();assert(SynchronizeTalentRanks(&p));check(p,mode);assert(!SynchronizeTalentRanks(&p));
        p._LoadCharacterSettings(stored(data(2)));SynchronizeTalentRanks(&p);check(p,2);
        p._LoadCharacterSettings(stored(data(1)));SynchronizeTalentRanks(&p);check(p,1);assert(!SynchronizeTalentRanks(&p));
        auto serialized=PlayerSettingsStore::SerializeSettingsData(*p.FindPlayerSettings("core.ascension_freepick_entries"));
        Player reload;reload._LoadCharacterSettings(stored(serialized));assert(SynchronizeTalentRanks(&reload));check(reload,1);
        reload._LoadCharacterSettings(stored("garbage -1 4294967296 999999991 11480 11489"));assert(KnownEntries(&reload).empty());assert(SynchronizeTalentRanks(&reload));assert(reload.auras.empty());for(auto id:TalentSpells)assert(!reload.HasSpell(id));assert(!SynchronizeTalentRanks(&reload));
        reload._LoadCharacterSettings(stored("11481 11481"));assert(KnownEntries(&reload).size()==2);assert(SynchronizeTalentRanks(&reload));assert(reload.HasAura(411000));assert(!SynchronizeTalentRanks(&reload));
        reload._LoadCharacterSettings({});assert(KnownEntries(&reload).empty());assert(SynchronizeTalentRanks(&reload));assert(reload.auras.empty());
    }
    sWorld->optional=true;Player optional;optional._LoadCharacterSettings(stored(data(1)));assert(optional.FindPlayerSettings("preference"));
    Player other;other.freepick=false;other.auras={900002};other._LoadCharacterSettings(stored(data(2)));assert(!SynchronizeTalentRanks(&other));assert(other.auras.contains(900002));
}

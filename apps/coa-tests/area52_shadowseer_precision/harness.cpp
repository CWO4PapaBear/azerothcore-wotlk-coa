#include <cassert>
#include <cstdint>
#include <set>
using uint32=std::uint32_t;
struct Player {
    bool area=true,world=true;
    unsigned casts=0,removes=0;
    std::set<uint32> spells,auras;
    bool IsInWorld()const{return world;}
    bool HasActiveSpell(uint32 spell)const{return spells.contains(spell);}
    bool HasAura(uint32 spell,uint32 owner)const{return owner==1&&auras.contains(spell);}
    uint32 GetGUID()const{return 1;}
    void CastSpell(Player* target,uint32 spell,bool triggered){assert(target==this&&spell==957339&&triggered);auras.insert(spell);++casts;}
    void RemoveAurasDueToSpell(uint32 spell,uint32 owner){assert(spell==957339&&owner==1);auras.erase(spell);++removes;}
};
bool Applies(Player const* player){return player&&player->area;}
@NATIVE@
int main(){
    for(uint32 cap:{12712u,30674u}){
        Player player;
        assert(!SynchronizeThreatCapstones(&player));
        player.spells={12163,12711,30672,30673};
        assert(!SynchronizeThreatCapstones(&player));
        player.spells.insert(cap);
        assert(SynchronizeThreatCapstones(&player));
        assert(player.casts==1&&player.auras==std::set<uint32>{957339});
        assert(!SynchronizeThreatCapstones(&player));
        player.spells.insert(12712);player.spells.insert(30674);
        assert(!SynchronizeThreatCapstones(&player));assert(player.casts==1);
        player.spells.erase(cap);
        assert(!SynchronizeThreatCapstones(&player));assert(player.auras.contains(957339));
        player.spells.erase(12712);player.spells.erase(30674);
        assert(SynchronizeThreatCapstones(&player));assert(player.auras.empty());
        assert(!SynchronizeThreatCapstones(&player));
        player.spells={cap};
        assert(SynchronizeThreatCapstones(&player));
        player.auras.clear();
        assert(SynchronizeThreatCapstones(&player));
        assert(!SynchronizeThreatCapstones(&player));
        player.spells={957339};
        assert(!SynchronizeThreatCapstones(&player));assert(player.auras.contains(957339));
        player.spells.clear();player.area=false;
        assert(!SynchronizeThreatCapstones(&player));assert(player.auras.contains(957339));
        player.area=true;player.world=false;
        assert(!SynchronizeThreatCapstones(&player));assert(player.auras.contains(957339));
        player.world=true;
        assert(SynchronizeThreatCapstones(&player));assert(player.auras.empty());
    }
}

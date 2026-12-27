#include <algorithm>
#include <cassert>
#include <cstdint>
#include <set>
#include <vector>
using uint8=std::uint8_t;
using uint32=std::uint32_t;
using uint64=std::uint64_t;
@ENUMS@
constexpr int SPELL_AURA_MOD_STUN=12;
struct SpellInfo {
    uint32 Id=51490,attributes=8,PreventionType=SPELL_PREVENTION_TYPE_SILENCE;
    uint64 mechanics=uint64(1)<<MECHANIC_STUN;
    bool HasAttribute(uint32 flag)const{return attributes&flag;}
    uint64 GetAllEffectsMechanicMask()const{return mechanics;}
};
struct AuraEffect {SpellInfo info;SpellInfo const* GetSpellInfo()const{return &info;}};
struct Player;
struct Unit {
    using AuraEffectList=std::vector<AuraEffect const*>;
    Player* player=nullptr;
    uint32 flags=0;
    AuraEffectList stuns;
    Player* ToPlayer(){return player;}
    uint32 GetUnitFlags()const{return flags;}
    bool HasAuraOrTwin(uint32)const{return false;}
    AuraEffectList const& GetAuraEffectsByType(int)const{return stuns;}
};
struct Player:Unit {
    bool area=true,cap=false,foreign=false;
    std::set<uint32> spells={@RANKS@,990001};
    Player(){player=this;}
    bool MatchesSpellInteraction(uint32 spell,uint32 original)const{return original==51490&&spells.contains(spell);}
    uint32 GetGUID()const{return 1;}
    bool HasAura(uint32 spell,uint32 owner)const{return spell==816042&&owner==1&&cap&&!foreign;}
};
namespace AscensionFreePick {bool Applies(Player const* player){return player&&player->area;}}
struct Manager {uint32 GetFirstSpellInChain(uint32 spell)const{std::set<uint32> ranks={@RANKS@};return ranks.contains(spell)?51490:spell;}uint32 GetSpellTwinSource(uint32 spell)const{return spell;}}manager,*sSpellMgr=&manager;
struct Spell {
    Unit* m_caster;
    SpellInfo const* m_spellInfo;
    SpellCastResult check(bool preventionOnly=false)const {
@NATIVE@
        return prevented_reason;
    }
};
int main(){
    for(uint32 rank:{@RANKS@,990001u}){
        Player player;
        SpellInfo info;info.Id=rank;
        Spell spell{&player,&info};
        assert(spell.check()==SPELL_CAST_OK);
        AuraEffect stun;
        player.flags=UNIT_FLAG_STUNNED;
        player.stuns={&stun};
        assert(spell.check()==SPELL_FAILED_STUNNED);
        player.cap=true;
        assert(spell.check()==SPELL_CAST_OK);
        player.foreign=true;
        assert(spell.check()==SPELL_FAILED_STUNNED);
        player.foreign=false;
        stun.info.mechanics=uint64(1)<<MECHANIC_SLEEP;
        assert(spell.check()==SPELL_FAILED_STUNNED);
        stun.info.mechanics=uint64(1)<<MECHANIC_STUN;
        player.flags|=UNIT_FLAG_SILENCED;
        assert(spell.check()==SPELL_FAILED_SILENCED);
        player.flags=UNIT_FLAG_STUNNED;
        player.cap=false;
        assert(spell.check(true)==SPELL_CAST_OK);
        player.area=false;
        assert(spell.check()==SPELL_CAST_OK);
        Unit npc;npc.flags=UNIT_FLAG_STUNNED;npc.stuns={&stun};
        Spell creatureSpell{&npc,&info};
        assert(creatureSpell.check()==SPELL_CAST_OK);
        player.area=true;info.Id=123;
        assert(spell.check()==SPELL_CAST_OK);
        info.attributes=0;
        assert(spell.check()==SPELL_FAILED_STUNNED);
    }
}


from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
p=(R/'src/server/game/Entities/Player/Player.cpp').read_text();a=(R/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
native='\n'.join(block(p,key) for key in ['void Player::ApplyModToSpell(','void Player::RestoreSpellMods(','void Player::RemoveSpellMods('])+'\n'+block(a,'bool Aura::ModCharges(')
code=r"""
#include <array>
#include <cassert>
#include <list>
#include <map>
#include <set>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using AuraRemoveMode=int;
constexpr unsigned MAX_SPELLMOD=40,SPELLFAMILY_MAGE=3,AURA_REMOVE_BY_EXPIRE=1;
struct flag96{unsigned v=0;flag96 operator&(flag96 b)const{return {v&b.v};}explicit operator bool()const{return v;}};
struct SpellInfo{unsigned Id=14751,SpellFamilyName=6,SpellIconID=0;flag96 SpellFamilyFlags{12289};};
struct AuraEffect{int GetAmount(){return 0;}};
bool roll_chance_i(int){return false;}
struct Aura
{
    unsigned m_procCharges=1;bool usingCharges=true,removed=false;unsigned removals=0;SpellInfo info;
    bool IsUsingCharges(){return usingCharges;}unsigned GetCharges(){return m_procCharges;}
    SpellInfo const*GetSpellInfo(){return &info;}
    unsigned CalcMaxCharges(){return 1;}
    void SetCharges(unsigned n){m_procCharges=n;}
    void Remove(int mode){assert(mode==1);removed=true;usingCharges=false;++removals;}
    bool DropCharge(int mode){return ModCharges(-1,mode);}bool ModCharges(int32,AuraRemoveMode);
};
struct SpellModifier{unsigned spellId=14751;Aura*ownerAura;flag96 mask{12289};};
struct Spell
{
    using UsedSpellMods=std::set<Aura*>;UsedSpellMods m_appliedMods;SpellInfo info;
    SpellInfo const*m_spellInfo=&info;
};
struct Player
{
    using SpellModContainer=std::set<SpellModifier*>;
    std::array<SpellModContainer,40>m_spellMods;
    AuraEffect*GetAuraEffectDummy(unsigned){return nullptr;}
    void ApplyModToSpell(SpellModifier*,Spell*);void RestoreSpellMods(Spell*,uint32,Aura*);void RemoveSpellMods(Spell*);
};
struct Manager{bool proc=false;void const*GetSpellProcEntryForActor(unsigned,Player*){return proc?this:nullptr;}}manager;auto*sSpellMgr=&manager;
@NATIVE@
int main()
{
    for(unsigned mods:{1u,2u,3u})for(bool success:{false,true})
    {
        Player player;Aura aura;Spell cast;std::array<SpellModifier,3>mod{{{14751,&aura,{12289}},{14751,&aura,{4096}},{14751,&aura,{536870912}}}};
        for(unsigned i=0;i<mods;++i){player.m_spellMods[i].insert(&mod[i]);player.ApplyModToSpell(&mod[i],&cast);}
        assert(cast.m_appliedMods.size()==1);
        if(!success)player.RestoreSpellMods(&cast,0,nullptr);
        player.RemoveSpellMods(&cast);assert(aura.removed==success&&aura.removals==unsigned(success));
        if(!success)assert(aura.GetCharges()==1);
        player.RemoveSpellMods(&cast);assert(aura.removals==unsigned(success));
    }
    Player player;Aura parent,helper;helper.usingCharges=false;helper.m_procCharges=0;
    SpellModifier owned{14751,&parent,{12289}},uncharged{814751,&helper,{12288}};Spell cast;
    player.m_spellMods[0]={&owned,&uncharged};player.ApplyModToSpell(&owned,&cast);player.ApplyModToSpell(&uncharged,&cast);
    player.RemoveSpellMods(&cast);assert(parent.removals==1&&!helper.removed);
    Aura fresh;Spell unrelated;SpellModifier mod{14751,&fresh,{12289}};player.m_spellMods[0]={&mod};player.RemoveSpellMods(&unrelated);assert(!fresh.removed);
    fresh.m_procCharges=0;player.ApplyModToSpell(&mod,&unrelated);assert(unrelated.m_appliedMods.empty());
    fresh.m_procCharges=1;fresh.usingCharges=true;player.ApplyModToSpell(&mod,&unrelated);manager.proc=true;player.RemoveSpellMods(&unrelated);assert(!fresh.removed);
}
""".replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native ApplyModToSpell/RestoreSpellMods/RemoveSpellMods and AuraModCharges:1/2/3 InnerFocus modifiers consume exactlyone parent charge per successfulcast; failedcast restore retainsone, repeatedfinish/unrelated/emptycharge controls, uncharged helper andproc-owned paths preserved. Modifier eligibility/arithmetic and aura-hook deletion separately qualified; raw14751 metadatacharge1/proc0 verified separately.')
